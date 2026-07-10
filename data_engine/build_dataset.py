"""Orchestrator: raw CSVs in, optimized JSON assets out.

Run directly: ./.venv/bin/python build_dataset.py
"""
import time

import numpy as np
import pandas as pd

import config
import elo
import era
import export
import ingest
import metrics
import registry
import scoring


def main():
    t0 = time.time()

    print("Loading match files...")
    matches = ingest.load_matches()
    print(f"  {len(matches):,} matches, {matches['year'].min()}-{matches['year'].max()}")

    print("Loading player registry and rankings...")
    players = registry.load_players()
    rankings = registry.load_rankings()
    year_end = registry.year_end_rankings(rankings)
    best_rank = registry.career_best_rank(rankings)
    print(f"  {len(players):,} players, {len(rankings):,} ranking snapshots")

    print("Computing chronological Elo ratings...")
    matches_elo = elo.compute_elo(matches)

    print("Building player-season aggregates...")
    player_seasons = metrics.build_player_seasons(matches_elo)
    print(f"  {len(player_seasons):,} player-seasons (>= {config.MIN_SEASON_MATCHES} matches)")

    print("Building era summary (depth + baseline strength)...")
    era_summary = era.build_era_summary(player_seasons, year_end)

    print("Attaching normalized scoring components...")
    player_seasons = scoring.attach_scoring_components(player_seasons, era_summary)

    print("Building player metadata table...")
    career = metrics.career_totals(player_seasons)
    career = career[career["career_matches"] >= config.MIN_CAREER_MATCHES]

    peak_year = (
        player_seasons.sort_values("season_elo_end")
        .groupby("player_id")
        .tail(1)[["player_id", "year"]]
        .rename(columns={"year": "peak_elo_year"})
    )
    career = career.merge(peak_year, on="player_id", how="left")

    if not players.empty:
        reg = players.copy()
        reg["registry_name"] = (reg["name_first"].fillna("") + " " + reg["name_last"].fillna("")).str.strip()
        reg["birth_year"] = reg["dob"].dt.year if "dob" in reg else np.nan
        career = career.merge(
            reg[["player_id", "registry_name", "hand", "ioc", "height", "birth_year"]],
            on="player_id", how="left",
        )
        career["name"] = career["registry_name"].where(career["registry_name"].str.len() > 0, career["name"])
        career = career.drop(columns=["registry_name"])
    else:
        for col in ["hand", "ioc", "height", "birth_year"]:
            career[col] = None

    if not best_rank.empty:
        career = career.merge(best_rank.rename("career_best_rank"), left_on="player_id", right_index=True, how="left")
    else:
        career["career_best_rank"] = None

    # Keep only the player-seasons belonging to a player who cleared the
    # career threshold, so the two exported tables stay consistent.
    keep_ids = set(career["player_id"])
    player_seasons = player_seasons[player_seasons["player_id"].isin(keep_ids)].reset_index(drop=True)

    print("Writing JSON assets...")
    export.export_all(career.reset_index(drop=True), player_seasons, era_summary)

    print(f"Done in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
