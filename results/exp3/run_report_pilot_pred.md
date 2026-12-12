# Exp 3 run report: pilot / pred

- calls planned 975, recorded 975, valid 975 (100.0%)
- people 15; estimated cost of this phase $4.798 (cap prices), per person $0.3199
- input tokens 3,791,889, of which reported cached 0 (0.0%); output tokens 11,700; mean input tokens per call 3889
- models returned: {'gpt-6.1-terra': 975}
- estimated spend across all exp3 stages $6.580 (cap $180.00)

| side | condition | k | valid calls | A | B | C | D |
|---|---|---|---|---|---|---|---|
| both | G | 0 | 75 | 0.373 | 0.040 | 0.147 | 0.440 |
| real | Own | 5 | 75 | 0.453 | 0.053 | 0.080 | 0.413 |
| real | Own | 10 | 75 | 0.480 | 0.040 | 0.120 | 0.360 |
| real | Own | 20 | 75 | 0.493 | 0.053 | 0.093 | 0.360 |
| real | Swap | 5 | 75 | 0.427 | 0.067 | 0.120 | 0.387 |
| real | Swap | 10 | 75 | 0.453 | 0.013 | 0.133 | 0.400 |
| real | Swap | 20 | 75 | 0.427 | 0.013 | 0.147 | 0.413 |
| virtual | Own | 5 | 75 | 0.507 | 0.080 | 0.133 | 0.280 |
| virtual | Own | 10 | 75 | 0.520 | 0.040 | 0.107 | 0.333 |
| virtual | Own | 20 | 75 | 0.613 | 0.040 | 0.107 | 0.240 |
| virtual | Swap | 5 | 75 | 0.560 | 0.080 | 0.080 | 0.280 |
| virtual | Swap | 10 | 75 | 0.533 | 0.080 | 0.093 | 0.293 |
| virtual | Swap | 20 | 75 | 0.613 | 0.067 | 0.120 | 0.200 |
