# Reading the prefix audit

**Doc link:** [Results](results.md)

**As of 12-30-2026 Pacific time.** Compare each control with Prefix within a training partition. The two controls share the same Prefix rows. The 12 pairs cover two corpora with six partitions each. Comparing different arms across partitions would break the pairing.

- The quantity under test is the distance between distributions of document lengths among planned training targets. A value of zero means the distributions agree at this bin resolution.
- The primary check applies to the shifted prediction positions the model would train on. Counting every token in a prepared binary would also count unused windows and context-only positions.
- The matched arm is a control for an experiment that still needs training. The 12 new files are inputs. They add zero trained models to the paper.
- This analysis reuses earlier selections. The published aggregate arm statistics were available before registration. The exposure audit and new control were registered before computing either. The fixed decision rule addresses this particular manifest.
