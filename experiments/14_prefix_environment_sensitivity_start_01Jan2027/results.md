# Experiment 14 · Training-environment sensitivity of Prefix minus Eligible

**Doc link:** <https://github.com/brando90/compel/blob/main/experiments/14_prefix_environment_sensitivity_start_01Jan2027/results.md>

**As of 01-01-2027.** The retrospective analysis is complete. Prefix had higher mean loss in both same-host subsets and in every leave-one-pair-out calculation. A common favorable shift on both mismatched pairs would have to reach 0.144333 nats per token on FineWeb or 0.130478 on DCLM to erase the full-panel disadvantage. The receipts give no measured size for an environment effect.

## Scientific results

All differences below subtract Eligible loss from Prefix loss in nats per token. Positive values favor Eligible, the hash-order policy with the same 2,048-byte eligibility minimum. The loss is the equally weighted mean of nonnegative cross-entropies on the previously used, 13-gram-decontaminated held-out English Wikipedia and C4-en validation data, with 4,990,237 and 4,987,819 non-end-marker targets respectively. Six disjoint nonvalidation training partitions of FineWeb sample-10BT and six of DataComp for Language Models (DCLM) baseline-1.0 each use the partition number as the training seed. Each run trained a 51,475,968-parameter Generative Pre-trained Transformer 2 (GPT-2) decoder for 299,892,736 targets on an NVIDIA RTX A4000. Prefix used Lempel-Ziv 4 (LZ4) 4.4.5 to rank the first 2,048 bytes. [Experiment 10 primary results and configuration](../10_fixed_window_cr2048_vs_minlen_6part_start_30Dec2026/results.md)

| Corpus | Full panel, 6 pairs [published 95% interval] | Same host, 4 pairs [descriptive 95% interval] | Same-host partitions |
|---|---:|---:|---|
| FineWeb | +0.048111 [+0.037981, +0.058241] | +0.051585 [+0.037554, +0.065616] | p0, p2, p4, p5 |
| DCLM | +0.043493 [+0.036595, +0.050390] | +0.041309 [+0.029893, +0.052725] | p0, p1, p4, p5 |

Both intervals use paired Student's t over partitions and their fixed seeds, conditional on the fixed validation data. The subset intervals are nominal and descriptive, with three degrees of freedom. They apply only to the observed same-host pairs. Environment assignment was not randomized and subset results may depend on the partitions or seeds retained. The original analysis uses Holm correction for the two full-panel tests against zero. This audit adds no hypothesis tests.

### All single-pair omissions

Each row shows the published pair difference and the mean of the other five pairs. The final column subtracts the six-pair mean from the five-pair mean, so positive values mean a larger Prefix disadvantage. The estimates reuse overlapping sets of pairs and have no separate intervals. The six-pair means above remain the full-panel estimates. Both displayed host numbers refer to the corresponding mercury host.

| Corpus | Omitted partition and seed | Prefix / Eligible host | Omitted difference | Other-five mean | Other-five minus full |
|---|---|---|---:|---:|---:|
| FineWeb | p0 / 0 | 2 / 2 | +0.053552 | +0.047023 | −0.001088 |
| FineWeb | p1 / 1 | 1 / 2 | +0.047791 | +0.048175 | +0.000064 |
| FineWeb | p2 / 2 | 2 / 2 | +0.039743 | +0.049785 | +0.001674 |
| FineWeb | p3 / 3 | 1 / 2 | +0.034536 | +0.050826 | +0.002715 |
| FineWeb | p4 / 4 | 2 / 2 | +0.052028 | +0.047328 | −0.000783 |
| FineWeb | p5 / 5 | 2 / 2 | +0.061016 | +0.045530 | −0.002581 |
| DCLM | p0 / 0 | 2 / 2 | +0.050393 | +0.042112 | −0.001380 |
| DCLM | p1 / 1 | 2 / 2 | +0.033045 | +0.045582 | +0.002090 |
| DCLM | p2 / 2 | 2 / 1 | +0.046382 | +0.042915 | −0.000578 |
| DCLM | p3 / 3 | 1 / 2 | +0.049337 | +0.042324 | −0.001169 |
| DCLM | p4 / 4 | 2 / 2 | +0.039622 | +0.044267 | +0.000774 |
| DCLM | p5 / 5 | 2 / 2 | +0.042176 | +0.043756 | +0.000263 |

