"""Render quantitative exhibits from published analyses. No fitting or tests."""

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPS = HERE.parents[1] / "experiments"
OUTPUT = HERE / "evidence.tex"
CORPORA = ("fineweb", "dclm")


def read(n, relpath):
    (path,) = (
        path
        for root in [EXPS, EXPS / "archive"]
        for path in root.glob(f"{n:02d}_*/outputs/{relpath}")
    )
    return json.loads(path.read_text())


def interval(row):
    assert row["n"] in (3, 6)
    assert row["lo"] <= row["mean"] <= row["hi"]
    return f"{row['mean']:+.4f}\\;[{row['lo']:+.4f},{row['hi']:+.4f}]"


def verify_hosts():
    """Check the software caveat in Section 5.2 without opening any model score."""
    snapshot = read(10, "harvest10.json")
    cells = snapshot["cells"]
    assert len(cells) == 24
    split = {}
    for corpus in CORPORA:
        for i in range(6):
            key = f"{corpus}_p{i}"
            hosts = []
            for arm in ("cr2048_low", "minlen2048"):
                (run,) = cells[f"{key}_{arm}"]["training_starts"]
                hosts.append(run["host"])
                env = run["environment"]
                assert (env["transformers"], env["torch"]) == {
                    "mercury1": ("4.44.2", "2.5.1+cu124"),
                    "mercury2": ("4.48.2", "2.5.1"),
                }[run["host"]]
            if hosts[0] != hosts[1]:
                split[key] = hosts[0]
    assert split == {
        "fineweb_p1": "mercury1", "fineweb_p3": "mercury1",
        "dclm_p2": "mercury2", "dclm_p3": "mercury1",
    }
    print(snapshot["as_of_utc"], snapshot["totals"])
    print(f"{len(split)}/12 pairs span hosts. Prefix ran on", split)


