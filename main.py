#!/usr/bin/env python3
"""
MusikUpdate — Personalized music newsletter via WhatsApp.

Delivers twice a week:
  - Friday: New releases (album release day)
  - Monday: Weekly roundup to start your week

Usage:
  python main.py                  # Auto-detect day and send appropriate edition
  python main.py --friday         # Force Friday edition
  python main.py --monday         # Force Monday edition
  python main.py --schedule       # Run on a schedule (Friday + Monday at 9am)
  python main.py --dry-run        # Print newsletter without sending
"""

import argparse
import sys
from datetime import datetime

import schedule
import time

from config.settings import AOTY_MIN_SCORE
from profile.aggregator import build_profile
from sources.aoty import get_new_releases, get_highest_rated
from sources.pitchfork import get_latest_reviews, get_best_new_music
from engine.curator import curate
from delivery.formatter import format_friday, format_monday
from delivery.whatsapp import send_message


def run_friday(dry_run: bool = False):
    """Friday edition: new releases dropping today."""
    print("\n=== MusikUpdate — Friday New Releases ===\n")

    print("[1/3] Building your taste profile...")
    taste = build_profile()

    print("[2/3] Fetching new releases...")
    aoty_albums = get_new_releases(min_score=AOTY_MIN_SCORE)
    print(f"       AOTY: {len(aoty_albums)} albums (score >= {AOTY_MIN_SCORE})")

    pitchfork_reviews = get_latest_reviews()
    print(f"       Pitchfork: {len(pitchfork_reviews)} reviews")

    print("[3/3] Curating your newsletter...")
    ranked = curate(aoty_albums, pitchfork_reviews, taste, max_results=10)
    newsletter = format_friday(ranked)

    if dry_run:
        print("\n--- DRY RUN ---\n")
        print(newsletter)
    else:
        print("\nSending via WhatsApp...")
        result = send_message(newsletter)
        print(f"Done! Status: {result['status']}")


def run_monday(dry_run: bool = False):
    """Monday edition: weekly roundup of best music."""
    print("\n=== MusikUpdate — Monday Roundup ===\n")

    print("[1/3] Building your taste profile...")
    taste = build_profile()

    print("[2/3] Fetching best-reviewed music this week...")
    aoty_albums = get_highest_rated(min_score=AOTY_MIN_SCORE)
    print(f"       AOTY: {len(aoty_albums)} albums (score >= {AOTY_MIN_SCORE})")

    pitchfork_bnm = get_best_new_music()
    print(f"       Pitchfork Best New Music: {len(pitchfork_bnm)} picks")

    print("[3/3] Curating your newsletter...")
    ranked = curate(aoty_albums, pitchfork_bnm, taste, max_results=10)
    newsletter = format_monday(ranked)

    if dry_run:
        print("\n--- DRY RUN ---\n")
        print(newsletter)
    else:
        print("\nSending via WhatsApp...")
        result = send_message(newsletter)
        print(f"Done! Status: {result['status']}")


def run_auto(dry_run: bool = False):
    """Auto-detect which edition to run based on the day."""
    day = datetime.now().weekday()  # 0=Monday, 4=Friday
    if day == 4:
        run_friday(dry_run=dry_run)
    elif day == 0:
        run_monday(dry_run=dry_run)
    else:
        print(f"Today is {datetime.now().strftime('%A')} — no edition scheduled.")
        print("Use --friday or --monday to force an edition.")


def run_schedule():
    """Run on a persistent schedule: Friday 9am and Monday 9am."""
    print("MusikUpdate scheduler started.")
    print("  - Friday editions at 09:00")
    print("  - Monday editions at 09:00")
    print("Press Ctrl+C to stop.\n")

    schedule.every().friday.at("09:00").do(run_friday)
    schedule.every().monday.at("09:00").do(run_monday)

    while True:
        schedule.run_pending()
        time.sleep(60)


def main():
    parser = argparse.ArgumentParser(description="MusikUpdate — Your personalized music newsletter")
    parser.add_argument("--friday", action="store_true", help="Run Friday new releases edition")
    parser.add_argument("--monday", action="store_true", help="Run Monday roundup edition")
    parser.add_argument("--schedule", action="store_true", help="Run on a persistent schedule")
    parser.add_argument("--dry-run", action="store_true", help="Print newsletter without sending")
    args = parser.parse_args()

    if args.schedule:
        run_schedule()
    elif args.friday:
        run_friday(dry_run=args.dry_run)
    elif args.monday:
        run_monday(dry_run=args.dry_run)
    else:
        run_auto(dry_run=args.dry_run)


if __name__ == "__main__":
    main()
