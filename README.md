# OSbee — weer-gebaseerde besproeiing

Externe service die OSBee (OpenSprinkler Bee, lokaal op `192.168.2.11`) dagelijks
laat besproeien op basis van weerdata, omdat OSBee dit zelf niet ingebouwd heeft.
Draait op een cloud-VPS, bereikbaar bij het apparaat via een Tailscale-brug.

## Hoe het werkt

1x per dag (cron, ruim voor `config.START_MINUTE`):

1. Haal neerslag laatste 24u op (Buienradar) en de referentie-gewasverdamping
   ET0 (KNMI, Makkink/EV24).
2. Werk het "neerslagtekort" per zone bij (`waterbalans.py`, simpel bucket-model):
   tekort += ET0 × gewascoëfficiënt, tekort -= regen.
3. Zones boven hun drempel krijgen een duur (tekort ÷ mm-per-minuut); tekort gaat
   terug naar 0. Zones eronder krijgen niets en het tekort blijft staan.
4. Het resultaat wordt niet los getriggerd, maar geschreven naar OSBee's **eigen**
   programma (`/jp` lezen, `/cp` terugschrijven, programma "Weer-automatisch").
   Daardoor blijft OSBee gewoon draaien op de laatst berekende stand als de
   VPS of de Tailscale-brug een dag onbereikbaar is, in plaats van niets te doen.

## Status

Werkt end-to-end, met twee dingen die alleen jij kan afronden (zie ook de TODOs
in de betreffende bestanden):

- **`config.py` → `ZONES[*]["mm_per_minuut"]`**: apparaatspecifiek, moet gemeten
  worden (catch-cup methode, staat als comment in `config.py`). Zonder deze
  waarde weigert `config.py` te laden.
- **`weather_knmi.py` → `et0_mm()`**: de HTTP-plumbing naar de KNMI Open Data
  API is geverifieerd (base URL, auth-header, bestandslijst-patroon), maar EV24
  is een gridded NetCDF-bestand voor heel Nederland — het uitlezen van de
  waarde bij jouw coördinaten daaruit kon ik niet verifiëren zonder API-key.
  Vraag een gratis key aan, download een bestand, en maak de functie af.

`osbee_client.py` (de HTTP-calls naar OSBee zelf) en `weather_buienradar.py`
zijn wel volledig geverifieerd — het eerste tegen de firmwarebron
(OSBeeWiFi-Firmware), het tweede live tegen de echte feed.

## In werking nemen — twee sporen

**Spoor 1: nu al testen, zonder VPS/Tailscale.** Draai dit gewoon vanaf een
laptop thuis, op hetzelfde wifi als OSBee — dat kan al met wat er nu is:

```
pip install -r requirements.txt
cp .env.example .env      # vul minimaal OSBEE_DKEY in (rest heeft al Brielle-defaults)
python3 test_verbinding.py
```

Dit raakt OSBee aan, maar leest alleen (status + programmalijst) — geen
risico. Bevestigt dat het apparaat bereikbaar is en `OSBEE_DKEY` klopt, nog
zonder dat er iets met weerdata of `ZONES` te maken heeft.

Pas als dat werkt, en zodra `ZONES[*]["mm_per_minuut"]` gemeten is én er een
KNMI-key is (zie Status hierboven), heeft `python3 main.py` zin — dat schrijft
voor het eerst echt een programma terug naar OSBee.

**Spoor 2: dagelijks, automatisch, zonder ernaar om te kijken.** Dat is waar
de VPS + Tailscale-brug voor nodig zijn:

1. Eén altijd-aan apparaat op hetzelfde lokale netwerk als OSBee (bv. een
   Raspberry Pi, of een NAS/router met ingebouwde Tailscale-support) als
   Tailscale-subnetrouter — OSBee zelf (ESP8266) kan geen Tailscale draaien.
   Nog niet geregeld.
2. Een cloud-VPS, ook in dezelfde Tailscale-tailnet.
3. Deze repo clonen op die VPS, dezelfde `.env`-stappen als spoor 1.
4. `main.py` op een dagelijkse cron, ruim voor `config.START_MINUTE`.

## OSBee-programmaformaat (`/jp`, `/cp`)

Geverifieerd tegen de firmwarebron, gedocumenteerd hier omdat het nergens
anders staat:

- `config` (uint32): bit0=enabled, bit1=daytype (0=wekelijks/1=interval),
  bit2-3=restr, bit4-5=sttype (0=geen/1=vast/2=herhalend), bit8-15=`days[0]`,
  bit16-23=`days[1]`. Wekelijks: `days[0]` = bitmask ma=bit0…zo=bit6.
- `sts`: 5 starttijden in minuten-sinds-middernacht, als `[v,v,v,v,v]`. De
  firmware slaat het eerste teken van de string blindelings over (verondersteld
  `[`) — de blokhaken zijn dus functioneel verplicht, geen opmaak. Ongebruikte
  slots mogen -1 zijn.
- `pt`: `nt` taken als `[v,v,...]`, elke `v = zbits | (duur_seconden << 8)`.
  `zbits` is een bitmask (zone 0 → 1, zone 1 → 2, …), niet de zone-index zelf.
- `POST /cp` accepteert geen partiële update: `config`, `sts`, `nt` en `pt` zijn
  allemaal verplicht bij elke aanroep — altijd eerst `/jp` lezen en alles
  samen terugschrijven.
