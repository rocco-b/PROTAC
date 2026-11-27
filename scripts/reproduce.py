#!/usr/bin/env python3
"""Recheck the evidence ledger and the descriptive BTK arithmetic.

The input workbook belongs to the cited source authors. No missing dose is
interpolated, no rate is fitted, and no raw mass spectra are reanalyzed.

With a workbook the script verifies three derived tables against the expected
files in documents/: the loss of reporter signal (Table 1 of the Viewpoint), its
dispersion across the three values per group, and the target-engagement signal
relative to vehicle at 1000 and 333 nM.

The tables are read from documents/ and the outputs are written to output/,
both next to scripts/ in the archive root.
"""

import argparse
import csv
import hashlib
import json
import math
import urllib.request
from pathlib import Path
from statistics import mean, stdev

from openpyxl import load_workbook
from openpyxl.utils import column_index_from_string, get_column_letter

ROOT = Path(__file__).resolve().parent.parent  # archive root (contains scripts/ and documents/)
DATA = ROOT / "documents"
ENGAGEMENT_TIMES = ("0min", "6min", "12min", "18min", "24min", "30min")


def require(ok, label):
    if not ok:
        raise ValueError(label)


def read(filename):
    with (DATA / filename).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write(path, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def verify_audit():
    summary = dict(eligible=0, blocked=0, unresolved=0)
    pairs = read("pair_audit.tsv")
    sources = read("source_manifest.tsv")
    srcids = {s["source_id"] for s in sources}
    require(len(sources) == len(srcids), "Duplicate source ID")
    require({p["pair_id"] for p in pairs} == {f"P{i:02}" for i in range(1, 8)}, "Pair IDs changed")
    require(len(pairs) == 7, "Duplicate pair ID")
    for row in pairs:
        gates = {row[f"g{i}"] for i in range(1, 5)}
        require(gates <= {"met", "blocked", "unresolved"}, f"Invalid gate in {row['pair_id']}")
        status = "blocked" if "blocked" in gates else "unresolved" if "unresolved" in gates else "eligible"
        require(status == row["disposition"], f"Inconsistent disposition in {row['pair_id']}")
        require(set(row["source_ids"].split(";")) <= srcids, f"Unknown source in {row['pair_id']}")
        summary[status] += 1
    require(summary == dict(eligible=0, blocked=4, unresolved=3), "Audit counts changed")
    return summary


def num(value):
    require(isinstance(value, (int, float)) and math.isfinite(value), f"Expected a number, found {value!r}")
    return value


def row_doses(sheet, first, vehicle):
    doses = [num(sheet[f"C{r}"].value) for r in range(first, vehicle)]
    require(len(doses) == 7 and len(set(doses)) == 7 and min(doses) > 0, f"Invalid active dose grid in {sheet.title}")
    require(num(sheet[f"C{vehicle}"].value) == 0, f"Vehicle row does not contain dose 0 in {sheet.title}")
    return sorted(doses)


def span(text):
    """Expand an Excel column span such as D:F into its column letters."""
    first, last = text.split(":")
    return [get_column_letter(i) for i in range(column_index_from_string(first), column_index_from_string(last) + 1)]


def engagement_rows(binding, compound, first, vehicle, columns):
    """Signal at 1000 and 333 nM relative to vehicle, for each of the six time blocks."""
    require(num(binding[f"C{first}"].value) == 1000 and num(binding[f"C{first + 1}"].value) == 333,
            f"Engagement doses changed for {compound}")
    require(num(binding[f"C{vehicle}"].value) == 0, f"Engagement vehicle row changed for {compound}")
    letters = span(columns)
    require(len(letters) == 3 * len(ENGAGEMENT_TIMES), "Unexpected engagement column span")
    out = []
    for block, label in enumerate(ENGAGEMENT_TIMES):
        cols = letters[3 * block:3 * block + 3]
        require(binding[f"{cols[0]}{first - 1}"].value == label, f"Engagement header changed for {compound}: {label}")
        control = mean(num(binding[f"{x}{vehicle}"].value) for x in cols)
        require(control > 0, f"Invalid engagement denominator for {compound}")
        for row, dose in ((first, 1000), (first + 1, 333)):
            signal = mean(num(binding[f"{x}{row}"].value) for x in cols)
            out.append({"compound": compound, "dose_nm": str(dose), "time_min": label[:-3],
                        "signal_ratio": f"{signal / control:.2f}"})
    return out


def replay(workbook):
    sources = {x["source_id"]: x for x in read("source_manifest.tsv")}
    pins = {x["source_id"]: x for x in read("source_versions.tsv")}
    pin = pins["K04"]
    require(int(pin["bytes"]) == workbook.stat().st_size, "Source workbook length differs from the verified file")
    digest = hashlib.sha256(workbook.read_bytes()).hexdigest()
    require(digest == pin["sha256"], "Unverified Source Data version; inspect and update the mapping before use")
    book = load_workbook(workbook, data_only=True, read_only=True)
    ratios, spread, engagement, grids = [], [], [], []
    try:
        for m in read("btk_workbook_map.tsv"):
            compound = m["compound"]
            loss = book[m["degradation_sheet"]]
            binding = book[m["engagement_sheet"]]
            a, b = map(int, (m["deg_first_active_row"], m["deg_vehicle_row"]))
            c, d = map(int, (m["eng_first_active_row"], m["eng_vehicle_row"]))
            loss_doses = row_doses(loss, a, b)
            binding_doses = row_doses(binding, c, d)
            common = sorted(set(loss_doses) & set(binding_doses))
            require(common == [1000] and loss[f"C{a}"].value == 1000, f"Common active dose changed for {compound}")
            for assay, doses in (
                ("degradation", loss_doses), ("engagement", binding_doses), ("exact_positive_overlap", common)
            ):
                grids.append({"compound": compound, "assay": assay,
                              "dose_nm": ";".join(f"{x:g}" for x in doses)})
            for time, key in ((15, "cols_15_min"), (30, "cols_30_min"), (60, "cols_60_min")):
                # Column spans in this workbook are three adjacent single-letter columns
                # (D:F, G:I, J:L); the check below rejects anything else.
                cols = m[key].split(":")
                require(len(cols) == 2 and all(len(c) == 1 for c in cols)
                        and ord(cols[1]) - ord(cols[0]) == 2, "Expected three adjacent single-letter columns")
                cols = [chr(i) for i in range(ord(cols[0]), ord(cols[1]) + 1)]
                treated_values = [num(loss[f"{x}{a}"].value) for x in cols]
                vehicle = mean(num(loss[f"{x}{b}"].value) for x in cols)
                require(vehicle > 0, f"Invalid denominator for {compound} at {time} min")
                treated = mean(treated_values)
                ratios.append({"compound": compound, "dose_nm": "1000", "time_min": str(time),
                               "depletion_pct": f"{100 * (1 - treated / vehicle):.1f}"})
                # Each treated value is expressed relative to the mean vehicle value; the sample
                # standard deviation of the three results describes the scatter within the group.
                per_value = [100 * (1 - x / vehicle) for x in treated_values]
                spread.append({"compound": compound, "dose_nm": "1000", "time_min": str(time),
                               "depletion_pct": f"{100 * (1 - treated / vehicle):.1f}",
                               "sd_pct": f"{stdev(per_value):.1f}", "n": str(len(per_value))})
            engagement.extend(engagement_rows(binding, compound, c, d, m["eng_cols_0_to_30_min"]))
    finally:
        book.close()
    require(sources["K04"]["locator"].startswith("Figure 5B"), "Workbook source locator changed")
    require(ratios == read("btk_depletion_expected.tsv"), "Depletion values differ")
    require(spread == read("btk_depletion_dispersion_expected.tsv"), "Depletion dispersion differs")
    require(engagement == read("btk_engagement_expected.tsv"), "Engagement ratios differ")
    return digest, ratios, spread, engagement, grids


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    path_group = cli.add_mutually_exclusive_group(required=True)
    path_group.add_argument("--workbook", type=Path, help="Publisher's Source Data workbook")
    path_group.add_argument("--fetch", action="store_true", help="Retrieve the public workbook from the publisher")
    path_group.add_argument("--ledger-only", action="store_true", help="Verify audit records without the external workbook")
    cli.add_argument("--out", type=Path, default=ROOT/"output", help="Directory for derived outputs")
    args = cli.parse_args()
    summary = verify_audit()
    args.out.mkdir(parents=True, exist_ok=True)
    report = {"pair_dispositions": summary, "btk": "not_run"}
    if not args.ledger_only:
        workbook = args.workbook
        if args.fetch:
            workbook = args.out / "cheng_source_data.xlsx"
            sources = {x["source_id"]: x for x in read("source_manifest.tsv")}
            pin = {x["source_id"]: x for x in read("source_versions.tsv")}["K04"]
            expected_bytes = int(pin["bytes"])
            req = urllib.request.Request(sources["K04"]["url"], headers={"User-Agent": "PROTAC-evidence-reuse/1.0"})
            with urllib.request.urlopen(req, timeout=30) as response:
                payload = response.read(expected_bytes + 1)
            require(len(payload) == expected_bytes and hashlib.sha256(payload).hexdigest() == pin["sha256"],
                    "Downloaded workbook did not match the verified version")
            workbook.write_bytes(payload)
        digest, ratios, spread, engagement, grids = replay(workbook)
        write(args.out/"depletion.tsv", ratios)
        write(args.out/"depletion_dispersion.tsv", spread)
        write(args.out/"engagement.tsv", engagement)
        write(args.out/"btk_dose_grids.tsv", grids)
        report.update(btk="Depletion, dispersion and engagement verified", workbook_sha256=digest)
    (args.out/"verification.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
