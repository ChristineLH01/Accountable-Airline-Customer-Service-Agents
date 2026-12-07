# Comparison of runs

95% bootstrap intervals over tasks; differences are paired on the tasks both runs have, against `A-baseline_luna-medium_all-tasks_3-trials`. Unwarranted transfers of a run assessed without the judges include transfers the customer asked for; they are not compared with a judged run.

| Run | Agent | Decision accuracy | Strict per conversation | Rationale accuracy | Explanation accuracy | Unwarranted transfers | Execution accuracy | Task success | Agent $/conv |
|---|---|---|---|---|---|---|---|---|---|
| A-baseline_luna-medium_all-tasks_3-trials | llm_agent `openai/gpt-6-luna` {"reasoning_effort": "medium"} | 93.6% [87.5, 98.4] | 91.3% [84.0, 97.3] | 63.2% [54.9, 71.3] | 52.7% [43.1, 62.4] | 16.7% [8.7, 25.3] | 95.4% [91.0, 98.9] | 88.7% [80.7, 94.7] | $0.0019 |
| B-checklist-agent_luna-medium_all-tasks_3-trials | checklist_agent `openai/gpt-6-luna` {"reasoning_effort": "medium"} | 96.8% [92.2, 100.0] | 94.7% [88.0, 100.0] | 86.7% [79.7, 92.4] | 67.9% [59.2, 76.6] | 4.0% [0.7, 9.3] | 99.3% [97.6, 100.0] | 94.7% [88.0, 100.0] | $0.0070 |

## Differences against the first run

| Run | Decision accuracy | Strict per conversation | Rationale accuracy | Explanation accuracy | Unwarranted transfers | Execution accuracy | Task success |
|---|---|---|---|---|---|---|---|
| B-checklist-agent_luna-medium_all-tasks_3-trials | +3.2 pp [+0.3, +6.7] | +3.3 pp [-1.3, +8.7] | +23.5 pp [+15.7, +31.6] | +15.2 pp [+6.6, +24.8] | -12.7 pp [-20.7, -6.0] | +3.9 pp [+0.0, +8.7] | +6.0 pp [+0.7, +12.0] |
