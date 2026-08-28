"""Simpel bucket-model: houdt een neerslagtekort (mm) per zone bij.

Elke dag: tekort += ET0 * kc (verdamping), tekort -= regen (aanvulling).
Komt het tekort boven de drempel uit, dan wordt de zone gepland en het tekort
weer op 0 gezet; anders blijft het tekort staan tot een volgende dag.
"""


def bereken_zones(zones_config, deficits, et0_mm, regen_mm):
    """Retourneert (nieuwe_deficits, taken).

    taken: {zone_index: duur_seconden} - alleen zones die vandaag water nodig hebben.
    """
    nieuwe_deficits = {}
    taken = {}
    for idx, zone in zones_config.items():
        d = deficits.get(str(idx), 0.0)
        d += et0_mm * zone["kc"]
        d -= regen_mm
        d = max(d, 0.0)
        if d >= zone["drempel_mm"]:
            minuten = d / zone["mm_per_minuut"]
            taken[idx] = round(minuten * 60)
            d = 0.0
        nieuwe_deficits[str(idx)] = round(d, 2)
    return nieuwe_deficits, taken
