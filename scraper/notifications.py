import json
from datetime import datetime, timedelta, timezone

JST = timezone(timedelta(hours=9))
MAX_DAILY_ALERTS = 3


def current_jst_date():
    return datetime.now(JST).date().isoformat()


def load_daily_alert_state(path, today=None):
    today = today or current_jst_date()
    try:
        with open(path, "r", encoding="utf-8") as file:
            state = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError, TypeError):
        state = {}

    if state.get("date") != today:
        return {"date": today, "sent_count": 0}

    count = state.get("sent_count", 0)
    if not isinstance(count, int) or count < 0:
        count = 0
    return {"date": today, "sent_count": min(count, MAX_DAILY_ALERTS)}


def save_daily_alert_state(path, state):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(state, file, ensure_ascii=False)


def _ranking_key(apartment):
    distance = apartment.get("distance_km")
    if distance is None:
        distance = float("inf")
    return (
        -float(apartment.get("match_score") or 0),
        float(distance),
        int(apartment.get("price") or 0),
        str(apartment.get("uid") or apartment.get("name") or ""),
    )


def select_daily_alerts(apartments, sent_count, daily_limit=MAX_DAILY_ALERTS):
    """Return the best unique buildings that fit in today's remaining quota."""
    remaining = max(0, daily_limit - max(0, int(sent_count)))
    if remaining == 0:
        return []

    unique_buildings = []
    building_names = set()
    for apartment in sorted(apartments, key=_ranking_key):
        building_name = str(apartment.get("name") or apartment.get("uid") or "")
        if not building_name or building_name in building_names:
            continue
        building_names.add(building_name)
        unique_buildings.append(apartment)

    return unique_buildings[:remaining]


def record_sent_alerts(state, sent_count):
    state = dict(state)
    state["sent_count"] = min(
        MAX_DAILY_ALERTS,
        max(0, int(state.get("sent_count", 0))) + max(0, int(sent_count)),
    )
    return state
