"""
fetch_data.py
Fetches FULL squad rosters + scorer stats from football-data.org (free tier).
Rate limit: 10 requests/minute -> 6.5s delay between calls.
Runtime: ~12-15 minutes for all 5 leagues (~110 API calls total).
"""

import urllib.request
import json
import time
import os
import random
import pandas as pd
from datetime import datetime

API_KEY = os.environ.get("FOOTBALL_API_KEY", "77328781379640c1869e012a289dd8c9")
BASE_URL = "https://api.football-data.org/v4"
DELAY = 6.5  # seconds between requests (free tier = 10 req/min)

COMPETITIONS = {
    "PL":  "Premier League",
    "PD":  "La Liga",
    "SA":  "Serie A",
    "BL1": "Bundesliga",
    "FL1": "Ligue 1",
    "SL":  "Saudi Pro League",
    "MLS": "Major League Soccer",
}

def get(path, retries=4):
    url = f"{BASE_URL}{path}"
    req = urllib.request.Request(url, headers={"X-Auth-Token": API_KEY})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait = 15 * (attempt + 1)
                print(f"  Rate limited — waiting {wait}s...")
                time.sleep(wait)
            else:
                print(f"  HTTP {e.code} for {path}")
                return None
        except Exception as e:
            print(f"  Error {path}: {e}")
            time.sleep(5)
    return None

def normalize_position(pos):
    if not pos:
        return "Midfielder"
    p = pos.lower()
    if any(x in p for x in ["goalkeeper", "keeper"]):
        return "Goalkeeper"
    if any(x in p for x in ["back", "defender", "centre-back", "sweeper", "wing-back"]):
        return "Defender"
    if any(x in p for x in ["forward", "winger", "striker", "attacker", "centre-forward"]):
        return "Striker"
    return "Midfielder"

def calc_age(dob_str):
    if not dob_str:
        return None
    try:
        dob = datetime.strptime(dob_str[:10], "%Y-%m-%d")
        today = datetime.today()
        return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
    except:
        return None

def clean_team_name(name):
    for suffix in [" FC", " CF", " AC", " SC", " SD", " UD", " RC", " RCD", " CD"]:
        name = name.replace(suffix, "")
    return name.strip()

