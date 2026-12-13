"""Median posted pay and number of open research postings, AI safety against frontier development, at OpenAI and
Anthropic. Standard library only.

Reads the job boards saved on 2026-12-05 in lab_jobs/: OpenAI (https://jobs.ashbyhq.com/openai, Ashby posting API with
compensation) and Anthropic (https://job-boards.greenhouse.io/anthropic, Greenhouse board API with content).
Only research roles are kept: titles containing "researcher", "research engineer", "research scientist" or "RE/RS".
OpenAI: a role's group is its team. Safety = Safety Systems, Alignment; frontier development = Training, Post-training,
Foundations. Anthropic postings carry no team, so the group comes from the title: safety titles contain one of
SAFETY_TERMS, frontier titles one of FRONTIER_TERMS, and a title matching both or neither is dropped.
Pay is the posted annual base range in US dollars (equity not included); placeholder ranges under $1,000 are dropped.
Postings without a US-dollar range are left out of pay but counted as postings.
Writes results/lab_pay_roles.csv (one row per role with pay), results/lab_pay_summary.csv (roles and median minimum,
maximum and midpoint per lab and group) and results/lab_job_counts.csv (postings per lab and group).
"""
import csv
import gzip
import html
import json
from pathlib import Path
import re
from statistics import median

HERE = Path(__file__).resolve().parent
OPENAI_TEAMS = {"Safety Systems": "AI safety", "Alignment": "AI safety",
                "Training": "Frontier development", "Post-training": "Frontier development",
                "Foundations": "Frontier development"}
SAFETY_TERMS = ["alignment", "interpretability", "safeguards", "safety", "monitoring", "red team"]
FRONTIER_TERMS = ["pretraining", "pre-training", "post-training", "reinforcement learning", " rl", "finetuning",
                  "tokens", "scaling"]
USD = re.compile(r"^\$([\d.]+)K\s*[–-]\s*\$([\d.]+)K")
SPANS = re.compile(r'<div class="pay-range"><span>\$([\d,]+)</span><span class="divider">.</span><span>\$([\d,]+) USD')
GROUPS = ("AI safety", "Frontier development")


def load(lab):
    with gzip.open(HERE / "lab_jobs" / f"{lab}.json.gz", "rt", encoding="utf-8") as f:
        return json.load(f)["jobs"]


def research(title):
    t = title.casefold()
    return any(k in t for k in ("researcher", "research engineer", "research scientist", "re/rs"))


def postings():
    """Yield (lab, group, team, title, min_usd or None, max_usd or None) for every research posting in a group."""
    for job in load("openai"):
        group = OPENAI_TEAMS.get(job["team"])
        if group and research(job["title"]):
            m = USD.match((job.get("compensation") or {}).get("compensationTierSummary") or "")
            pay = (1000 * float(m[1]), 1000 * float(m[2])) if m else (None, None)
            yield ("OpenAI", group, job["team"], job["title"], *pay)
    for job in load("anthropic"):
        title = job["title"].strip()
        t = " " + title.casefold().replace("(", " ")
        safety, frontier = any(s in t for s in SAFETY_TERMS), any(f in t for f in FRONTIER_TERMS)
        if safety != frontier and research(title):
            m = SPANS.search(html.unescape(html.unescape(job["content"])))
            pay = (float(m[1].replace(",", "")), float(m[2].replace(",", ""))) if m else (None, None)
            if pay[1] is not None and pay[1] < 1000:
                pay = (None, None)
            yield ("Anthropic", "AI safety" if safety else "Frontier development", "", title, *pay)


def main():
    rows = list(postings())
    paid = sorted(r for r in rows if r[4] is not None)
    (HERE / "results").mkdir(exist_ok=True)
    with (HERE / "results/lab_pay_roles.csv").open("w", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(["lab", "group", "team", "title", "min_usd", "max_usd"])
        w.writerows([*r[:4], int(r[4]), int(r[5])] for r in paid)
    with (HERE / "results/lab_pay_summary.csv").open("w", newline="") as out, \
            (HERE / "results/lab_job_counts.csv").open("w", newline="") as cnt:
        w, c = csv.writer(out, lineterminator="\n"), csv.writer(cnt, lineterminator="\n")
        w.writerow(["lab", "group", "roles", "median_min_usd", "median_max_usd", "median_mid_usd"])
        c.writerow(["lab", "group", "postings"])
        for lab in ("OpenAI", "Anthropic", "Both"):
            for group in GROUPS:
                sel = [r for r in paid if r[1] == group and lab in ("Both", r[0])]
                w.writerow([lab, group, len(sel), median(r[4] for r in sel), median(r[5] for r in sel),
                            median((r[4] + r[5]) / 2 for r in sel)])
                c.writerow([lab, group, sum(r[1] == group and lab in ("Both", r[0]) for r in rows)])


if __name__ == "__main__":
    main()
