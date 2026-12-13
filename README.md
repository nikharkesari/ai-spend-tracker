# AI Model Spend Tracker

A weekly-updated dashboard of the AI model market on [OpenRouter](https://openrouter.ai/rankings): who gets the money, who does the work, and what a token actually costs.

It started from a LinkedIn post arguing Anthropic is losing coding share to cheaper models. The post read model by model. This dashboard groups models by company and puts spend next to usage, because the two tell different stories:

- In coding, Anthropic models take about 29% of the spend but appear for under 3% of the tokens.
- A Claude Opus 5.5 token costs roughly 50× a DeepSeek V4.1 Flash token in practice.
- Anthropic's newer Claude Fable 5.2 picked up much of the share Opus lost.

## What's on the dashboard

| Section | Source |
|---|---|
| Weekly token share by company since Jan 2025 (all usage / programming) | OpenRouter Datasets API |
| List prices per model, saved each week | OpenRouter Models API |
| Coding spend vs tokens, "price paid" per token, per-snapshot trend | "Top models by task" chart on openrouter.ai/rankings, copied weekly |
| Muse Spark (Meta) weekly tokens, share and rank | OpenRouter Datasets API (change `TRACKED` in index.html to follow another model family) |

"Price paid" = share of spend ÷ share of tokens, so 1.0× is the average price per token in that task. It reflects real spending, including caching discounts and the input/output mix.

## Who the data covers

Developers, startups and apps routing calls through OpenRouter. Large companies buying directly from model providers, and subscription users (Claude Code, ChatGPT), are mostly not in it.

## How it updates

- **Every Monday 06:00 UTC** a GitHub Action runs `scripts/fetch_openrouter.py`, commits the new CSVs in `data/`, and redeploys the site to GitHub Pages. The OpenRouter API key is a repository secret.
- **Coding-task snapshots** have no API. They are copied from the rankings page into `data/task_snapshots.csv` and pushed separately.

## Run it locally

```bash
export OPENROUTER_API_KEY=...        # a free key from openrouter.ai
python scripts/fetch_openrouter.py   # writes data/*.csv
python -m http.server 8000           # open http://localhost:8000
```

## Files

- `index.html`: the dashboard (static HTML + d3).
- `scripts/fetch_openrouter.py`: fetches usage history and prices.
- `scripts/snapshots_seed.py`: the first hand-copied task snapshots.
- `data/`: the CSVs the dashboard reads.
- `artifact/`: an earlier version built as a Claude artifact.

## Data licence

OpenRouter usage data is CC BY 4.0. Source: OpenRouter (openrouter.ai/rankings).
