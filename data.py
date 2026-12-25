"""Download (once) and load the StatsBomb open data"""
import json
import urllib.request
from pathlib import Path

import pandas as pd

URL = "https://raw.githubusercontent.com/statsbomb/open-data/master/data/"
CACHE = Path(__file__).parent / "data"
COLUMNS = {  # StatsBomb field -> our column
    "match_id": "match_id", "id": "id", "period": "period", "possession": "possession",
    "type.name": "type", "team.name": "team", "possession_team.name": "possession_team", "player.id": "player",
    "pass.recipient.id": "recipient", "pass.length": "length", "pass.outcome.name": "pass_outcome",
    "pass.type.name": "pass_type", "pass.cross": "cross", "pass.technique.name": "technique",
    "shot.statsbomb_xg": "xg", "shot.type.name": "shot_type", "shot.outcome.name": "shot_outcome",
    "shot.key_pass_id": "key_pass", "duel.type.name": "duel_type",
    "tactics.formation": "formation", "tactics.lineup": "lineup", "minute": "minute", "second": "second"
}


def get(path):
    file = CACHE / path
    if not file.exists():
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(urllib.request.urlopen(URL + path).read())
    return json.loads(file.read_text(encoding="utf-8"))


def events(match_ids):
    ev = pd.concat([pd.json_normalize(get(f"events/{i}.json")).assign(match_id=i) for i in match_ids],
                   ignore_index=True)
    ev = ev[ev.period <= 4]  # period 5 is the penalty shoot-out
    end = ev["pass.end_location"].combine_first(ev["carry.end_location"])
    return ev.rename(columns=COLUMNS)[list(COLUMNS.values())].assign(
        x=ev.location.str[0], y=ev.location.str[1], end_x=end.str[0], end_y=end.str[1], t=ev.minute * 60 + ev.second)


def nicknames(match_ids):
    return {p["player_id"]: p["player_nickname"] or p["player_name"]
            for i in match_ids for team in get(f"lineups/{i}.json") for p in team["lineup"]}
