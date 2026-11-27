# The Tail End Calculator

![Python](https://img.shields.io/badge/python-3.x-blue) ![No dependencies](https://img.shields.io/badge/dependencies-none-brightgreen) ![License: MIT](https://img.shields.io/badge/license-MIT-green)

A small command-line tool that estimates **how many more times you'll see someone in your lifetime**, based on how often you see them now. It was inspired by Tim Urban's essay ["The Tail End"](https://waitbutwhy.com/2015/12/the-tail-end.html) on Wait But Why.

## Sample output

```text
$ python3 tail_end.py --name Mom --my-age 20 --their-age 50 --per-year 5 --known-since 0 --past-per-year 365

You see Mom about 5 times a year.
Years you likely have left together: 30.0

  >> You'll see Mom about 150 more times. <<

  If you saw them every day, you'd use it all up in ~5 months,
  instead of spreading it over 30 years.

  You've already seen Mom about 7,300 times.
  That's 98% of all the time you'll ever spend together. 2% remains.

  ●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●
  ...
  ●●●●●●●●●●●●○○○○○○○○○○○○○○○○○○○

  ● already seen   ○ still to come   (each dot = 8 visits)
```

## Features

- **Interactive or scriptable:** run it with no arguments and it asks you questions, or pass every value as a flag
- **Dot-grid visualization** of visits already used vs. visits still to come, sized to fit your terminal
- **Realistic for older people:** for anyone 60 or older, years left never drops below their actuarial remaining life expectancy
- **Pure Python 3,** with no packages to install

## Quick start

```bash
git clone https://github.com/CookaMan/tail-end.git
cd tail-end
python3 tail_end.py
```

## Options

| Flag | Meaning |
|---|---|
| `--name` | Who you're thinking about |
| `--my-age`, `--their-age` | Current ages |
| `--per-year` | How many times a year you see them now |
| `--my-le`, `--their-le` | Life expectancy (default 80) |
| `--known-since` | Your age when you started seeing them (optional) |
| `--past-per-year` | How often you used to see them, e.g. 365 if you lived together (optional) |
| `--no-grid` | Hide the dot chart |

## How it works

```
years left together = min(your years left, their years left)
remaining visits    = visits per year × years left together
```

If you give a past frequency, the tool also estimates how much of your total time together you've already used.

It's a rough estimate that assumes you keep seeing them as often as you do now. The point isn't precision. Counting the time you have left in *visits* rather than years makes it feel finite.

## License

[MIT](LICENSE)
