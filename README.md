# ICLR and NeurIPS author-keyword research areas

Accepted papers at ICLR 2021–2026 and NeurIPS 2021–2025 with their author-supplied keywords, and the share of each
conference's distinct authors who published in ten research areas. Areas are assigned by a fixed term rule on the
authors' own keywords. No curated lists, classifiers or hand labels are used.

## Contents

| Path | What it holds |
|---|---|
| `data/{iclr,neurips}/{year}.csv` | One row per accepted paper: OpenReview id, title, authors, author_ids, keywords, primary_area, venue, url |
| `terms.json` | Area terms and exclusions |
| `paper_areas.csv` | One row per paper, one 0/1 column per area |
| `results/area_author_share.csv` | Papers, area papers, distinct authors, area authors and share, per venue, year and area |
| `results/area_yoy.csv` | Year-over-year change in share (percentage points) per venue, and the mean of the venues, 2022–2026 |
| `results/combined_share.csv` | Share (percent) combining the two venues, 2021–2026 |
| `compute_shares.py` | Rebuilds `paper_areas.csv` and `results/` from `data/` and `terms.json` (Python standard library only) |
| `UPSTREAM.txt` | Source repository and commit |

Papers per file:

| Year | ICLR | NeurIPS |
|---|---|---|
| 2021 | 859 | 2,632 |
| 2022 | 1,094 | 2,671 |
| 2023 | 1,573 | 3,218 |
| 2024 | 2,260 | 4,035 |
| 2025 | 3,703 | 5,286 |
| 2026 | 5,351 | not yet released |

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
years. The 2026 change is ICLR only.

The combined share is the mean of the two venues' shares in 2021–2025. 2026 has ICLR only, so its combined share is
the 2025 combined share plus ICLR's change from 2025 to 2026. The step between any two years then equals the mean
within-venue change, and a venue missing from a year cannot create a step.

## Reproduce

```bash
python3 compute_shares.py
```

## Source

Paper records come from the AI Safety Research Tracker (https://github.com/SomaxSoma/AI-Safety-Research-Tracker,
branch `reorganize-multi-conference`, commit in `UPSTREAM.txt`), which collected accepted papers and their metadata
from OpenReview. Abstracts and TL;DRs are left out of this repository. The upstream repository has no license file.
