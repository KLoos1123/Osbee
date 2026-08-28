"""Dagelijkse job: bereken zone-duren uit weerdata en schrijf ze naar OSBee's
eigen programma (i.p.v. los te triggeren) - zo blijft OSBee gewoon op de laatst
berekende stand doordraaien als de Tailscale-brug of de VPS een dag uitvalt.

Draai dit 1x per dag via cron, ruim voor config.START_MINUTE.
"""
import config
import state
import weather_buienradar as buienradar
import weather_knmi as knmi
from osbee_client import OSBeeClient
from waterbalans import bereken_zones


def vind_of_maak_programma(client):
    data = client.programs()
    for pid, prog in enumerate(data["progs"]):
        if prog["name"] == config.PROGRAM_NAME:
            return pid
    return -1


def main():
    config.validate_zones()
    regen_mm = buienradar.regen_laatste_24u_mm(config.HOME_LAT, config.HOME_LON)
    et0 = knmi.et0_mm(config.KNMI_API_KEY, config.HOME_LAT, config.HOME_LON)

    st = state.load()
    nieuwe_deficits, taken = bereken_zones(config.ZONES, st.get("deficits", {}), et0, regen_mm)
    st["deficits"] = nieuwe_deficits
    state.save(st)

    client = OSBeeClient(config.OSBEE_HOST, config.OSBEE_DKEY)
    pid = vind_of_maak_programma(client)
    client.save_program(
        pid,
        enabled=bool(taken),
        start_minute=config.START_MINUTE,
        tasks=taken or {0: 1},  # dummy taak; enabled=False houdt 'm sowieso uit (nt moet >0 zijn)
        name=config.PROGRAM_NAME,
    )
    print(f"regen_24u={regen_mm}mm et0={et0}mm -> taken={taken} deficits={nieuwe_deficits}")


if __name__ == "__main__":
    main()
