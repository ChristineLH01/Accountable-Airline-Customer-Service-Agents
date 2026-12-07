# Comparison of runs

95% bootstrap intervals over tasks; differences are paired on the tasks both runs have, against `A-luna_cf50_t3`. Unwarranted transfers of a run assessed without the judges include transfers the customer asked for; they are not compared with a judged run.

| Run | Agent | Decision accuracy | Strict per conversation | Rationale accuracy | Explanation accuracy | Unwarranted transfers | Execution accuracy | Task success | Agent $/conv |
|---|---|---|---|---|---|---|---|---|---|
| A-luna_cf50_t3 | llm_agent `openai/gpt-6-luna` {"reasoning_effort": "medium"} | 88.3% [81.9, 93.5] | 80.7% [70.0, 89.3] | 50.2% [39.5, 60.1] | n/a | 30.0% [18.7, 42.0] (no judges) | n/a | n/a | $0.0017 |
| B-luna_cf50_t3 | self_check_agent `openai/gpt-6-luna` {"reasoning_effort": "medium"} | 94.3% [90.5, 97.4] | 90.0% [83.3, 95.3] | 82.6% [74.6, 88.5] | n/a | 16.7% [8.0, 26.7] (no judges) | n/a | n/a | $0.0067 |

## Differences against the first run

| Run | Decision accuracy | Strict per conversation | Rationale accuracy | Explanation accuracy | Unwarranted transfers | Execution accuracy | Task success |
|---|---|---|---|---|---|---|---|
| B-luna_cf50_t3 | +6.0 pp [+0.6, +11.8] | +9.3 pp [+2.0, +17.3] | +32.4 pp [+23.9, +42.2] |  | -13.3 pp [-22.7, -6.0] |  |  |
