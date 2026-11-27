# Evidence Reuse Audit for Mechanistic Predictions with Public PROTAC Data

Companion evidence archive for the Viewpoint "When Are Published PROTAC Data Fit for Mechanistic Modeling?"

## What this archive documents

Two questions about reusing public PROTAC data to test a mechanistic prediction: (1) whether published evidence supports a paired test of acceptor-lysine preference during the first ubiquitin transfer to a wild-type target, and (2) whether a published BTK series provides comparable target-engagement and early-loss measurements for a kinetic comparison.

## Main recorded results

- Seven degrader pairs were audited against four pre-specified evidence conditions (G1, site-resolved initial transfer in a wild-type target; G2, comparable assay conditions; G3, experimental ternary structures of the exact compounds mapped to the assays; G4, accounting for ternary assembly). The audit was completed on 24 November 2026.
- The seven pairs are a purposive sample, not a systematic review. The statuses describe the evidence that was inspected; they are not activity labels.
- In the BTK series (Cheng et al., Nat. Commun. 2026), the engagement and degradation assays share only one exact active dose, 1000 nM. Nine reporter-loss values, their dispersion across three values per group, and tracer-signal ratios are recalculated from the publisher's Source Data and checked by the code.

## Structure

```
README.md  CITATION.cff  LICENSES.md  SHA256SUMS.txt
documents/   evidence ledger, expected values, protocol, data dictionary, figures
scripts/     verification and figure code, with pinned dependencies
```

Start with [claim_evidence.tsv](documents/claim_evidence.tsv), then follow its row identifiers to the audit or digital source. The four gate definitions, sample limits and calculation are in [audit_protocol.md](documents/audit_protocol.md). The [data dictionary](documents/data_dictionary.md) defines the files and status values. Files are cited by name in the tables and documents: the code is in `scripts/` and everything else is in `documents/` or in the repository root. Keep the two folders side by side: the scripts read the tables from `documents/` and write their outputs to `output/` in the repository root.

## Files

| Folder | File | Content |
|---|---|---|
| root | `README.md` | This guide |
| root | `CITATION.cff`, `LICENSES.md`, `SHA256SUMS.txt` | Citation metadata, rights by file, and checksums of every other file (with paths) |
| `documents/` | `claim_evidence.tsv` | One row per claim of the Viewpoint, with the files and sources that support it |
| `documents/` | `pair_audit.tsv` | Evidence status of the seven degrader pairs against gates G1 to G4 |
| `documents/` | `source_manifest.tsv`, `source_versions.tsv` | Sources inspected (DOI, accession, locator) and the frozen external numerical input |
| `documents/` | `metadata_issues.tsv` | Unresolved sample-to-file mappings |
| `documents/` | `kinetics_screen.tsv` | Engagement and early-loss series screened for the kinetic comparison |
| `documents/` | `btk_workbook_map.tsv` | Sheet names, rows and columns of the publisher workbook |
| `documents/` | `btk_depletion_expected.tsv`, `btk_depletion_dispersion_expected.tsv`, `btk_engagement_expected.tsv` | Expected values checked by the script (Table 1 of the Viewpoint, its dispersion, and the tracer-signal ratios) |
| `documents/` | `audit_protocol.md`, `data_dictionary.md` | Decision rules, scope, and definitions of every file and status value |
| `documents/` | `figure1_evidence_status.jpeg`, `toc_graphic.jpeg` | Figure 1 and the table-of-contents graphic, drawn from `pair_audit.tsv` |
| `scripts/` | `reproduce.py`, `make_figures.py` | Verification code and figure code |
| `scripts/` | `requirements.txt`, `requirements-figures.txt` | Pinned dependencies of the two scripts |

## Verify the audit and the BTK values (Table 1)

1. Clone the repository (https://github.com/rocco-b/PROTAC) or download it as a zip file and unzip it, keeping its folders. Use Python 3.10 or later and run the following from the repository root:

   ```sh
   python -m venv .venv
   # bash/zsh: source .venv/bin/activate
   # Windows PowerShell: .venv\Scripts\Activate.ps1
   python -m pip install -r scripts/requirements.txt
   python scripts/reproduce.py --ledger-only
   ```

   `--ledger-only` needs no external file and verifies the audit record on its own.

2. The BTK values need the publisher's Source Data workbook. `scripts/reproduce.py --fetch` retrieves it directly, but publishers commonly block programmatic requests and many institutional proxies refuse them, so expect this route to fail and treat the manual route below as the normal one. Follow source **K04** in [source_manifest.tsv](documents/source_manifest.tsv), save the publisher's Source Data file locally, and run:

   ```sh
   python scripts/reproduce.py --workbook /path/to/41467_2026_78239_MOESM4_ESM.xlsx
   ```

3. An exact replay verifies 0 eligible, 4 blocked and 3 unresolved pairs; 1000 nM is the only exactly shared active dose for each BTK analogue. The script compares the loss of reporter signal (nine rows, Table 1 of the Viewpoint), its dispersion across the three values per group, and the tracer-signal ratios against [btk_depletion_expected.tsv](documents/btk_depletion_expected.tsv), [btk_depletion_dispersion_expected.tsv](documents/btk_depletion_dispersion_expected.tsv) and [btk_engagement_expected.tsv](documents/btk_engagement_expected.tsv), and stops with an error if any value differs. Dose grids and verification status are written separately to the `output` directory (`--out` changes it). The script verifies the workbook by byte count and SHA-256 (16,222,021 bytes; SHA-256 `004b6bb4ebf472639db2df1f95fe0e12dd80b59139edc6f6fcf83e3304e1288f`). If the source changes, preserve the old checksum, inspect the new sheets, document any changes in the release notes and recalculate before issuing a new release.

The script reproduces the summary of recorded decisions, not the human review of the papers; re-evaluate the decisions using the linked evidence. It computes normalized fixed-time luminescence ratios, their scatter across the three values per group, and tracer-signal ratios from the published workbook. It does not fit rates, pool assays, estimate occupancy, or reanalyze mass spectra.

## Check the files

From the repository root, `sha256sum -c SHA256SUMS.txt` (Linux, macOS) or `shasum -a 256 -c SHA256SUMS.txt` checks the integrity of every file; the paths in the checksum file include the two folders.

## Redraw the figures

`scripts/make_figures.py` redraws Figure 1 and the table-of-contents graphic from `documents/pair_audit.tsv`, so they follow the ledger. Install `scripts/requirements-figures.txt`, then run `python scripts/make_figures.py --out figures_new` from the repository root. The script writes PNG files; the repository provides the same two figures as JPEG.

## What is not included

No publisher workbook, structural coordinate archive or raw mass spectrum is redistributed. Every source is identified in [source_manifest.tsv](documents/source_manifest.tsv) with its DOI or accession and the exact locator inspected. The code reproduces the summary of recorded decisions, not the human review of the papers; it does not fit rates, pool assays, estimate occupancy or reanalyze spectra.

## Rights and citation

Curation, tables, documentation and figures: CC BY 4.0. Code (`scripts/reproduce.py`, `scripts/make_figures.py`): MIT License. Original studies and datasets remain under their own terms. Please cite this repository (https://github.com/rocco-b/PROTAC; see [CITATION.cff](CITATION.cff)) and cite the original sources for scientific credit. See [LICENSES.md](LICENSES.md) for the rights by file.
