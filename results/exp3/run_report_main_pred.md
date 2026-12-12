# Exp 3 run report: main / pred

- calls planned 20020, recorded 20020, valid 20020 (100.0%)
- people 308; estimated cost of this phase $97.721 (cap prices), per person $0.3173
- input tokens 77,215,508, of which reported cached 234,751 (0.3%); output tokens 240,240; mean input tokens per call 3857
- models returned: {'gpt-6.1-terra': 20020}
- estimated spend across all exp3 stages $140.860 (cap $180.00)

| side | condition | k | valid calls | A | B | C | D |
|---|---|---|---|---|---|---|---|
| both | G | 0 | 1540 | 0.332 | 0.070 | 0.057 | 0.540 |
| real | Own | 5 | 1540 | 0.438 | 0.083 | 0.079 | 0.400 |
| real | Own | 10 | 1540 | 0.469 | 0.069 | 0.075 | 0.386 |
| real | Own | 20 | 1540 | 0.477 | 0.067 | 0.075 | 0.381 |
| real | Swap | 5 | 1540 | 0.466 | 0.083 | 0.076 | 0.375 |
| real | Swap | 10 | 1540 | 0.478 | 0.085 | 0.062 | 0.375 |
| real | Swap | 20 | 1540 | 0.475 | 0.088 | 0.072 | 0.366 |
| virtual | Own | 5 | 1540 | 0.490 | 0.092 | 0.064 | 0.355 |
| virtual | Own | 10 | 1540 | 0.520 | 0.094 | 0.046 | 0.340 |
| virtual | Own | 20 | 1540 | 0.552 | 0.087 | 0.044 | 0.317 |
| virtual | Swap | 5 | 1540 | 0.506 | 0.076 | 0.064 | 0.354 |
| virtual | Swap | 10 | 1540 | 0.533 | 0.070 | 0.045 | 0.351 |
| virtual | Swap | 20 | 1540 | 0.558 | 0.069 | 0.040 | 0.333 |
