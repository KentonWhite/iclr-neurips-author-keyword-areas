"""Rebuild paper_areas.csv and results/ from data/ and terms.json. Standard library only.

A paper belongs to an area when one of its author keywords (split on "," in the list and on ";") contains one of the
area's terms, case ignored, and none of the area's exclusions. An area's share for a venue and year is the number of
distinct authors with a paper in the area over the number of distinct authors at that venue and year. Authors are
matched by name after Unicode NFKC normalization, case folding and whitespace collapsing.
"""
import ast
import csv
import json
from pathlib import Path
import unicodedata

HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / "terms.json").read_text())
TERMS, EXCLUDE = CONFIG["terms"], CONFIG["exclude"]


def author_key(name):
    return " ".join(unicodedata.normalize("NFKC", name).casefold().split())


def keywords(text):
    try:
        words = [k for k in ast.literal_eval(text) if isinstance(k, str)]
    except (ValueError, SyntaxError):
        words = text.split(",")
    return [p.strip().casefold() for k in words for p in k.split(";") if p.strip()]


def member(words, area):
    return any(any(t in w for t in TERMS[area]) and not any(x in w for x in EXCLUDE.get(area, ())) for w in words)


def main():
    share, venues = {}, {}
    (HERE / "results").mkdir(exist_ok=True)
    with (HERE / "paper_areas.csv").open("w", newline="") as pa, \
            (HERE / "results/area_author_share.csv").open("w", newline="") as sa:
        pw, sw = csv.writer(pa, lineterminator="\n"), csv.writer(sa, lineterminator="\n")
        pw.writerow(["venue", "year", "id", *TERMS])
        sw.writerow(["venue", "year", "area", "papers", "area_papers", "authors", "area_authors", "share"])
        for path in sorted((HERE / "data").glob("*/*.csv")):
            venue, year = path.parent.name, int(path.stem)
            venues.setdefault(venue, []).append(year)
            everyone, some, papers, rows = set(), {a: set() for a in TERMS}, {a: 0 for a in TERMS}, 0
            for row in csv.DictReader(path.open(encoding="utf-8")):
                rows += 1
                names = {author_key(a) for a in row["authors"].split(";")} - {""}
                everyone |= names
                words = keywords(row["keywords"])
                flags = [member(words, a) for a in TERMS]
                pw.writerow([venue, year, row["id"], *(int(f) for f in flags)])
                for a, f in zip(TERMS, flags):
                    if f:
                        papers[a] += 1
                        some[a] |= names
            for a in TERMS:
                share[venue, year, a] = len(some[a]) / len(everyone)
                sw.writerow([venue, year, a, rows, papers[a], len(everyone), len(some[a]), share[venue, year, a]])

    years = sorted({y for ys in venues.values() for y in ys})
    with (HERE / "results/area_yoy.csv").open("w", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(["area", "venue", *years[1:]])
        for a in TERMS:
            change = {y: {v: 100 * (share[v, y, a] - share[v, y - 1, a]) for v in venues
                          if (v, y, a) in share and (v, y - 1, a) in share} for y in years[1:]}
            for v in [*venues, "mean"]:
                w.writerow([a, v, *[sum(change[y].values()) / len(change[y]) if v == "mean" else change[y].get(v, "")
                                    for y in years[1:]]])
    with (HERE / "results/combined_share.csv").open("w", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(["area", *years])
        for a in TERMS:
            combined = {}
            for y in years:
                here = [share[v, y, a] for v in venues if (v, y, a) in share]
                if len(here) == len(venues):
                    combined[y] = 100 * sum(here) / len(here)
                else:
                    combined[y] = combined[y - 1] + sum(100 * (share[v, y, a] - share[v, y - 1, a])
                                                        for v in venues if (v, y, a) in share) / len(here)
            w.writerow([a, *combined.values()])


if __name__ == "__main__":
    main()
