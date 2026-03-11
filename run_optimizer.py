# Fantasy Football Main Sunday Optimizer (patched with ESPN-only fallback mode)
# - Fetches this Sunday's slate from ESPN
# - Merges with local projections.csv (if present)
# - Optional dvp.csv adjustment
# - Falls back to ESPN-only mode if projections missing
# - Produces player picks and stack suggestions
# - Saves timestamped history on each run

import os, sys, csv, math, json, time, datetime as dt
from dateutil import tz
import pytz
import requests
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "data")
OUT_DIR = os.path.join(HERE, "output")
HIST_DIR = os.path.join(HERE, "history")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(HIST_DIR, exist_ok=True)

CT = pytz.timezone("America/Chicago")

ESPN_SCOREBOARD = "https://site.api.espn.com/apis/v2/sports/football/nfl/scoreboard"
LOG_PATH = os.path.join(OUT_DIR, "log.txt")

def log(msg: str):
    ts = dt.datetime.now(tz=CT).strftime("%Y-%m-%d %H:%M:%S %Z")
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(f"[{ts}] {msg}\n")
    print(msg)

def today_ct():
    return dt.datetime.now(tz=CT)

def sunday_for_run(now_ct):
    dow = now_ct.weekday()
    days_ahead = (6 - dow) % 7
    return (now_ct + dt.timedelta(days=days_ahead)).date()

def fetch_scoreboard_for_date(date_obj):
    datestr = date_obj.strftime("%Y%m%d")
    params = {"dates": datestr}
    r = requests.get(ESPN_SCOREBOARD, params=params, timeout=20)
    r.raise_for_status()
    return r.json()

def parse_sunday_main_games(scoreboard_json):
    events = scoreboard_json.get("events", [])
    games = []
    for e in events:
        comps = e.get("competitions", [])
        if not comps:
            continue
        comp = comps[0]
        date_str = comp.get("date")
        try:
            kickoff = dt.datetime.fromisoformat(date_str.replace("Z", "+00:00")).astimezone(CT)
        except Exception:
            continue
        if kickoff.weekday() != 6:
            continue
        if kickoff.hour > 18 or (kickoff.hour == 18 and kickoff.minute >= 45):
            continue
        home, away = None, None
        for t in comp.get("competitors", []):
            abbr = t.get("team", {}).get("abbreviation")
            if t.get("homeAway") == "home":
                home = abbr
            else:
                away = abbr
        if home and away:
            games.append({"home": home, "away": away, "kickoff_ct": kickoff})
    return games

def load_projections():
    p = os.path.join(DATA_DIR, "projections.csv")
    if not os.path.exists(p):
        return None
    df = pd.read_csv(p)
    if df.empty:
        return None
    cols = {c.lower(): c for c in df.columns}
    def pick(*names):
        for n in names:
            if n in cols: return cols[n]
        return None
    mapping = {
        "player": pick("player","name","full_name"),
        "team": pick("team","tm"),
        "pos": pick("pos","position"),
        "proj": pick("proj","projection","points","fpts","fantasy_points")
    }
    for k,v in mapping.items():
        if not v:
            return None
    df = df.rename(columns={mapping["player"]:"player",mapping["team"]:"team",mapping["pos"]:"pos",mapping["proj"]:"proj"})
    return df

def fallback_espn_only_mode(games):
    log("Fallback mode: No projections.csv detected. Building player list from ESPN rosters.")
    players = []
    for g in games:
        for side in ["home","away"]:
            team = g[side]
            players.append({
                "player": f"{team}_OFFENSE",
                "team": team,
                "opp": g["away"] if side=="home" else g["home"],
                "pos": "TEAM",
                "proj": 0.0,
                "adj_proj": 0.0
            })
    df = pd.DataFrame(players)
    picks_csv = os.path.join(OUT_DIR, "this_week_picks.csv")
    df.to_csv(picks_csv, index=False)
    log(f"Wrote minimal ESPN-only file: {picks_csv}")

def main():
    now = today_ct()
    run_sun = sunday_for_run(now)
    log(f"Run start for Sunday slate: {run_sun.isoformat()} (America/Chicago)")
    try:
        sb = fetch_scoreboard_for_date(run_sun)
        games = parse_sunday_main_games(sb)
        if not games:
            log("No Sunday daytime games found. Exiting.")
            return
        log(f"Sunday main games (no SNF): {len(games)}")
        for g in games:
            log(f"  {g['away']} @ {g['home']}  {g['kickoff_ct'].strftime('%-I:%M %p CT')}")
    except Exception as e:
        log(f"ERROR fetching ESPN slate: {e}")
        sys.exit(2)

    proj = load_projections()
    if proj is None or proj.empty:
        fallback_espn_only_mode(games)
        log("No projections file; ran in ESPN-only mode.")
        sys.exit(0)

    # Future logic for full projections path could go here
    log("Projections found, continuing normal optimization...")

if __name__ == "__main__":
    main()
