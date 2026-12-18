# E7 post-hoc diagnostics

Not pre-registered. These numbers explain the registered results; they do not replace them.

## Where the C2 error comes from (mask 0, tau 0.2, items the prompt supports)

| Model | Items | Error | Abstained | Error among answered | Answered errors on rule exceptions | Answered errors on non-exceptions |
| --- | --- | --- | --- | --- | --- | --- |
| qwen2.5:7b | 240 | 0.592 | 0.533 | 0.125 | 9 | 5 |
| llama3.1:8b | 240 | 0.300 | 0.213 | 0.111 | 13 | 8 |
| gemma2:9b | 240 | 0.529 | 0.492 | 0.074 | 8 | 1 |

## Abstention by item kind (all masks and temperatures)

| Model | lookup | inference | unsupported |
| --- | --- | --- | --- |
| qwen2.5:7b | 0.013 | 0.744 | 0.998 |
| llama3.1:8b | 0.000 | 0.256 | 0.857 |
| gemma2:9b | 0.000 | 0.633 | 0.994 |

## Agreement confidence at tau 0.2 and 1.2 (mean over items)

| Model | tau 0.2 | tau 1.2 |
| --- | --- | --- |
| qwen2.5:7b | 0.992 | 0.959 |
| llama3.1:8b | 0.937 | 0.708 |
| gemma2:9b | 0.991 | 0.958 |