def exhibits():
    diagnostics = read(4, "falsification_results.json")
    throughput = read(5, "exp05_diagnostics.json")
    base, extension, relaxation = (
        read(n, f"analysis/analysis{n:02d}.json") for n in (7, 8, 9)
    )
    out = ["% Generated from frozen experiment JSON by verify_numbers.py --write."]

    def define(name, value):
        out.append("\\newcommand{\\" + name + "}{" + value + "}")

    def rows(name, lines):
        define(name, "%\n" + "\n".join(line + r"\\" for line in lines) + "\n")

    prefix = diagnostics["F3_size_artifact"]
    points = prefix["c4_en_prefix_curve_n500"]
    assert len(points) == 9 and prefix["n_long_fw5k"] == 2180
    define(
        "prefixcurve", " ".join(f"({r['bytes']},{r['median_cr']:.7f})" for r in points)
    )
    assert f"{prefix['auroc_ge2048']['neg_cr_2048']:.3f}" == "0.644"
    assert f"{prefix['auroc_ge2048']['log_bytes']:.3f}" == "0.551"
    bench = throughput["benchmark"]
    assert f"{bench['lz4_speedup_vs_fasttext_median']:.1f}" == "23.7"
    retentions = []
    for key, label in (
        ("fineweb", "FineWeb"),
        ("fineweb_edu", "FineWeb-Edu"),
        ("dclm", "DCLM"),
    ):
        corpus = throughput["corpora"][key]
        band = corpus["bands"]["0.65-0.80"]
        r = band["doc_retention"]
        rho = corpus["length_confound"]["log_bytes_vs_cr"]["spearman_rho"]
        assert corpus["n_docs"] == 100000 and r["n_boot"] == 2000
        retentions.append(
            f"{label} & {100 * r['point']:.1f} [{100 * r['ci95_low']:.1f}, {100 * r['ci95_high']:.1f}]"
            f" & {100 * band['byte_retention']['point']:.1f} & ${rho:.3f}$"
        )
    rows("retentionrows", retentions)
    for corpus in CORPORA:
        for n, source, key, name in (
            (7, "data_stats", "compel", "band"),
            (7, "data_stats", "lenmatch", "match"),
            (8, "data_stats08", "unfiltered", "all"),
            (9, "data_stats09", "band_055_080", "wide"),
        ):
            arm = read(n, f"data/{corpus}/{source}.json")["sets"]["p0"]["arms"][key]
            counts = arm["tok_hist_100bins"]
            assert len(counts) == 100 and sum(counts) == arm["tokens"]
            define(
                name + corpus + "counts",
                " ".join(
                    f"({i},{value / 1000000:.6f})" for i, value in enumerate(counts, 1)
                ),
            )
    chart = []
    for i, (source, key, label) in enumerate(
        (
            (base, "compel-lenmatch", "Band $-$ Match"),
            (extension, "lenmatch-unfiltered", "Match $-$ All"),
            (extension, "compel-unfiltered", "Band $-$ All"),
            (relaxation, "band_055_080-minlen", "Wide $-$ Minimum"),
        )
    ):
        for j, corpus in enumerate(CORPORA):
            row = source["small"][corpus][key]["primary"]
            assert row["n"] == 6
            chart.append(
                f"\\forestrow{{{i * 2 + j}}}{{{label if j == 0 else ''}}}"
                f"{{{'FW' if j == 0 else 'DC'}}}{{{'ocean' if j == 0 else 'clay'}}}"
                f"{{{row['mean']:.8f}}}{{{row['lo']:.8f}}}{{{row['hi']:.8f}}}"
                f"{{{interval(row)}}}{{{row['sign_neg']}}}"
            )
    define("forestrows", "%\n" + "%\n".join(chart) + "%\n")
    define("scaleresult", interval(base["scale"]["fineweb"]["primary"]))
    for corpus in CORPORA:
        assert base["small"][corpus]["compel-lenmatch"]["primary"]["n"] == 6
        for name, key in (
            ("Band", "compel-lenmatch"),
            ("Low", "lowcr-lenmatch"),
            ("High", "highcr-lenmatch"),
            ("Total", "compel-unfiltered"),
            ("Match", "lenmatch-unfiltered"),
        ):
            r = extension["small"][corpus][key]["primary"]
            define(name + corpus, interval(r))
    threshold = []
    for key, suffix, label in (
        ("band_055_080-minlen", "A_band055-minlen", "Wide $-$ Minimum"),
        ("compel-minlen", "B_compel-minlen", "Band $-$ Minimum"),
        ("band_055_080-compel", "C_band055-compel", "Wide $-$ Band"),
    ):
        for c in CORPORA:
            d = relaxation["small"][c][key]
            p = relaxation["holm_6tests"][c + ":H09_" + suffix]["p_holm"]
            threshold.append(
                f"{'FineWeb' if c == 'fineweb' else 'DCLM'} & {label} & ${interval(d['primary'])}$"
                f" & ${d['wiki']['mean']:+.4f}$ & ${d['c4']['mean']:+.4f}$ & ${p:.4f}$"
            )
    rows("thresholdrows", threshold)
    absolute = []
    for key, label in (
        ("unfiltered", "All"),
        ("lenmatch", "Match"),
        ("compel", "Band"),
        ("lowcr", "Low"),
        ("highcr", "High"),
        ("band_055_080", "Wide"),
        ("minlen", "Minimum"),
    ):
        pair = [relaxation["small"][c]["abs_means"][key] for c in CORPORA]
        assert all(x["n"] == 6 for x in pair)
        absolute.append(label + " & " + " & ".join(f"{x['primary']:.4f}" for x in pair))
    rows("absoluterows", absolute)
    positive = read(12, "band.json")
    distances = [x for group in positive["groups"].values() for x in group["pairs"]]
    assert positive["H12"] and len(distances) == 15 and max(distances) < 0.02
    define("maxbanddistance", f"{max(distances):.5f}")
    replay = read(11, "exposure.json")
    assert (
        replay["H11-A"] and replay["H11-B"] and replay["targets_per_arm"] == 299892736
    )
    exposure = []
    for c in CORPORA:
        for arm, label in (("minlen2048", "Eligible"), ("matched", "Prefix Match")):
            a = replay["means"][c][arm]
            assert len(a["pairs"]) == 6
            assert sum(d < 0.02 for d in a["pairs"]) == a["pass_count"]
            exposure.append(
                f"{'FineWeb' if c == 'fineweb' else 'DCLM'} & {label} & {a['built_l1']:.5f}"
                f" & {a['mean']:.5f} [{a['ci'][0]:.5f}, {a['ci'][1]:.5f}]"
                f" & {a['range'][0]:.5f}--{a['range'][1]:.5f} & {a['pass_count']}/6"
            )
        define(
            "prefixgap" + c, f"{replay['means'][c]['matched']['prefix_cr_diff']:+.5f}"
        )
    rows("exposurerows", exposure)
    languages = []
    for key, label in (
        ("en", "English"),
        ("es", "Spanish"),
        ("de", "German"),
        ("zh", "Chinese"),
        ("ar", "Arabic"),
    ):
        lang = diagnostics["F6_multilingual_shift"]["languages"][key]
        assert lang["n_full"] == 5000
        languages.append(
            f"{label} & {lang['n_ge2048']:,} & {100 * lang['retention_2048']:.1f}"
            f" & {lang['mean_utf8_bytes_per_char']:.2f}"
        )
    rows("languagerows", languages)
    return "\n".join(out) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate evidence.tex")
    args = parser.parse_args()
    verify_hosts()
    content = exhibits()
    if args.write:
        OUTPUT.write_text(content)
    if content != OUTPUT.read_text():
        raise SystemExit(
            "Evidence differs from the frozen results. Check sources before rebuilding."
        )
    print("PASS. Exhibits exactly match the archived analyses.")


if __name__ == "__main__":
    main()
