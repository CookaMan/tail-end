#!/usr/bin/env python3
"""
The Tail End Calculator
=======================
Estimates how many more times you'll see someone in your lifetime, based on
how often you see them now.

Inspired by Tim Urban's "The Tail End" (Wait But Why, 2015). His point: when
you count the remaining time with someone in *visits* rather than years, the
number is often startlingly small, and you may already have used most of it.

The model
---------
  years left together = min(your years left, their years left)
  remaining visits    = visits per year * years left together

Life expectancy defaults to 80 and can be changed. You can also give the age
you were when you started seeing them and how often you saw them back then;
the program then estimates how much of your total time together is already
used up (Tim's "I've used 93% of my in-person parent time" point).

Run interactively:   python3 tail_end.py
Or with flags:       python3 tail_end.py --my-age 30 --their-age 60 --per-year 5
"""

import argparse
import shutil
import sys

UNITS = {
    "day": 365,
    "week": 52,
    "month": 12,
    "year": 1,
}


# Approximate remaining life expectancy (years) at a given age, US, both sexes
# (rounded from recent SSA period life tables). Used so that someone who has
# already outlived the "life expectancy" still gets a realistic estimate.
REMAINING_AT_AGE = [(0, 77), (10, 68), (20, 58), (30, 49), (40, 40), (50, 31),
                    (60, 23), (70, 15), (80, 8.5), (90, 4.3), (100, 2.2), (110, 1)]


def actuarial_remaining(age):
    pts = REMAINING_AT_AGE
    if age >= pts[-1][0]:
        return pts[-1][1]
    for (a0, r0), (a1, r1) in zip(pts, pts[1:]):
        if a0 <= age <= a1:
            return r0 + (r1 - r0) * (age - a0) / (a1 - a0)
    return pts[0][1]


def years_left(age, life_expectancy):
    return max(life_expectancy - age, actuarial_remaining(age) if age >= 60 else 0)


def years_left_together(my_age, their_age, my_le, their_le):
    return max(0.0, min(years_left(my_age, my_le), years_left(their_age, their_le)))


def estimate(my_age, their_age, per_year, my_le=80, their_le=80,
             known_since=None, past_per_year=None):
    together = years_left_together(my_age, their_age, my_le, their_le)
    remaining = per_year * together
    result = {
        "years_together": together,
        "remaining": remaining,
        "past": None,
        "pct_used": None,
    }
    if known_since is not None and known_since <= my_age:
        rate = past_per_year if past_per_year is not None else per_year
        past = rate * (my_age - known_since)
        result["past"] = past
        total = past + remaining
        result["pct_used"] = 100 * past / total if total else 0.0
    return result


