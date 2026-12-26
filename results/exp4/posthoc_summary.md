# Experiment 4: exploratory analyses after the results were known

Not part of exp4_plan.md. Statistics as in the plan (bootstrap over people, sign-flip test).

## Q1. How much of the gain comes from predicting the default reply?

Test items with a pre-generated opening message (1106). Rows 2 and 3 add up to row 1.

| Part of accuracy | Own - Swap | Own - G |
|---|---|---|
| All replies (accuracy) | +0.061 [+0.031, +0.091], p = 0.0005 (1106 items / 305 people) | +0.061 [+0.035, +0.088], p = 0.0001 (1106 items / 305 people) |
| Correct because the default reply was predicted | +0.053 [+0.029, +0.077], p = 0.0001 (1106 items / 305 people) | -0.004 [-0.022, +0.016], p = 0.7758 (1106 items / 305 people) |
| Correct because another reply was predicted | +0.007 [-0.015, +0.030], p = 0.5970 (1106 items / 305 people) | +0.064 [+0.042, +0.087], p = 0.0001 (1106 items / 305 people) |
| Right about default or not (any other reply counts) | +0.070 [+0.035, +0.106], p = 0.0002 (1106 items / 305 people) | +0.113 [+0.082, +0.144], p = 0.0001 (1106 items / 305 people) |

Share of these items on which the default reply was chosen by the person: 0.398; predicted by the model: G 0.635, Own 0.514, Swap 0.477, Typical 0.554.

Right about default or not, Swap - G: +0.043 [+0.012, +0.076], p = 0.0072 (1106 items / 305 people)

## Q2. Histories that are not the person's own, compared with no information (all test items)

- Swap - G: -0.001 [-0.021, +0.020], p = 1.0000 (1540 items / 308 people)
- Typical - G: -0.034 [-0.056, -0.011], p = 0.0038 (1540 items / 308 people)

## Q3. The personal gain (Own - Swap) by kind of item

- Pre-generated minus written by the person: +0.040 [-0.007, +0.085]
- Without test items that are also in the donor's history: +0.046 [+0.022, +0.070], p = 0.0001 (1511 items / 308 people)
