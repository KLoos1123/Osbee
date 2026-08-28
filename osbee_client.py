"""HTTP-client voor OSBee's lokale API.

Formaat geverifieerd tegen de firmwarebron (OSBeeWiFi-Firmware, main.cpp/program.h/
program.cpp): config-bitpacking, en het feit dat parse_listdata() de eerste byte van
sts/pt blindelings overslaat (verondersteld '[') en daarna op elk niet-cijfer-teken
splitst - de blokhaken hieronder zijn dus functioneel vereist, geen opmaak.
"""
import requests

TIMEOUT_S = 10


class OSBeeClient:
    def __init__(self, host, dkey):
        self.base = f"http://{host}"
        self.dkey = dkey

    def _get(self, path, **params):
        params.setdefault("dkey", self.dkey)
        r = requests.get(f"{self.base}{path}", params=params, timeout=TIMEOUT_S)
        r.raise_for_status()
        return r.json() if r.text else None

    def status(self):
        return self._get("/jc")

    def programs(self):
        return self._get("/jp")

    def save_program(self, pid, *, enabled, start_minute, tasks, name):
        """tasks: {zone_index: duur_seconden}. pid=-1 maakt een nieuw programma aan."""
        config = _pack_config(enabled=enabled, daytype=0, restr=0, sttype=1, days0=0x7F, days1=0)
        sts = _bracket_list([start_minute, -1, -1, -1, -1])
        pt_values = [((dur & 0xFFFF) << 8) | (1 << zone) for zone, dur in sorted(tasks.items())]
        return self._get(
            "/cp",
            pid=pid,
            config=config,
            sts=sts,
            nt=len(pt_values),
            pt=_bracket_list(pt_values),
            name=name,
        )

    def run_manual(self, zone_index, duration_s):
        return self._get("/rp", pid=84, zid=zone_index, dur=duration_s)


def _pack_config(*, enabled, daytype, restr, sttype, days0, days1):
    flags = (enabled & 1) | ((daytype & 1) << 1) | ((restr & 3) << 2) | ((sttype & 3) << 4)
    return flags | (days0 << 8) | (days1 << 16)


def _bracket_list(values):
    return "[" + ",".join(str(v) for v in values) + "]"
