# Closed card sort report

Input: `recipes.sort.csv`. Participants: 20.

## Overall

Correct rate 0.87 (225/260), 0.95 Wilson interval 0.82 to 0.90.

## Cards

| Card | Expected | Modal | Modal share | Correct | Rate | Interval | Flagged |
|---|---|---|---|---|---|---|---|
| Apple pie | dessert | dessert | 0.90 | 18/20 | 0.90 | 0.70 to 0.97 | no |
| Baked salmon | main | main | 0.95 | 19/20 | 0.95 | 0.76 to 0.99 | no |
| Beef chili | main | main | 0.90 | 18/20 | 0.90 | 0.70 to 0.97 | no |
| Brownies | dessert | dessert | 0.95 | 19/20 | 0.95 | 0.76 to 0.99 | no |
| Coleslaw | salad | salad | 0.75 | 15/20 | 0.75 | 0.53 to 0.89 | no |
| Greek salad | salad | salad | 0.80 | 16/20 | 0.80 | 0.58 to 0.92 | no |
| Lentil stew | soup | soup | 0.90 | 18/20 | 0.90 | 0.70 to 0.97 | no |
| Omelette | breakfast | breakfast | 0.90 | 18/20 | 0.90 | 0.70 to 0.97 | no |
| Pancakes | breakfast | breakfast | 0.85 | 17/20 | 0.85 | 0.64 to 0.95 | no |
| Porridge | breakfast | breakfast | 0.90 | 18/20 | 0.90 | 0.70 to 0.97 | no |
| Rice pudding | dessert | dessert | 0.85 | 17/20 | 0.85 | 0.64 to 0.95 | no |
| Roast chicken | main | main | 0.95 | 19/20 | 0.95 | 0.76 to 0.99 | no |
| Tomato soup | soup | soup | 0.65 | 13/20 | 0.65 | 0.43 to 0.82 | yes |

## Categories

| Category | Correct | Rate | Interval |
|---|---|---|---|
| breakfast | 53/60 | 0.88 | 0.78 to 0.94 |
| dessert | 54/60 | 0.90 | 0.80 to 0.95 |
| main | 56/60 | 0.93 | 0.84 to 0.97 |
| salad | 31/40 | 0.78 | 0.62 to 0.88 |
| soup | 31/40 | 0.78 | 0.62 to 0.88 |

## Confusion matrix (rows expected, columns placed)

|  | breakfast | dessert | main | salad | soup |
|---|---|---|---|---|---|
| breakfast | 53 | 3 | 1 | 3 | 0 |
| dessert | 0 | 54 | 2 | 2 | 2 |
| main | 1 | 1 | 56 | 0 | 2 |
| salad | 2 | 2 | 3 | 31 | 2 |
| soup | 2 | 7 | 0 | 0 | 31 |

## Limitations

Clusters describe this sample's grouping behavior and are inputs to design judgment, not the truth about how users think. Small samples give unstable structure. Hierarchical clustering always produces a tree, even for random data.

