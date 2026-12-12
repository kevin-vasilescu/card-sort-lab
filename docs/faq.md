# FAQ

**Which linkage should I use?** Average linkage is the default and a reasonable general choice. Complete linkage gives tight, compact groups; single linkage can chain unrelated cards together. Compare all three with `--linkage` before trusting a grouping.

**How do I choose the cut?** The cut is a judgment. Start at 0.5, look at the merge heights in the report, and try `--clusters K` if you already know how many groups you need.

**Why does the tool warn about participants?** Fewer than 15 participants (configurable with `--min-participants`) gives unstable structure.

**Can I use participant names?** No. Use codes such as P01.

**Does it need the network?** No. It uses only the Python standard library.
