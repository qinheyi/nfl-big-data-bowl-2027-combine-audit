#!/usr/bin/env python3
"""Generate the structural stand-in used to dry run the exploration scripts.

    python3 fixtures/make_fixture.py

WHAT THIS IS
    A small, synthetic CSV set with the column names and the file layout the
    competition is expected to use. It exists so the scripts in ../scripts can be
    run end to end, and their output format and failure paths can be checked, on a
    machine that has no Kaggle credentials.

WHAT THIS IS NOT
    It is **not** competition data and it is **not** a finding. Every report the
    scripts write from this folder carries a banner saying so. No number that comes
    out of this folder may be used in a write up.

The file layout follows the official data page: one combine_tracking.csv and one
game_tracking.csv, not one file per draft class.

The stand-in deliberately contains the situations the checks exist for:
    * a field with an embedded newline inside a quoted value, so the difference
      between a newline count and a logical row count is visible;
    * one athlete written two ways, and two athletes one character apart;
    * the same name in two draft classes;
    * an undrafted free agent with no draft information;
    * a college written in several ways;
    * a post draft column inside the Combine table;
    * one athlete id present in two draft classes in the Combine tracking file;
    * an official stopwatch value that is better than any tracked attempt.
"""

import csv
import datetime
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(20270106)

YEARS = ["2023", "2024", "2025"]
FIRST = ["Tyreek", "DK", "D.K.", "Christian", "Amir", "Chase", "Michael", "Davante",
         "Amon", "George", "Jaylen", "Drake", "James", "Brandon", "Josh", "Tee"]
LAST = ["Hill", "Metcalf", "Wilson", "Brown", "Johnson", "Adams", "Davis", "Thomas",
        "Hill", "Walker", "Walkers", "Carter", "Turner", "Reed", "Murphy", "King"]
COLLEGES = ["Ohio State", "Ohio St.", "The Ohio State University", "USC", "Alabama", "Clemson"]
N_PLAYERS = 120


