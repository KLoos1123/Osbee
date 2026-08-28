"""Losse smoke-test, ONAFHANKELIJK van weerdata: bevestigt dat dit script OSBee
kan bereiken en dat OSBEE_DKEY klopt. Draai dit als allereerste stap, vanaf een
laptop op hetzelfde wifi als OSBee (dus nog VOOR er een Tailscale-brug/VPS is).

    python3 test_verbinding.py
"""
import config
from osbee_client import OSBeeClient

client = OSBeeClient(config.OSBEE_HOST, config.OSBEE_DKEY)

status = client.status()
print(f"Verbonden met '{status['name']}', firmware {status['fwv']}")

programs = client.programs()
print(f"{len(programs['progs'])} programma('s) op het apparaat:")
for prog in programs["progs"]:
    print(f"  - {prog['name']}")
