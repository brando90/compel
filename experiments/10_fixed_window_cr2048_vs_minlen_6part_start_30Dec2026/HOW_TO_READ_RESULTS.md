# Reading Experiment 10 after all 24 runs finished

**Doc link:** [Training ledger](results.md)

**As of 12-31-2026.** The denominator is always 24, with one run per corpus, partition and policy. The [receipt](outputs/harvest10_final.json) counts files. The private snapshot holds the data. The analyzer verifies all files before comparing losses. The training logs are never a substitute for the held-out tests.

The primary comparison pairs prefix ranking with random hash order above the same 2,048-byte floor. Both train on whole documents. The floor does not imply equal length distributions. Interpret the observed loss increase as a change of selection policy. The 12 length-matched inputs in Experiment 11 have no model results. The 108 earlier runs remain a separate completed series.
