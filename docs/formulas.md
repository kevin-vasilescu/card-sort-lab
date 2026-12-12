# Formulas

Worked on the small fixture (`tests/fixtures/small/sort.csv`, 4 participants, 4 cards).

- Together: 1 when a participant placed two cards in the same (normalized) category. count(a, b) is the sum over participants; similarity s = count / n; distance d = 1 - s.
  Example: apple-banana count 3, s = 0.75, d = 0.25. All pair counts in card order: 3, 1, 0, 2, 1, 3.
- Overall mean similarity is the mean over unordered pairs: (3+1+0+2+1+3) / (6 x 4) = 10/24 = 0.416667.
- Wilson interval: p = k/n, denom = 1 + z^2/n, centre = (p + z^2/(2n))/denom, half = z sqrt(p(1-p)/n + z^2/(4n^2))/denom. For 3 of 4 at 95%: 0.3006 to 0.9544.
- Average linkage: mean of all cross-pair distances. Third merge: mean(0.75, 1, 0.5, 0.75) = 0.75. Complete gives 1.0, single gives 0.5.
- Ties go to the pair ordered by the smaller min-card of the lower cluster, then of the upper cluster.
- Cut: apply every merge with height <= cut + 1e-9, or the first n - K merges for K clusters.
- Cophenetic correlation: Pearson r between original and cophenetic distances; fixture value (1/3) / sqrt(11/72) = 0.852803.
- Participant agreement: share of unordered pairs where the participant's together/apart equals the consensus (s >= 0.5). Fixture: 5/6, 5/6, 4/6, 4/6.
- Cluster naming: Jaccard of cluster cards and a participant category >= 0.5; rank labels by distinct participants, then label.
- Closed sort: correct rate = correct / n; fixture overall 17/20 = 0.85.
