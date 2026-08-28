import json
from pathlib import Path

STATE_FILE = Path(__file__).parent / "state.json"


def load():
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())
    return {"deficits": {}}


def save(state):
    STATE_FILE.write_text(json.dumps(state, indent=2))
