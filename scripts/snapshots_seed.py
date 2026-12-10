"""Seed the hand-copied 'Top models by task' snapshots from openrouter.ai/rankings#task-spend.
OpenRouter publishes no feed for this chart, so each snapshot is typed in from the page.
To add a new snapshot, append rows to data/task_snapshots.csv and data/category_snapshots.csv."""
import csv
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "data"

def parse(block):
    rows = []
    for line in block.strip().splitlines():
        model, provider, share, chg = [x.strip() for x in line.split("|")]
        rows.append((model, provider, float(share), float(chg)))
    return rows

snaps = {
 ("2026-11-30", "spend"): (16.2, """
Claude Opus 5.5|anthropic|19.9|-3.2
Gemini 4 Neon|google|9.9|9.9
Kimi K3.1 Pro|moonshotai|9.0|8.4
Claude Fable 5.2|anthropic|6.3|6.3
DeepSeek V4.1 Flash 1017|deepseek|6.1|5.3
Gemini 4 Carbon|google|5.4|5.4
Claude Sonnet 5.5|anthropic|4.0|-1.5
GLM 5.3|z-ai|3.7|-1.8
GPT-6.1 Sol|openai|3.5|0.8
GPT-6.2 Astra|openai|2.3|2.3"""),
 ("2026-12-04", "spend"): (16.2, """
Claude Opus 5.5|anthropic|19.7|-5.2
Gemini 4 Neon|google|12.4|12.4
Kimi K3.1 Pro|moonshotai|9.5|8.0
DeepSeek V4.1 Flash 1017|deepseek|6.4|5.1
Claude Fable 5.2|anthropic|5.9|5.9
Gemini 4 Carbon|google|4.8|4.8
Claude Sonnet 5.5|anthropic|3.8|-2.3
GLM 5.3|z-ai|3.6|-1.3
GPT-6.2 Astra|openai|2.8|2.8
GPT-6.1 Sol|openai|2.8|-0.3"""),
 ("2026-12-04", "tokens"): (20.6, """
DeepSeek V4.1 Flash 1017|deepseek|39.5|30.8
Hy4 flash|tencent|16.6|16.6
DeepSeek V4.1 Flash|deepseek|5.0|-18.8
GLM 5.3 Flash|z-ai|3.5|-4.9
Muse Spark 1.3 Contributor|meta|2.7|-0.6
Claude Opus 5.5|anthropic|2.4|-0.8
Kimi K3.1 Pro|moonshotai|2.3|1.7
GPT-6 Luna|openai|2.3|-2.1
MiniMax M3.1 Flash|minimax|1.6|0.9
Gemini 4 Neon|google|1.4|1.4"""),
 ("2026-12-10", "spend"): (16.1, """
Claude Opus 5.5|anthropic|19.6|-6.4
Gemini 4 Neon|google|11.5|11.5
Kimi K3.1 Pro|moonshotai|11.0|6.6
Claude Fable 5.2|anthropic|5.9|5.8
DeepSeek V4.1 Flash 1017|deepseek|5.6|3.2
Gemini 4 Carbon|google|4.2|4.2
Claude Sonnet 5.5|anthropic|3.6|-3.2
GPT-6.2 Astra|openai|3.4|3.4
GLM 5.3|z-ai|3.1|-1.8
GPT-6.2 Sol|openai|2.6|2.6"""),
 ("2026-12-10", "tokens"): (19.9, """
DeepSeek V4.1 Flash 1017|deepseek|38.6|21.5
Hy4 flash|tencent|15.0|15.0
DeepSeek V4.1 Flash|deepseek|4.8|-10.8
GLM 5.3 Flash|z-ai|3.5|-4.8
Muse Spark 1.3 Contributor|meta|2.8|-1.0
Claude Opus 5.5|anthropic|2.7|-0.9
Kimi K3.1 Pro|moonshotai|2.7|1.1
GPT-6 Luna|openai|2.3|-1.8
MiniMax M3.1 Flash|minimax|1.6|0.3
Gemini 4 Neon|google|1.5|1.5"""),
}
with open(D / "task_snapshots.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["snapshot_date", "task", "metric", "rank", "model", "provider", "share_pct", "change_pts"])
    for (date, metric), (_, block) in snaps.items():
        for i, (m, p, s, c) in enumerate(parse(block), 1):
            w.writerow([date, "Implementation", metric, i, m, p, s, c])

cats = {
 ("2026-11-30", "spend"): dict(Software=39.0, Data=23.4, Information=13.8, Writing=7.0, Assistance=6.2, Creative=5.9, Media=4.2, Retrieval=0.1),
 ("2026-12-10", "spend"): dict(Software=39.3, Data=24.2, Information=13.5, Writing=6.8, Assistance=5.9, Creative=5.7, Media=4.1, Retrieval=0.1),
 ("2026-12-10", "tokens"): dict(Software=49.7, Data=24.4, Information=9.9, Assistance=5.7, Writing=4.8, Creative=3.6, Media=1.2, Retrieval=0.5),
}
with open(D / "category_snapshots.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["snapshot_date", "metric", "level", "name", "share_pct"])
    for (date, metric), d in cats.items():
        for k, v in d.items():
            w.writerow([date, metric, "category", k, v])
    for (date, metric), (task_share, _) in snaps.items():
        w.writerow([date, metric, "task", "Implementation", task_share])
print("ok")
