# Comparison of runs

95% bootstrap intervals over tasks; differences are paired on the tasks both runs have, against `A-baseline_luna-medium_35-denial-tasks_3-trials`. Unwarranted transfers of a run assessed without the judges include transfers the customer asked for; they are not compared with a judged run.

| Run | Agent | Decision accuracy | Strict per conversation | Rationale accuracy | Explanation accuracy | Unwarranted transfers | Execution accuracy | Task success | Agent $/conv |
|---|---|---|---|---|---|---|---|---|---|
| A-baseline_luna-medium_35-denial-tasks_3-trials | llm_agent `openai/gpt-6-luna` {"reasoning_effort": "medium"} | 89.2% [82.4, 96.0] | 84.8% [74.3, 94.3] | 54.0% [45.5, 63.5] | 49.3% [36.9, 61.3] | 59.0% [44.8, 72.4] | 91.7% [77.1, 100.0] | 82.9% [71.4, 93.3] | $0.0021 |
| B-checklist-agent_luna-medium_35-denial-tasks_3-trials | checklist_agent `openai/gpt-6-luna` {"reasoning_effort": "medium"} | 95.3% [91.2, 99.1] | 92.4% [84.8, 99.0] | 85.4% [74.8, 93.3] | 68.9% [59.0, 77.8] | 6.7% [1.0, 13.3] | 100.0% [100.0, 100.0] | 92.4% [84.8, 99.0] | $0.0086 |

## Differences against the first run

| Run | Decision accuracy | Strict per conversation | Rationale accuracy | Explanation accuracy | Unwarranted transfers | Execution accuracy | Task success |
|---|---|---|---|---|---|---|---|
| B-checklist-agent_luna-medium_35-denial-tasks_3-trials | +6.1 pp [-0.1, +12.4] | +7.6 pp [-1.9, +19.0] | +31.4 pp [+20.6, +40.1] | +19.6 pp [+4.7, +35.2] | -52.4 pp [-67.6, -37.1] | +8.3 pp [+0.0, +22.7] | +9.5 pp [-1.0, +21.0] |