def dot_grid(used, remaining, max_dots=1000):
    """Draw Tim Urban-style dots: ● = visits already had, ○ = visits left."""
    used, remaining = round(used), round(remaining)
    total = used + remaining
    if total == 0:
        return ""
    scale = 1
    if total > max_dots:
        scale = -(-total // max_dots)  # ceiling division
    u, r = round(used / scale), round(remaining / scale)
    width = min(50, max(10, shutil.get_terminal_size((80, 20)).columns - 4))
    dots = "●" * u + "○" * r
    lines = [dots[i:i + width] for i in range(0, len(dots), width)]
    out = "\n".join("  " + line for line in lines)
    legend = "  ● already seen   ○ still to come"
    if scale > 1:
        legend += f"   (each dot = {scale} visits)"
    return out + "\n\n" + legend


def ask(prompt, cast=float, default=None, allow_blank=False):
    while True:
        suffix = f" [{default}]" if default is not None else ""
        raw = input(f"{prompt}{suffix}: ").strip()
        if not raw:
            if default is not None:
                return cast(default)
            if allow_blank:
                return None
        try:
            val = cast(raw)
            if isinstance(val, (int, float)) and val < 0:
                raise ValueError
            return val
        except ValueError:
            print("  Please enter a non-negative number.")


def ask_frequency(prompt):
    print(f"{prompt}")
    print("  e.g. '3 week', '1 month', '2 year', '1 day'")
    while True:
        raw = input("  How often? ").strip().lower().split()
        try:
            count = float(raw[0])
            unit = raw[1].rstrip("s") if len(raw) > 1 else "year"
            if unit not in UNITS or count < 0:
                raise ValueError
            return count * UNITS[unit]
        except (ValueError, IndexError):
            print("  Try something like '2 month' or '4 year'.")


def interactive():
    print("\n=== The Tail End: How many more times will you see them? ===\n")
    name = input("Who are you thinking of? (name or relationship): ").strip() or "them"
    my_age = ask("Your age", float)
    their_age = ask(f"{name}'s age", float)
    per_year = ask_frequency(f"How often do you see {name} now?")
    my_le = ask("Your life expectancy", float, default=80)
    their_le = ask(f"{name}'s life expectancy", float, default=80)
    known_since = ask(f"How old were you when you started seeing {name} regularly? "
                      "(blank to skip)", float, allow_blank=True)
    past_per_year = None
    if known_since is not None:
        same = input(f"Did you see {name} more often in the past? (y/N): ").strip().lower()
        if same.startswith("y"):
            past_per_year = ask_frequency("On average, how often back then?")
    return dict(name=name, my_age=my_age, their_age=their_age, per_year=per_year,
                my_le=my_le, their_le=their_le, known_since=known_since,
                past_per_year=past_per_year)


def report(name, my_age, their_age, per_year, my_le, their_le,
           known_since=None, past_per_year=None, grid=True):
    r = estimate(my_age, their_age, per_year, my_le, their_le,
                 known_since, past_per_year)
    print("\n" + "-" * 60)
    print(f"You see {name} about {per_year:g} times a year.")
    print(f"Years you likely have left together: {r['years_together']:.1f}")
    print(f"\n  >> You'll see {name} about {round(r['remaining']):,} more times. <<\n")

    if r["remaining"] and per_year:
        if r["remaining"] < 100:
            print("  That's fewer than 100 visits. Each one counts.")
        if per_year < 365:
            n = r["remaining"]
            span = f"{n:.0f} days" if n < 60 else f"{n / 30.4:.0f} months" if n < 730 \
                else f"{n / 365:.1f} years"
            print(f"  If you saw them every day, you'd use it all up in ~{span},")
            print(f"  instead of spreading it over {r['years_together']:.0f} years.")

    if r["pct_used"] is not None:
        print(f"\n  You've already seen {name} about {round(r['past']):,} times.")
        print(f"  That's {r['pct_used']:.0f}% of all the time you'll ever spend "
              f"together. {100 - r['pct_used']:.0f}% remains.")
        if r["pct_used"] >= 75:
            print("  Like Tim Urban realized about his parents, you're in the tail end.")

    if grid:
        print()
        print(dot_grid(r["past"] or 0, r["remaining"]))
    print("-" * 60)
    print("Ways to stretch the tail end: live closer, see them more often,")
    print("and make the visits you have count.\n")
    return r


def main(argv=None):
    p = argparse.ArgumentParser(description="Estimate how many more times you'll see someone.")
    p.add_argument("--name", default="them")
    p.add_argument("--my-age", type=float)
    p.add_argument("--their-age", type=float)
    p.add_argument("--per-year", type=float, help="Visits per year right now")
    p.add_argument("--my-le", type=float, default=80, help="Your life expectancy (default 80)")
    p.add_argument("--their-le", type=float, default=80, help="Their life expectancy (default 80)")
    p.add_argument("--known-since", type=float, help="Your age when you started seeing them")
    p.add_argument("--past-per-year", type=float, help="Average visits per year in the past")
    p.add_argument("--no-grid", action="store_true", help="Skip the dot visualization")
    a = p.parse_args(argv)

    if a.my_age is None or a.their_age is None or a.per_year is None:
        try:
            params = interactive()
        except (KeyboardInterrupt, EOFError):
            print()
            sys.exit(0)
    else:
        params = dict(name=a.name, my_age=a.my_age, their_age=a.their_age,
                      per_year=a.per_year, my_le=a.my_le, their_le=a.their_le,
                      known_since=a.known_since, past_per_year=a.past_per_year)
    report(**params, grid=not a.no_grid)


if __name__ == "__main__":
    main()
