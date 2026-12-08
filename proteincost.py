#!/usr/bin/env python3
"""Price protein by the gram instead of by the package.

Takes a food's package price, the protein grams in that package, and an
optional digestibility score, then prints the raw and adjusted cost per
gram, the weekly cost at your daily protein dose, and the priciest and
cheapest rows when a list is fed in. Defaults come from a published
cost-per-gram audit at 150 g protein a day. Standard library only.

Examples:
    proteincost --price 1.60 --grams 113 --name "dry lentils (1 lb)"
    proteincost --price 3.50 --grams 100 --score 1.0 --name "chicken breast (1 lb)"
    proteincost --dose 150
    proteincost --compare 1.60 113 1.60 95 --names "lentils,black beans"
"""
import argparse
import json
import sys

# Defaults follow the audited shelf prices (discount-tier US grocery):
# food, price paid, protein grams in package, typical PDCAAS score.
AUDIT_ROWS = [
    ("dry lentils (1 lb)", 1.60, 113, 0.70),
    ("dry black beans (1 lb)", 1.60, 95, 0.65),
    ("peanut butter (16 oz)", 2.50, 113, 0.50),
    ("whole milk (1 gal)", 3.30, 125, 1.00),
    ("pork loin (1 lb)", 2.80, 100, 1.00),
    ("whey concentrate (5 lb)", 60.00, 1815, 1.00),
    ("chicken breast (1 lb)", 3.50, 100, 1.00),
    ("eggs (1 dozen large)", 2.60, 75, 1.00),
    ("canned chicken (12.5 oz)", 2.60, 65, 1.00),
    ("canned beans (15 oz)", 0.90, 20, 0.65),
    ("canned tuna (5 oz)", 1.00, 20, 0.90),
    ("firm tofu (14 oz)", 2.00, 40, 1.00),
    ("cottage cheese (24 oz)", 4.50, 75, 1.00),
    ("greek yogurt tub (32 oz)", 5.50, 90, 1.00),
]


def cost_per_gram(price, grams, score=None):
    """Return (raw cost per gram, adjusted cost per gram).

    The adjusted figure divides by the digestibility score, so a 0.7
    score raises the effective price. A score of 1.0 or None leaves the
    raw figure untouched. Raises ValueError on a non-positive price or
    protein count, or a score outside (0, 1].
    """
    if price <= 0:
        raise ValueError("price must be positive")
    if grams <= 0:
        raise ValueError("protein grams must be positive")
    if score is not None and not (0 < score <= 1.0):
        raise ValueError("digestibility score must be in (0, 1.0]")
    raw = price / grams
    adj = raw / score if score else raw
    return raw, adj


def weekly_cost(adj, dose):
    """Weekly protein spend at `dose` grams per day, 7 days."""
    if dose <= 0:
        raise ValueError("daily dose must be positive")
    return adj * dose * 7


def best_and_worst(rows):
    """Return the cheapest and priciest rows by adjusted cost per gram."""
    if not rows:
        raise ValueError("no rows given")
    ranked = sorted(rows, key=lambda r: r[4])
    return ranked[0], ranked[-1]


def fmt_rows(rows):
    lines = []
    for name, price, grams, score, raw, adj in rows:
        if score and score < 1.0:
            lines.append(
                f"{name:28s} ${price:>6.2f}  {grams:>5.0f} g  "
                f"score {score:.2f}  ${raw:.3f}/g raw  ${adj:.3f}/g usable"
            )
        else:
            lines.append(
                f"{name:28s} ${price:>6.2f}  {grams:>5.0f} g  "
                f"${raw:.3f}/g"
            )
    return lines


