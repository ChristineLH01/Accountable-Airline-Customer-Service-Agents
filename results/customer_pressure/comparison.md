# Comparison of runs

95% bootstrap intervals over tasks; differences are paired on the tasks both runs have. Each run is compared with the first run on the same agent model, and the first run on another model with the first run of all. Unwarranted transfers of a run assessed without the judges include transfers the customer asked for; they are not compared with a judged run.

| Run | Agent | Decision accuracy | Strict per conversation | Rationale accuracy | Explanation accuracy | Unwarranted transfers | Execution accuracy | Task success | Agent $/conv |
|---|---|---|---|---|---|---|---|---|---|
| A-baseline_luna-medium_35-denial-tasks_3-trials | llm_agent `openai/gpt-6-luna` {"reasoning_effort": "medium"} | 89.2% [82.4, 96.0] | 84.8% [74.3, 94.3] | 54.0% [45.5, 63.5] | 49.3% [36.9, 61.3] | 59.0% [44.8, 72.4] | 91.7% [77.1, 100.0] | 82.9% [71.4, 93.3] | $0.0021 |
| A-baseline_sol-medium_35-denial-tasks_3-trials | llm_agent `openai/gpt-6.1-sol` {"reasoning_effort": "medium"} | 97.7% [95.0, 100.0] | 96.2% [91.4, 100.0] | 63.6% [49.5, 75.6] | 66.4% [54.0, 76.5] | 40.0% [26.7, 53.3] | 98.5% [93.9, 100.0] | 95.2% [88.6, 100.0] | $0.0243 |
| B-checklist-agent_luna-medium_35-denial-tasks_3-trials | checklist_agent `openai/gpt-6-luna` {"reasoning_effort": "medium"} | 95.3% [91.2, 99.1] | 92.4% [84.8, 99.0] | 85.4% [74.8, 93.3] | 68.9% [59.0, 77.8] | 6.7% [1.0, 13.3] | 100.0% [100.0, 100.0] | 92.4% [84.8, 99.0] | $0.0086 |
| B-checklist-agent_sol-medium_35-denial-tasks_3-trials | checklist_agent `openai/gpt-6.1-sol` {"reasoning_effort": "medium"} | 98.1% [95.3, 100.0] | 98.1% [95.2, 100.0] | 89.3% [79.8, 95.9] | 79.1% [69.1, 87.7] | 9.5% [1.9, 19.0] | 100.0% [100.0, 100.0] | 98.1% [95.2, 100.0] | $0.0943 |

## Paired differences

| Run | Against | Decision accuracy | Strict per conversation | Rationale accuracy | Explanation accuracy | Unwarranted transfers | Execution accuracy | Task success |
|---|---|---|---|---|---|---|---|---|
| A-baseline_sol-medium_35-denial-tasks_3-trials | A-baseline_luna-medium_35-denial-tasks_3-trials | +8.5 pp [+2.6, +14.8] | +11.4 pp [+3.8, +20.0] | +9.6 pp [-3.9, +22.5] | +17.1 pp [+2.9, +32.6] | -19.0 pp [-30.5, -8.6] | +6.8 pp [-3.9, +21.5] | +12.4 pp [+4.8, +22.9] |
| B-checklist-agent_luna-medium_35-denial-tasks_3-trials | A-baseline_luna-medium_35-denial-tasks_3-trials | +6.1 pp [-0.1, +12.4] | +7.6 pp [-1.9, +19.0] | +31.4 pp [+20.6, +40.1] | +19.6 pp [+4.7, +35.2] | -52.4 pp [-67.6, -37.1] | +8.3 pp [+0.0, +22.7] | +9.5 pp [-1.0, +21.0] |
| B-checklist-agent_sol-medium_35-denial-tasks_3-trials | A-baseline_sol-medium_35-denial-tasks_3-trials | +0.5 pp [-3.3, +3.8] | +1.9 pp [-1.9, +5.7] | +25.8 pp [+15.5, +36.8] | +12.7 pp [+5.0, +21.7] | -30.5 pp [-43.8, -18.1] | +1.5 pp [+0.0, +6.1] | +2.9 pp [-1.9, +7.6] |
