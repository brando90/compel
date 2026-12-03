## Per-arm results (mean ± sd over seeds; n = seeds)

| Arm | n | FineWeb val loss (no EOS) | FineWeb-EDU val loss (no EOS) | FineWeb val loss (all) | FineWeb-EDU val loss (all) |
|---|---|---|---|---|---|
| unfiltered | 4 | 4.1867 ± 0.0041 | 4.1561 ± 0.0044 | 4.1853 ± 0.0041 | 4.1554 ± 0.0044 |
| compel | 4 | 4.1945 ± 0.0028 | 4.1774 ± 0.0026 | 4.1939 ± 0.0027 | 4.1768 ± 0.0026 |
| minlen | 4 | 4.1993 ± 0.0056 | 4.1505 ± 0.0056 | 4.1993 ± 0.0055 | 4.1505 ± 0.0055 |
| lenmatch | 4 | 4.1920 ± 0.0039 | 4.1659 ± 0.0040 | 4.1913 ± 0.0038 | 4.1655 ± 0.0040 |
| random | 2 | 4.1896 ± 0.0015 | 4.1604 ± 0.0021 | 4.1883 ± 0.0014 | 4.1598 ± 0.0020 |

## Zero-shot (exploratory; mean ± sd)

| Arm | hellaswag:acc_norm | piqa:acc_norm | arc_easy:acc_norm | copa:acc | lambada_openai:acc | lambada_openai:perplexity |
|---|---|---|---|---|---|---|
| unfiltered | 0.2659 ± 0.0026 | 0.5699 ± 0.0038 | 0.3098 ± 0.0055 | 0.5500 ± 0.0258 | 0.1204 ± 0.0072 | 1167.7256 ± 136.7111 |
| compel | 0.2652 ± 0.0021 | 0.5755 ± 0.0056 | 0.3163 ± 0.0058 | 0.5650 ± 0.0311 | 0.1179 ± 0.0105 | 1316.8964 ± 160.4129 |
| minlen | 0.2660 ± 0.0012 | 0.5696 ± 0.0063 | 0.3170 ± 0.0049 | 0.5600 ± 0.0216 | 0.1119 ± 0.0033 | 1232.0731 ± 90.0341 |
| lenmatch | 0.2641 ± 0.0013 | 0.5703 ± 0.0040 | 0.3145 ± 0.0040 | 0.5625 ± 0.0395 | 0.1153 ± 0.0028 | 1473.1410 ± 102.5196 |
| random | 0.2636 ± 0.0003 | 0.5718 ± 0.0092 | 0.3220 ± 0.0024 | 0.5550 ± 0.0071 | 0.1149 ± 0.0027 | 1316.9585 ± 67.7771 |

## Paired contrasts Compel − X (per-seed diffs; paired t 95% CI, df=n−1; Welch 95% CI)