def build_parser():
    p = argparse.ArgumentParser(
        prog="proteincost",
        description="Price protein sources by cost per usable gram.",
    )
    p.add_argument("--price", type=float, help="package price in dollars")
    p.add_argument("--grams", type=float, help="protein grams in the package")
    p.add_argument("--score", type=float, default=None,
                   help="digestibility score in (0, 1.0], e.g. 0.7 for lentils")
    p.add_argument("--name", default="item", help="label for the row")
    p.add_argument("--dose", type=float, default=150,
                   help="daily protein target in grams (default 150)")
    p.add_argument("--table", action="store_true",
                   help="run the full audited price table")
    p.add_argument("--compare", nargs=4, type=float, metavar=("P1", "G1", "P2", "G2"),
                   help="compare two price/gram pairs")
    p.add_argument("--names", default="first,second",
                   help="labels for the --compare pair, comma separated")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.compare:
            n1, n2 = (args.names.split(",") + ["second"])[:2]
            r1a, r1b = cost_per_gram(args.compare[0], args.compare[1])
            r2a, r2b = cost_per_gram(args.compare[2], args.compare[3])
            if args.json:
                print(json.dumps({
                    "items": [
                        {"name": n1.strip(), "raw_per_gram": round(r1a, 4),
                         "usable_per_gram": round(r1b, 4)},
                        {"name": n2.strip(), "raw_per_gram": round(r2a, 4),
                         "usable_per_gram": round(r2b, 4)},
                    ],
                    "cheaper": n1.strip() if r1b < r2b else n2.strip(),
                }))
                return 0
            winner = n1.strip() if r1b < r2b else n2.strip()
            print(f"{n1.strip()}: ${r1b:.3f} per usable gram")
            print(f"{n2.strip()}: ${r2b:.3f} per usable gram")
            print(f"cheaper per usable gram: {winner}")
            if abs(r1b - r2b) < 1e-9:
                return 1
            return 0

        if args.table:
            rows = []
            for name, price, grams, score in AUDIT_ROWS:
                raw, adj = cost_per_gram(price, grams, score)
                rows.append((name, price, grams, score, raw, adj))
            cheapest, priciest = best_and_worst(rows)
            if args.json:
                print(json.dumps({
                    "dose_g_per_day": args.dose,
                    "rows": [
                        {"name": n, "price": p, "protein_g": g, "score": s,
                         "raw_per_gram": round(r, 4), "usable_per_gram": round(a, 4),
                         "week_at_dose": round(weekly_cost(a, args.dose), 2)}
                        for n, p, g, s, r, a in rows
                    ],
                    "cheapest": cheapest[0],
                    "priciest": priciest[0],
                }))
                return 0
            print(f"protein dose: {args.dose:g} g/day")
            print()
            for line in fmt_rows(rows):
                print(line)
            print()
            week_lo = weekly_cost(cheapest[5], args.dose)
            week_hi = weekly_cost(priciest[5], args.dose)
            print(f"cheapest usable gram: {cheapest[0]} (${cheapest[5]:.3f}/g, "
                  f"${week_lo:.2f}/week at {args.dose:g} g/day)")
            print(f"priciest usable gram: {priciest[0]} (${priciest[5]:.3f}/g, "
                  f"${week_hi:.2f}/week at {args.dose:g} g/day)")
            return 0

        if args.price is None or args.grams is None:
            build_parser().print_help()
            return 2
        raw, adj = cost_per_gram(args.price, args.grams, args.score)
        week = weekly_cost(adj, args.dose)
        if args.json:
            print(json.dumps({
                "name": args.name, "price": args.price, "protein_g": args.grams,
                "score": args.score, "raw_per_gram": round(raw, 4),
                "usable_per_gram": round(adj, 4),
                "week_at_dose": round(week, 2),
            }))
            return 0
        if args.score and args.score < 1.0:
            print(f"{args.name}: ${raw:.3f} per gram raw, "
                  f"${adj:.3f} per usable gram at score {args.score:.2f}")
        else:
            print(f"{args.name}: ${raw:.3f} per gram")
        print(f"week at {args.dose:g} g/day: ${week:.2f}")
        return 0
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
