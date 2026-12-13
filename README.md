# ICLR and NeurIPS author-keyword research areas

Accepted papers at ICLR 2021–2026 and NeurIPS 2021–2026 with their author-supplied keywords, and the share of each
conference's distinct authors who published in ten research areas. Areas are assigned by a fixed term rule on the
authors' own keywords. No curated lists, classifiers or hand labels are used.

## Contents

| Path | What it holds |
|---|---|
| `data/{iclr,neurips}/{year}.csv` | One row per accepted paper: OpenReview id, title, authors, author_ids, keywords, primary_area, venue, url |
| `abstract_areas.csv` | NeurIPS 2025 and 2026, one 0/1 column per area, matching the terms against title and abstract |
| `terms.json` | Area terms and exclusions |
| `paper_areas.csv` | One row per paper, the rule used (keywords or abstract), one 0/1 column per area |
| `results/area_author_share.csv` | Papers, area papers, distinct authors, area authors and share, per venue, year, area and rule |
| `results/area_yoy.csv` | Year-over-year change in share (percentage points) per venue, and the mean of the venues, 2022–2026 |
| `results/combined_share.csv` | Share (percent) combining the two venues, 2021–2026 |
| `compute_shares.py` | Rebuilds `paper_areas.csv` and `results/` from `data/`, `abstract_areas.csv` and `terms.json` (Python standard library only) |
| `compute_newcomers.py` | Rebuilds `results/newcomer_share.csv` and `results/newcomer_combined.csv`, the share of first-time authors in each area |
| `lab_jobs/{openai,anthropic}.json.gz` | OpenAI and Anthropic job boards, accessed 2026-12-05 |
| `compute_pay.py` | Rebuilds `results/lab_pay_roles.csv`, `results/lab_pay_summary.csv` and `results/lab_job_counts.csv` from `lab_jobs/` |
| `UPSTREAM.txt` | Source repository and commit |

Papers per file:

| Year | ICLR | NeurIPS |
|---|---|---|
| 2021 | 859 | 2,632 |
| 2022 | 1,094 | 2,671 |
| 2023 | 1,573 | 3,218 |
| 2024 | 2,260 | 4,035 |
| 2025 | 3,703 | 5,286 |
| 2026 | 5,351 | 7,895 |

## Method

A paper belongs to an area when one of its author keywords contains one of the area's terms, case ignored, and none
of the area's exclusions. Keywords are split on list items and on semicolons. A paper can belong to several areas.

| Area | Terms |
|---|---|
| AI safety | safety, jailbreak, red teaming, red-teaming, adversarial robustness, adversarial attack, adversarial example, adversarial training, backdoor, data poisoning, mechanistic interpretability, unlearning, reward hacking, deception, guardrail, ai alignment, llm alignment, safety alignment, value alignment |
| Model development | pretraining, pre-training, scaling law, mixture of experts, mixture-of-experts, foundation model |
| AI agents | agentic, llm agent, language agent, ai agent, web agent, gui agent, computer use, tool use, tool learning, multi-agent system |
| LLM reasoning | chain of thought, chain-of-thought, reasoning model, llm reasoning, mathematical reasoning, test-time scaling |
| RL for LLMs | rlvr, verifiable reward, process reward, grpo, rlhf, reinforcement learning from human feedback |
| Physical AI | robot, embodied, vision-language-action, autonomous driving, humanoid, locomotion, robotic manipulation, robot manipulation |
| World models | world model |
| AI for science | ai for science, scientific discovery, molecul, protein, drug discovery, materials, chemistry, physics-informed, partial differential equation, weather, climate |
| Quantum AI | quantum (excluding quantum chemistry) |
| Frontier capabilities | the union of model development, LLM reasoning and RL for LLMs |

An area's share for a venue and year is the number of distinct authors with at least one paper in the area divided
by the number of distinct authors at that venue and year. Authors are matched by name after Unicode NFKC
normalization, case folding and whitespace collapsing.

Year-over-year changes are taken within each venue, and the reported change is the mean of the venues that have both
years.

NeurIPS 2026 did not ask authors for keywords, so its papers have none. For NeurIPS 2026, a paper belongs to an area
when its title or abstract contains one of the area's terms, with the same exclusions. NeurIPS 2025 is matched the same
way in `abstract_areas.csv`, so NeurIPS's 2025 to 2026 change compares two years matched by one rule. Title-and-abstract
matching gives higher shares than keyword matching, so only that change is used, not the NeurIPS 2026 share itself.

The combined share is the mean of the two venues' keyword shares in 2021–2025. NeurIPS 2026 has no keyword share, so
the 2026 combined share is the 2025 combined share plus the mean of ICLR's and NeurIPS's changes from 2025 to 2026. The step between any two years then equals the mean
within-venue change, and a venue missing from a year cannot create a step.

## First-time authors

A first-time author has no paper at an earlier ICLR or NeurIPS since 2021, matched by OpenReview profile ID
(`author_ids`). The newcomer share of an area is the fraction of a venue-year's first-time authors with a paper in the
area, by the same keyword rule. NeurIPS first-time authors in 2025 and 2026 are also matched on title and abstract
(`abstract_areas.csv`), and the 2026 combined share chains NeurIPS's abstract change with ICLR's keyword change, as for
the author shares. Years 2023–2026.

## Lab pay and postings

Research postings (titles with researcher, research engineer, research scientist or RE/RS) on the OpenAI job board
(https://jobs.ashbyhq.com/openai) and the Anthropic job board (https://job-boards.greenhouse.io/anthropic), accessed
2026-12-05. OpenAI roles are grouped by team: AI safety = Safety Systems and Alignment; frontier development =
Training, Post-training and Foundations. Anthropic postings have no team, so titles decide: AI safety titles name
alignment, interpretability, safeguards, safety, monitoring or red team; frontier titles name pretraining,
post-training, reinforcement learning, RL, finetuning, tokens or scaling; titles naming both are dropped. Pay is the
posted annual base range in US dollars, without equity, and the summary gives medians of the minimum, maximum and
midpoint. Every research posting in a group is counted in `lab_job_counts.csv`, with or without a pay range.

## Reproduce

```bash
python3 compute_shares.py
python3 compute_newcomers.py
python3 compute_pay.py
```

## Source

Paper records come from the AI Safety Research Tracker (https://github.com/SomaxSoma/AI-Safety-Research-Tracker,
branch `reorganize-multi-conference`, commit in `UPSTREAM.txt`), which collected accepted papers and their metadata
from OpenReview. NeurIPS 2026 papers were downloaded from the OpenReview API (venue `NeurIPS.cc/2026/Conference`)
on 2026-12-13. Abstracts and TL;DRs are left out of this repository; `abstract_areas.csv` holds only the match result. The upstream repository has no license file.
