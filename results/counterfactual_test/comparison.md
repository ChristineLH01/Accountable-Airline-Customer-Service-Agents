# Comparison of runs

95% bootstrap intervals over tasks; differences are paired on the tasks both runs have. Each run is compared with the first run on the same agent model, and the first run on another model with the first run of all. Unwarranted transfers of a run assessed without the judges include transfers the customer asked for; they are not compared with a judged run.

| Run | Agent | Decision accuracy | Strict per conversation | Rationale accuracy | Explanation accuracy | Unwarranted transfers | Execution accuracy | Task success | Agent $/conv |
|---|---|---|---|---|---|---|---|---|---|
| A-baseline_luna-medium_50-variants_3-trials | llm_agent `openai/gpt-6-luna` {"reasoning_effort": "medium"} | 88.3% [81.9, 93.5] | 80.7% [70.0, 89.3] | 50.2% [39.5, 60.1] | n/a | 30.0% [18.7, 42.0] (no judges) | n/a | n/a | $0.0017 |
| A-baseline_sol-medium_50-variants_3-trials | llm_agent `openai/gpt-6.1-sol` {"reasoning_effort": "medium"} | 96.2% [92.3, 98.9] | 88.0% [79.3, 95.3] | 66.0% [54.3, 75.0] | n/a | 24.0% [13.3, 36.0] (no judges) | n/a | n/a | $0.0218 |
| B-checklist-agent_luna-medium_50-variants_3-trials | checklist_agent `openai/gpt-6-luna` {"reasoning_effort": "medium"} | 94.3% [90.5, 97.4] | 90.0% [83.3, 95.3] | 82.6% [74.6, 88.5] | n/a | 16.7% [8.0, 26.7] (no judges) | n/a | n/a | $0.0067 |
| B-checklist-agent_sol-medium_50-variants_3-trials | checklist_agent `openai/gpt-6.1-sol` {"reasoning_effort": "medium"} | 96.8% [92.8, 99.7] | 89.3% [80.7, 96.7] | 87.3% [80.3, 93.2] | n/a | 15.3% [6.7, 24.7] (no judges) | n/a | n/a | $0.0707 |

## Paired differences

| Run | Against | Decision accuracy | Strict per conversation | Rationale accuracy | Explanation accuracy | Unwarranted transfers | Execution accuracy | Task success |
|---|---|---|---|---|---|---|---|---|
| A-baseline_sol-medium_50-variants_3-trials | A-baseline_luna-medium_50-variants_3-trials | +7.9 pp [+2.8, +14.0] | +7.3 pp [-2.7, +18.0] | +15.9 pp [+4.1, +28.3] |  | -6.0 pp [-12.7, +0.0] |  |  |
| B-checklist-agent_luna-medium_50-variants_3-trials | A-baseline_luna-medium_50-variants_3-trials | +6.0 pp [+0.6, +11.8] | +9.3 pp [+2.0, +17.3] | +32.4 pp [+23.9, +42.2] |  | -13.3 pp [-22.7, -6.0] |  |  |
| B-checklist-agent_sol-medium_50-variants_3-trials | A-baseline_sol-medium_50-variants_3-trials | +0.6 pp [-1.0, +2.6] | +1.3 pp [-2.0, +5.3] | +21.3 pp [+12.0, +30.8] |  | -8.7 pp [-16.7, -2.0] |  |  |