### Hypothetical offsets on the mismatched pairs

Hold the four observed same-host differences fixed in each corpus. If each of the two cross-host differences may move by up to an absolute amount `B`, the six-pair mean may move by up to `B/3` in either direction. Adding `−B` to both mismatched differences attains the lower endpoint. The required amount is also the minimum possible maximum absolute offset when the offsets can differ. With unequal offsets their average signed shift must be at least as favorable as shown below. These are point-mean sensitivity thresholds. The −0.01 target comes from the [original Experiment 10 registration](../10_fixed_window_cr2048_vs_minlen_6part_start_30Dec2026/PREREG.md).

| Corpus | Minimum offset cap to reach 0 | Minimum offset cap to reach −0.01 | Signed shift added to each mismatched pair at the bound |
|---|---:|---:|---:|
| FineWeb | 0.144333 | 0.174333 | −0.144333 or −0.174333 |
| DCLM | 0.130478 | 0.160478 | −0.130478 or −0.160478 |

Under the narrower assumption of one additive, policy-invariant host effect per corpus, subtract the mercury1-minus-mercury2 effect when Prefix ran on mercury1 and add it in the reverse case. On FineWeb both mismatches have Prefix on mercury1, so the assumed effect would need to be +0.144333 or +0.174333 to reach the respective targets. On DCLM one mismatch goes each way. Their adjustments cancel exactly for any common effect, leaving the six-pair mean at +0.043493 under that assumption. The general DCLM thresholds therefore require effects beyond that common additive model.

The training-start logs supply the host assignment. The observed versions come from the recovery inventory at 08:01:36 UTC on 12-31-2026. “Same host” here means the same logged host and recovery software record. The receipts lack verified package versions at each original start, counterfactual runs of either arm on the other host, and evidence that hardware or software effects are additive across policies and partitions. Pair-specific offsets, a causal host effect, and a causal software effect are unidentified. The bounds quantify what shifts would suffice under stated assumptions. They supply no empirical upper limit or estimated correction.

| Recorded host | Python | PyTorch | Transformers | NumPy | lm-eval |
|---|---|---|---|---|---|
| mercury1 | 3.11.13 | 2.5.1+cu124 | 4.44.2 | 1.26.4 | 0.4.5 |
| mercury2 | 3.11.11 | 2.5.1 | 4.48.2 | 1.26.4 | 0.4.7 |

## Offline implementation verification

The calculation checked the three Git blob identities at the pinned commit. The analyzer defines ascending partition order, checks the seed against the partition, and subtracts Eligible from Prefix. The calculation verifies all 24 keyed seeds, both start rosters, the one-start records, and the four known cross-host assignments before computing either corpus summary. The joined aggregates reproduce the published full-panel means. All 24 published primary runs and 24 unaudited exploratory completion markers remain in the evidence accounting. The markers supplied no scores.

The local calculation used Python 3.11.6 on an Apple M1 Max. Sixteen deterministic tests passed, including tests for the keyed join, all omissions, both offset thresholds, host-direction cancellation, malformed or incomplete inputs, and repeated byte-for-byte reproduction of the [machine-readable report](summary.json). The executable and test commands are in the [README](README.md#reproduce-offline).

## Separate matched-length comparison

Experiment 10 compared two selection policies whose scheduled source-length distributions differed. The matched-length inputs passed their length-balance check in all 12 pairs and remain untrained. Experiment 13 still requires all 12 pairs to pass the existing read-only preflight with authorized input bytes, authoritative original Prefix start-time records, planned runtime probes and independent budget authorization. The dated recovery inventory cannot establish the original start-time environments. [Experiment 13 results](../13_prefix_vs_matched_length_start_31Dec2026/results.md) · [Existing preflight command](../13_prefix_vs_matched_length_start_31Dec2026/README.md#run-the-input-and-evidence-preflight)
