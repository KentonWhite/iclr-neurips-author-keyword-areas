"""Share of first-time authors in each area, ICLR and NeurIPS 2023-2026. Standard library only.

A venue-year's first-time author is an OpenReview profile ID (author_ids in data/) with no paper at any ICLR or
NeurIPS of an earlier year in data/ (2021 on). The newcomer share of an area is the fraction of the venue-year's
first-time authors with a paper in the area. Areas use the author-keyword rule of compute_shares.py. NeurIPS 2026 has
no author keywords, so NeurIPS first-time authors in 2025 and 2026 are also put in areas by abstract_areas.csv (title
and abstract), and NeurIPS's 2025 to 2026 change compares those two.
The combined share is the mean of ICLR and NeurIPS keyword shares in 2023-2025, and 2026 is 2025 plus the mean of
ICLR's keyword change and NeurIPS's abstract change.
Writes results/newcomer_share.csv (per venue, year, area and rule) and results/newcomer_combined.csv.
"""
import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from compute_shares import ABSTRACT_ONLY, TERMS, keywords, member  # noqa: E402
YEARS = range(2023, 2027)


def main():
    by_abstract = {(r["venue"], int(r["year"]), r["id"]): {a for a in TERMS if r[a] == "1"}
                   for r in csv.DictReader((HERE / "abstract_areas.csv").open(encoding="utf-8"))}
    papers = {}
    for path in sorted((HERE / "data").glob("*/*.csv")):
        venue, year = path.parent.name, int(path.stem)
        rows = list(csv.DictReader(path.open(encoding="utf-8")))
        ids = [frozenset(i.strip() for i in r["author_ids"].split(";") if i.strip()) for r in rows]
        if (venue, year) not in ABSTRACT_ONLY:
            papers[venue, year, "keywords"] = [(i, {a for a in TERMS if member(keywords(r["keywords"]), a)})
                                               for i, r in zip(ids, rows)]
        if any((venue, year, r["id"]) in by_abstract for r in rows):
            papers[venue, year, "abstract"] = [(i, by_abstract[venue, year, r["id"]]) for i, r in zip(ids, rows)]
    share = {}
    (HERE / "results").mkdir(exist_ok=True)
    with (HERE / "results/newcomer_share.csv").open("w", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(["venue", "year", "area", "rule", "newcomers", "area_newcomers", "share"])
        for (venue, year, rule), ps in sorted(papers.items()):
            if year not in YEARS:
                continue
            before = {i for (v, y, r), qs in papers.items() if y < year and r == "keywords" for ids, _ in qs
                      for i in ids}
            new = {i for ids, _ in ps for i in ids} - before
            for a in TERMS:
                inside = {i for ids, areas in ps if a in areas for i in ids} & new
                share[venue, year, a, rule] = len(inside) / len(new)
                w.writerow([venue, year, a, rule, len(new), len(inside), share[venue, year, a, rule]])
    venues = sorted({v for v, _, _ in papers})
    with (HERE / "results/newcomer_combined.csv").open("w", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(["area", *YEARS])
        for a in TERMS:
            c = {}
            for y in YEARS:
                here = [share[v, y, a, "keywords"] for v in venues if (v, y, a, "keywords") in share]
                if len(here) == len(venues):
                    c[y] = 100 * sum(here) / len(here)
                else:
                    steps = []
                    for v in venues:
                        rule = "abstract" if (v, y) in ABSTRACT_ONLY else "keywords"
                        steps.append(100 * (share[v, y, a, rule] - share[v, y - 1, a, rule]))
                    c[y] = c[y - 1] + sum(steps) / len(steps)
            w.writerow([a, *c.values()])


if __name__ == "__main__":
    main()
