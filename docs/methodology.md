# Methodology

Card sorting shows how a sample of participants groups items. It does not show how all users think, and it does not test whether a navigation structure works; tree testing does that.

The tool counts how often each pair of cards was placed together, converts that to a distance, and builds a tree with agglomerative clustering. Hierarchical clustering always returns a tree, even for random data, so the cophenetic correlation and the merge heights should be read before the groups are trusted.

A commonly cited convention is at least 15 participants; the tool warns below that and the number is configurable. Participants are treated as equally reliable and independent. Wilson intervals on pair counts ignore the dependence between pairs from one participant.

Suggested names are the labels participants used for categories that overlap a cluster (Jaccard at least 0.5). They reflect what participants wrote and do not model synonyms.