| Contrast | Metric | per-seed diffs | mean | paired 95% CI | Welch 95% CI | verdict |
|---|---|---|---|---|---|---|
| compel-lenmatch | fineweb_noeos | +0.0005, +0.0012, +0.0029, +0.0055 | +0.0025 | [-0.0010, +0.0061] | [-0.0034, +0.0085] | no difference beyond seed noise |
| compel-lenmatch | fineweb_edu_noeos | +0.0091, +0.0100, +0.0130, +0.0138 | +0.0115 | [+0.0079, +0.0151] | [+0.0054, +0.0175] | COMPEL WORSE |
| compel-lenmatch | fineweb | +0.0009, +0.0011, +0.0029, +0.0054 | +0.0025 | [-0.0008, +0.0059] | [-0.0033, +0.0084] | no difference beyond seed noise |
| compel-lenmatch | fineweb_edu | +0.0091, +0.0098, +0.0128, +0.0135 | +0.0113 | [+0.0079, +0.0148] | [+0.0053, +0.0173] | COMPEL WORSE |
| compel-lenmatch | hellaswag:acc_norm | +0.0030, -0.0034, +0.0021, +0.0029 | +0.0011 | [-0.0037, +0.0060] | [-0.0021, +0.0044] | no difference beyond seed noise |
| compel-lenmatch | piqa:acc_norm | +0.0027, +0.0120, +0.0033, +0.0027 | +0.0052 | [-0.0021, +0.0124] | [-0.0035, +0.0138] | no difference beyond seed noise |
| compel-lenmatch | arc_easy:acc_norm | +0.0059, -0.0067, +0.0025, +0.0055 | +0.0018 | [-0.0076, +0.0111] | [-0.0071, +0.0107] | no difference beyond seed noise |
| compel-lenmatch | copa:acc | +0.0200, -0.0100, +0.0600, -0.0600 | +0.0025 | [-0.0780, +0.0830] | [-0.0598, +0.0648] | no difference beyond seed noise |
| compel-lenmatch | lambada_openai:acc | -0.0109, +0.0035, +0.0161, +0.0016 | +0.0026 | [-0.0150, +0.0201] | [-0.0135, +0.0187] | no difference beyond seed noise |
| compel-lenmatch | lambada_openai:perplexity | -70.5293, -154.7874, -243.3045, -156.3574 | -156.2446 | [-268.4933, -43.9960] | [-399.4915, +87.0023] | COMPEL BETTER |
| compel-minlen | fineweb_noeos | -0.0042, -0.0092, -0.0027, -0.0029 | -0.0047 | [-0.0096, +0.0001] | [-0.0131, +0.0036] | no difference beyond seed noise |
| compel-minlen | fineweb_edu_noeos | +0.0275, +0.0223, +0.0290, +0.0288 | +0.0269 | [+0.0220, +0.0318] | [+0.0186, +0.0352] | COMPEL WORSE |
| compel-minlen | fineweb | -0.0047, -0.0100, -0.0035, -0.0038 | -0.0055 | [-0.0103, -0.0007] | [-0.0138, +0.0028] | COMPEL BETTER (negligible <0.01) |
| compel-minlen | fineweb_edu | +0.0270, +0.0218, +0.0283, +0.0280 | +0.0263 | [+0.0214, +0.0311] | [+0.0181, +0.0345] | COMPEL WORSE |
| compel-minlen | hellaswag:acc_norm | +0.0028, -0.0035, -0.0011, -0.0013 | -0.0008 | [-0.0049, +0.0034] | [-0.0040, +0.0024] | no difference beyond seed noise |
| compel-minlen | piqa:acc_norm | -0.0038, +0.0087, +0.0060, +0.0125 | +0.0058 | [-0.0052, +0.0169] | [-0.0044, +0.0161] | no difference beyond seed noise |
| compel-minlen | arc_easy:acc_norm | +0.0008, -0.0008, -0.0038, +0.0008 | -0.0007 | [-0.0042, +0.0027] | [-0.0101, +0.0086] | no difference beyond seed noise |
| compel-minlen | copa:acc | +0.0100, -0.0500, +0.0600, +0.0000 | +0.0050 | [-0.0668, +0.0768] | [-0.0427, +0.0527] | no difference beyond seed noise |
| compel-minlen | lambada_openai:acc | -0.0023, +0.0000, +0.0229, +0.0035 | +0.0060 | [-0.0123, +0.0243] | [-0.0099, +0.0220] | no difference beyond seed noise |
| compel-minlen | lambada_openai:perplexity | +324.0404, +54.7697, -189.1098, +149.5928 | +84.8233 | [-255.6669, +425.3134] | [-155.8991, +325.5456] | no difference beyond seed noise |
| compel-unfiltered | fineweb_noeos | +0.0032, +0.0084, +0.0073, +0.0124 | +0.0078 | [+0.0018, +0.0139] | [+0.0016, +0.0140] | COMPEL WORSE (negligible <0.01) |
| compel-unfiltered | fineweb_edu_noeos | +0.0153, +0.0226, +0.0208, +0.0267 | +0.0213 | [+0.0138, +0.0289] | [+0.0147, +0.0280] | COMPEL WORSE |
| compel-unfiltered | fineweb | +0.0041, +0.0089, +0.0082, +0.0128 | +0.0085 | [+0.0028, +0.0142] | [+0.0023, +0.0147] | COMPEL WORSE (negligible <0.01) |
| compel-unfiltered | fineweb_edu | +0.0154, +0.0226, +0.0209, +0.0265 | +0.0214 | [+0.0140, +0.0287] | [+0.0147, +0.0280] | COMPEL WORSE |
| compel-unfiltered | hellaswag:acc_norm | -0.0019, -0.0049, +0.0017, +0.0022 | -0.0007 | [-0.0060, +0.0046] | [-0.0049, +0.0035] | no difference beyond seed noise |
| compel-unfiltered | piqa:acc_norm | +0.0065, +0.0076, -0.0033, +0.0114 | +0.0056 | [-0.0044, +0.0155] | [-0.0030, +0.0141] | no difference beyond seed noise |
| compel-unfiltered | arc_easy:acc_norm | +0.0004, +0.0076, +0.0038, +0.0143 | +0.0065 | [-0.0030, +0.0160] | [-0.0033, +0.0163] | no difference beyond seed noise |
| compel-unfiltered | copa:acc | +0.0300, -0.0200, +0.0300, +0.0200 | +0.0150 | [-0.0229, +0.0529] | [-0.0349, +0.0649] | no difference beyond seed noise |
| compel-unfiltered | lambada_openai:acc | -0.0021, -0.0041, +0.0074, -0.0113 | -0.0025 | [-0.0147, +0.0097] | [-0.0186, +0.0135] | no difference beyond seed noise |
| compel-unfiltered | lambada_openai:perplexity | +63.2088, +283.6038, -74.9318, +324.8024 | +149.1708 | [-150.6810, +449.0226] | [-110.2710, +408.6126] | no difference beyond seed noise |
| compel-random | fineweb_noeos | +0.0031, +0.0096 | +0.0064 | [-0.0346, +0.0473] | [-0.0001, +0.0100] | no difference beyond seed noise |
| compel-random | fineweb_edu_noeos | +0.0144, +0.0220 | +0.0182 | [-0.0298, +0.0661] | [+0.0102, +0.0239] | no difference beyond seed noise |
| compel-random | fineweb | +0.0041, +0.0100 | +0.0070 | [-0.0305, +0.0446] | [+0.0009, +0.0103] | no difference beyond seed noise |
| compel-random | fineweb_edu | +0.0146, +0.0218 | +0.0182 | [-0.0278, +0.0642] | [+0.0106, +0.0235] | no difference beyond seed noise |
| compel-random | hellaswag:acc_norm | +0.0038, -0.0016 | +0.0011 | [-0.0331, +0.0353] | [-0.0017, +0.0050] | no difference beyond seed noise |
| compel-random | piqa:acc_norm | -0.0054, +0.0163 | +0.0054 | [-0.1328, +0.1437] | [-0.0445, +0.0519] | no difference beyond seed noise |
| compel-random | arc_easy:acc_norm | -0.0067, -0.0097 | -0.0082 | [-0.0269, +0.0105] | [-0.0150, +0.0036] | no difference beyond seed noise |
| compel-random | copa:acc | +0.0000, -0.0200 | -0.0100 | [-0.1371, +0.1171] | [-0.0378, +0.0578] | no difference beyond seed noise |
| compel-random | lambada_openai:acc | -0.0089, +0.0039 | -0.0025 | [-0.0839, +0.0788] | [-0.0130, +0.0191] | no difference beyond seed noise |
| compel-random | lambada_openai:perplexity | +159.1277, +2.6604 | +80.8940 | [-913.1587, +1074.9468] | [-259.5706, +259.4465] | no difference beyond seed noise |
