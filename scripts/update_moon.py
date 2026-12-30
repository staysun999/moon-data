import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from skyfield.api import load

JST = timezone(timedelta(hours=9))
JSON_PATH = Path("moon-phases.json")


def main():
    ts = load.timescale()
    eph = load("de421.bsp")
    sun = eph["sun"]
    moon = eph["moon"]
    earth = eph["earth"]

    if JSON_PATH.exists():
        data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    else:
        data = {"newMoon": [], "fullMoon": [], "illumination": {}}

    data.setdefault("newMoon", [])
    data.setdefault("fullMoon", [])
    illum = data.get("illumination")
    if not isinstance(illum, dict):
        illum = {}

    now_jst = datetime.now(JST)
    start_date = (now_jst - timedelta(days=7)).date()
    end_date = (now_jst + timedelta(days=60)).date()

    # 参照元カレンダーに合わせて JST 19:00 の輝面率を算出
    cur = start_date
    new_illum = {}
    while cur <= end_date:
        dt_illum = datetime(cur.year, cur.month, cur.day, 19, 0, 0, tzinfo=JST)
        t = ts.from_datetime(dt_illum)
        apparent_moon = earth.at(t).observe(moon).apparent()
        pct = round(float(apparent_moon.fraction_illuminated(sun) * 100.0), 1)
        new_illum[cur.isoformat()] = pct
        cur += timedelta(days=1)

    # 過去分も少し残しつつ最新で上書き
    for k, v in illum.items():
        if k not in new_illum and k >= (now_jst - timedelta(days=31)).date().isoformat():
            new_illum[k] = v

    data["illumination"] = dict(sorted(new_illum.items()))
    JSON_PATH.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