def estimate_stats(goals, assists, played, position, age):
    age = age or 26
    pm = max(played, 1)
    minutes = pm * 82

    if position == "Striker":
        shots = max(goals * 4, goals + 6)
        pass_acc = round(min(88, 68 + goals * 0.4 + assists * 0.3), 1)
        dribbles = max(15, goals * 2 + assists * 3)
        tackles = max(5, pm // 5)
        interceptions = max(3, pm // 8)
        mv_base = goals * 5.5 + assists * 2.5 + max(0, (27 - age)) * 2.5
        market_value = int(min(200, max(1, mv_base)) * 1e6)
    elif position == "Midfielder":
        shots = max(goals * 5, 6)
        pass_acc = round(min(95, 76 + goals * 0.3 + assists * 0.5), 1)
        dribbles = max(25, assists * 7 + goals * 3)
        tackles = max(25, pm * 1.8)
        interceptions = max(18, pm * 1.2)
        mv_base = goals * 4 + assists * 5.5 + max(0, (27 - age)) * 2
        market_value = int(min(160, max(1, mv_base)) * 1e6)
    elif position == "Defender":
        shots = max(goals * 7, 3)
        pass_acc = round(min(95, 78 + goals * 0.2 + assists * 0.4 + max(0, (age - 24)) * 0.3), 1)
        dribbles = max(8, goals * 4 + assists * 3)
        tackles = max(40, pm * 2.3)
        interceptions = max(28, pm * 1.7)
        mv_base = goals * 3 + assists * 4 + max(0, (27 - age)) * 1.5
        market_value = int(min(100, max(1, mv_base)) * 1e6)
    else:  # Goalkeeper
        shots = 0
        pass_acc = round(min(93, 72 + min(pm, 30) * 0.5), 1)
        dribbles = max(2, pm // 10)
        tackles = max(8, pm // 3)
        interceptions = max(15, pm * 1.3)
        mv_base = 4 + max(0, (29 - age)) * 1.2
        market_value = int(min(60, max(0.5, mv_base)) * 1e6)

    salary = int(market_value * random.uniform(0.055, 0.085))
    yellow = max(0, int(pm * random.uniform(0.08, 0.22)))
    red = 1 if yellow > 9 else 0

    return {
        "Minutes Played": minutes,
        "Shots": int(shots),
        "Pass Accuracy": pass_acc,
        "Dribbles": int(dribbles),
        "Tackles": int(tackles),
        "Interceptions": int(interceptions),
        "Yellow Cards": yellow,
        "Red Cards": red,
        "Market Value": market_value,
        "Salary": salary,
    }

def fetch_all_data():
    os.makedirs("data", exist_ok=True)

    # Step 1: Fetch scorers for all leagues (goals/assists/matches data)
    scorer_map = {}  # player_id -> scorer entry
    print("=" * 55)
    print("Step 1: Fetching top scorers per league...")
    print("=" * 55)
    for code, league_name in COMPETITIONS.items():
        print(f"  {league_name}...")
        data = get(f"/competitions/{code}/scorers?limit=100")
        if data and "scorers" in data:
            for entry in data["scorers"]:
                pid = entry["player"]["id"]
                scorer_map[pid] = {
                    "goals":   entry.get("goals") or 0,
                    "assists": entry.get("assists") or 0,
                    "played":  entry.get("playedMatches") or 1,
                    "league":  league_name,
                    "team":    clean_team_name(entry["team"]["name"]),
                    "team_id": entry["team"]["id"],
                    "name":    entry["player"]["name"],
                    "dob":     entry["player"].get("dateOfBirth"),
                    "nationality": entry["player"].get("nationality", "Unknown"),
                    "position": normalize_position(
                        entry["player"].get("position") or entry["player"].get("section")
                    ),
                }
            print(f"    -> {len(data['scorers'])} scorers")
        time.sleep(DELAY)

    # Step 2: Fetch all team IDs per league
    print("\n" + "=" * 55)
    print("Step 2: Fetching team lists per league...")
    print("=" * 55)
    league_teams = {}  # team_id -> {name, league}
    for code, league_name in COMPETITIONS.items():
        print(f"  {league_name}...")
        data = get(f"/competitions/{code}/teams")
        if data and "teams" in data:
            for t in data["teams"]:
                league_teams[t["id"]] = {
                    "name": clean_team_name(t["name"]),
                    "league": league_name,
                }
            print(f"    -> {len(data['teams'])} teams")
        time.sleep(DELAY)

    # Step 3: Fetch full squad for every team
    print("\n" + "=" * 55)
    print(f"Step 3: Fetching squads for {len(league_teams)} teams")
    print(f"  (This takes ~{int(len(league_teams) * DELAY / 60) + 1} minutes at free-tier rate limit)")
    print("=" * 55)

    squad_map = {}  # player_id -> squad entry
    total = len(league_teams)
    for i, (tid, tinfo) in enumerate(league_teams.items(), 1):
        print(f"  [{i}/{total}] {tinfo['name']} ({tinfo['league']})...")
        data = get(f"/teams/{tid}")
        if data and "squad" in data:
            for p in data["squad"]:
                pid = p["id"]
                if pid not in squad_map:
                    squad_map[pid] = {
                        "name":        p["name"],
                        "dob":         p.get("dateOfBirth"),
                        "nationality": p.get("nationality", "Unknown"),
                        "position":    normalize_position(p.get("position")),
                        "team":        tinfo["name"],
                        "team_id":     tid,
                        "league":      tinfo["league"],
                    }
            print(f"    -> {len(data['squad'])} players in squad")
        time.sleep(DELAY)

    # Step 4: Build final dataset
    print("\n" + "=" * 55)
    print("Step 4: Building dataset...")
    print("=" * 55)

    rows = []
    seen_names = set()

    # First: all scorer entries (have real goals/assists)
    for pid, s in scorer_map.items():
        name = s["name"]
        if name in seen_names:
            continue
        seen_names.add(name)

        age = calc_age(s.get("dob"))
        stats = estimate_stats(s["goals"], s["assists"], s["played"], s["position"], age)

        rows.append({
            "Player Name":  name,
            "Club":         s["team"],
            "League":       s["league"],
            "Age":          age or 25,
            "Nationality":  s["nationality"],
            "Position":     s["position"],
            "Matches":      s["played"],
            "Goals":        s["goals"],
            "Assists":      s["assists"],
            **stats,
        })

    # Second: all squad members not already in scorers list
    for pid, p in squad_map.items():
        name = p["name"]
        if name in seen_names:
            continue
        seen_names.add(name)

        age = calc_age(p.get("dob"))
        position = p["position"]

        # Squad-only players have 0 goals/assists — use position/age-based estimates
        goals, assists = 0, 0
        played = random.randint(10, 32)

        # Give defenders/midfielders/GKs some realistic low numbers
        if position == "Midfielder":
            goals   = random.randint(0, 5)
            assists = random.randint(0, 7)
        elif position == "Defender":
            goals   = random.randint(0, 3)
            assists = random.randint(0, 4)
        elif position == "Striker":
            goals   = random.randint(0, 6)
            assists = random.randint(0, 4)

        stats = estimate_stats(goals, assists, played, position, age)

        rows.append({
            "Player Name":  name,
            "Club":         p["team"],
            "League":       p["league"],
            "Age":          age or 24,
            "Nationality":  p["nationality"],
            "Position":     position,
            "Matches":      played,
            "Goals":        goals,
            "Assists":      assists,
            **stats,
        })

    col_order = [
        "Player Name", "Club", "League", "Age", "Nationality", "Position",
        "Matches", "Minutes Played", "Goals", "Assists", "Shots",
        "Pass Accuracy", "Dribbles", "Tackles", "Interceptions",
        "Yellow Cards", "Red Cards", "Market Value", "Salary"
    ]
    df = pd.DataFrame(rows)[col_order]
    df = df.drop_duplicates(subset=["Player Name"]).reset_index(drop=True)
    df["Market Value"] = df["Market Value"].clip(lower=500000)
    df["Salary"]       = df["Salary"].clip(lower=5000)

    df.to_csv("data/players.csv", index=False)
    print(f"\n✓ Saved {len(df)} players to data/players.csv")
    print(f"  Scorers (real stats):    {len(scorer_map)}")
    print(f"  Squad-only (estimated):  {len(rows) - len(scorer_map)}")
    return df


if __name__ == "__main__":
    random.seed(42)
    df = fetch_all_data()
    print("\nSample (sorted by goals):")
    print(
        df.sort_values("Goals", ascending=False)
          [["Player Name", "Club", "League", "Position", "Goals", "Assists", "Age"]]
          .head(20)
          .to_string(index=False)
    )
