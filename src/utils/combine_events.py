#!/usr/bin/env python3
"""
Combine US NOAA storm events with EU events (if provided) into all_storm_events.csv.
Expected inputs:
 - data/raw/noaa_storm_events.csv (US)
 - data/raw/eu_storm_events.csv (optional, same schema: date,event_type,severity_score,total_damage,region)
"""

import os

import pandas as pd


def main():
    us_path = "data/raw/noaa_storm_events.csv"
    eu_path = "data/raw/eu_storm_events.csv"

    if not os.path.exists(us_path):
        raise SystemExit("US events file not found: data/raw/noaa_storm_events.csv")

    us = pd.read_csv(us_path)
    us["region"] = us.get("region", "US")

    frames = [us]
    if os.path.exists(eu_path):
        eu = pd.read_csv(eu_path)
        eu["region"] = eu.get("region", "EU")
        frames.append(eu)

    all_events = pd.concat(frames, ignore_index=True)
    # Normalize date
    all_events["date"] = pd.to_datetime(all_events["date"]).dt.tz_localize(None)
    os.makedirs("data/raw", exist_ok=True)
    all_events.to_csv("data/raw/all_storm_events.csv", index=False)
    print(
        f"Combined events saved: {len(all_events)} rows -> data/raw/all_storm_events.csv"
    )


if __name__ == "__main__":
    main()