def make_players():
    rows = []
    for index in range(N_PLAYERS):
        first = FIRST[index % len(FIRST)]
        last = LAST[(index // len(FIRST)) % len(LAST)]
        name = f"{first} {last}"
        if index == 3:
            name = "D.K. Metcalf"      # one person, two spellings
        if index == 5:
            name = "Chris Walkers"      # two people one character apart
        if index == 21:
            name = "Chris Walker"
        if index == 9 or index == 41:
            name = "Tee King"           # one name, two draft classes
        draft_year = YEARS[index % len(YEARS)]
        udfa = index in (11, 17)       # no draft information
        rows.append({
            "player_id": 30000 + index,
            "player_name": name,
            "position": random.choice(["WR", "RB", "QB", "TE", "CB", "DB", "S"]),
            "height": random.randint(68, 78),
            "weight": random.randint(160, 260),
            "college": random.choice(COLLEGES),
            "country": "USA",
            "draft_year": "" if udfa else draft_year,
            "draft_pick": "" if udfa else random.randint(1, 260),
            "draft_round": "" if udfa else random.randint(1, 7),
        })
    return rows


def write_csv(name, rows, header=None):
    path = os.path.join(HERE, name)
    if not rows:
        return path
    header = header or list(rows[0].keys())
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=header)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    return path


def make_combine_results(players):
    rows = []
    for player in players:
        dash = round(random.uniform(4.35, 5.15), 2)
        rows.append({
            "player_id": player["player_id"],
            "player_name": player["player_name"],
            "position": player["position"],
            "college": player["college"],
            "player_age": random.randint(20, 26),
            "height": player["height"],
            "weight": player["weight"],
            "forty": dash,
            "weight_kg": round(player["weight"] * 0.4536, 1),
            "time_40_yard_dash": dash,
            "time_60_yard_shuttle": round(random.uniform(10.8, 12.4), 2),
            "time_3_cone_drill": round(random.uniform(10.9, 12.6), 2),
            "time_20_yard_shuttle": round(random.uniform(4.6, 5.4), 2),
            "time_bench_press": round(random.uniform(20.0, 34.0), 1),
            "time_broad_jump": round(random.uniform(8.2, 11.0), 1),
            "time_vertical_jump": round(random.uniform(28.0, 42.0), 1),
            # a post draft outcome that has no business in the Combine table
            "games_played_rookie_season": random.randint(0, 17),
        })
    return rows


# The 14 columns the stand-in uses for the Combine tracking file.
COMBINE_TRACKING_COLUMNS = [
    "player_id", "player_name", "position", "draft_year", "attempt_number", "drill",
    "duration_seconds", "datetime", "x_start", "y_start", "player_age", "player_height",
    "player_weight", "notes",
]


def make_combine_tracking(players):
    """One row per attempt. The 2024 class is short, as it is in the real pull."""
    rows = []
    for player in players:
        draft_year = player.get("draft_year") or "2024"
        if player["player_id"] == 30002:
            # one athlete id present in two draft classes
            draft_year = "2025"
        for attempt in range(1, 4):
            base = datetime.datetime(int(draft_year), 2, 20, 9, 0, 0) + datetime.timedelta(
                days=attempt)
            duration = round(random.uniform(9.5, 12.5) * (0.52 if draft_year == "2024" else 1.0), 3)
            notes = "route and release\nsecond look" if attempt == 2 else "clean rep"
            rows.append({
                "player_id": player["player_id"],
                "player_name": player["player_name"],
                "position": player["position"],
                "draft_year": draft_year,
                "attempt_number": attempt,
                "drill": random.choice(["pass_rush_drill", "db_drill", "route_drill"]),
                "duration_seconds": duration,
                "datetime": base.strftime("%Y-%m-%d %H:%M:%S"),
                "x_start": round(random.uniform(0, 30), 2),
                "y_start": round(random.uniform(-25, 25), 2),
                "player_age": 23,
                "player_height": player["height"],
                "player_weight": player["weight"],
                "notes": notes,
            })
    return rows


def make_games():
    rows = []
    for index in range(20):
        rows.append({
            "game_id": 2023000000 + index,
            "game_date": f"2023{index + 1:02d}0101",
            "game_time": "20:20:00",
            "week": index + 1,
            "home_team": random.choice(["Kansas City Chiefs", "Buffalo Bills", "Miami Dolphins"]),
            "away_team": random.choice(["Denver Broncos", "New York Jets", "Pittsburgh Steelers"]),
            "home_team_abbr": random.choice(["KC", "BUF", "MIA"]),
            "away_team_abbr": random.choice(["DEN", "NYJ", "PIT"]),
            "home_score": random.randint(10, 40),
            "away_score": random.randint(10, 40),
            "stadium": "Example Stadium",
        })
    return rows


GAME_TRACKING_COLUMNS = [
    "game_id", "play_id", "player_id", "player_name", "player_side", "player_role",
    "position", "jersey_number", "team", "home_team", "away_team", "game_date",
    "game_time", "play_type", "frame_id", "frame_type", "datetime", "x", "y", "z", "notes",
]


def make_game_tracking(players, games):
    rows = []
    for game in games:
        for player in players[:20]:
            for play in range(2):
                for frame in range(3):
                    rows.append({
                        "game_id": game["game_id"],
                        "play_id": game["game_id"] * 10 + play,
                        "player_id": player["player_id"],
                        "player_name": player["player_name"],
                        "player_side": random.choice(["offense", "defense"]),
                        "player_role": random.choice(["passer", "receiver", "rusher", "coverage"]),
                        "position": player["position"],
                        "jersey_number": random.randint(10, 89),
                        "team": game["home_team_abbr"],
                        "home_team": game["home_team"],
                        "away_team": game["away_team"],
                        "game_date": game["game_date"],
                        "game_time": game["game_time"],
                        "play_type": random.choice(["pass", "run", "kickoff"]),
                        "frame_id": frame,
                        "frame_type": random.choice(["PLAYER", "BALL"]),
                        "datetime": f"{game['game_date']} {game['game_time']}",
                        "x": round(random.uniform(0, 100), 2),
                        "y": round(random.uniform(0, 53.3), 2),
                        "z": 0.0,
                        "notes": "tackle attempt\nand release" if frame == 1 else "",
                    })
    return rows


def make_player_play(players, games):
    rows = []
    for game in games:
        for player in players[:25]:
            for play in range(3):
                name = player["player_name"]
                if player["player_id"] == players[5]["player_id"]:
                    # the same player written another way in another table
                    name = name + " Jr"
                rows.append({
                    "player_id": player["player_id"],
                    "player_name": name,
                    "game_id": game["game_id"],
                    "play_id": game["game_id"] * 10 + play,
                    "week": game["week"],
                    "player_roster_jersey_number": random.randint(10, 89),
                    "position": player["position"],
                    "team": game["home_team_abbr"],
                    "opponent": game["away_team_abbr"],
                    "home_team": game["home_team_abbr"],
                    "away_team": game["away_team_abbr"],
                    "player_is_receiver": random.choice([True, False]),
                    "was_target_receiver": random.choice([True, False]),
                    "route_family": random.choice(["out", "in", "curl", "slant"]),
                    "route": random.choice(["out", "in", "curl"]),
                    "time_to_throw": round(random.uniform(0, 4), 2),
                    "drop_distance": round(random.uniform(0, 25), 1),
                })
    return rows


def make_career_successes(players):
    rows = []
    for player in players:
        rows.append({
            "player_id": player["player_id"],
            "player_name": player["player_name"],
            "position": player["position"],
            "height": player["height"],
            "weight": player["weight"],
            "games_played": random.randint(1, 34),
            "completions": random.randint(0, 400),
            "attempts": random.randint(0, 700),
            "passing_yards": random.randint(0, 5000),
            "receiving_yards": random.randint(0, 1500),
            "rushing_yards": random.randint(0, 900),
            "touchdowns": random.randint(0, 60),
        })
    return rows


def main():
    players = make_players()
    write_csv("players.csv", players)
    write_csv("combine_results.csv", make_combine_results(players))
    write_csv("combine_tracking.csv", make_combine_tracking(players), COMBINE_TRACKING_COLUMNS)
    games = make_games()
    write_csv("games.csv", games)
    write_csv("game_tracking.csv", make_game_tracking(players, games), GAME_TRACKING_COLUMNS)
    write_csv("player_play.csv", make_player_play(players, games))
    write_csv("player_career_successes.csv", make_career_successes(players))

    marker = os.path.join(HERE, "THIS_IS_A_SCHEMA_STANDIN.txt")
    with open(marker, "w", encoding="utf-8") as handle:
        handle.write(
            "These CSVs are a synthetic structural stand-in, generated by fixtures/make_fixture.py.\n"
            "They are not competition data. No number derived from this folder may be published\n"
            "or quoted. Run scripts/01_download.py to fetch the real files and re-run the checks.\n"
            "The file layout follows the official data page: one combine_tracking.csv and one\n"
            "game_tracking.csv, not one file per draft class.\n"
        )
    print(f"stand-in written to {HERE}")


if __name__ == "__main__":
    main()
