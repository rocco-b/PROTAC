# Data dictionary

Tables are UTF-8, tab-separated, with a header row. Use a period as the decimal point. A semicolon separates multiple source IDs or dose values in a field. The frozen tables do not encode missing experimental measurements as zero.

| File | Row unit and key | Main columns |
|---|---|---|
| `pair_audit.tsv` | One compound pair (`pair_id`) | Source-local compound labels; target and E3; `g1…g4` in `met/blocked/unresolved`; pair `disposition` in `eligible/blocked/unresolved`; sources and limits. |
| `source_manifest.tsv` | One article, deposit, workbook or locator (`source_id`) | DOI or accession, description, stable URL, exact reference point within it, and scope of inspection. S-prefixed rows document first-transfer sources; K01–K11 document kinetic sources. IDs follow this package and some supplement URLs differ from the associated main DOI. |
| `source_versions.tsv` | One frozen external numerical input (`source_id`) | Retrieval date, published filename, number of bytes and lowercase SHA-256 hex. A manifest link alone does not assert a fixed file version. |
| `metadata_issues.tsv` | One unresolved mapping (`issue_id`) | Associated source IDs, locus of discrepancy, both observations, status and action needed. No assignment is silently corrected. |
| `kinetics_screen.tsv` | One study-specific series (`series_id`) | Reasons for `within_study_only`, `descriptive_only`, `not_aligned` or `not_verified`. These are dispositions for the external kinetic test, not rankings of source quality. |
| `btk_workbook_map.tsv` | One analogue in K04 (`compound`) | Sheet names, first active and vehicle row indices for both assays; inclusive Excel column spans for each time. Excel row indices are one-based. The two sheets are not row-aligned for every analogue: PSIRC6 starts at row 20 in `Figure 5B` and at row 21 in `Figure 5C`. Read each index from this table rather than assuming a common offset. `eng_cols_0_to_30_min` gives the engagement columns (D:U, six blocks of three columns for 0 to 30 min). |
| `btk_depletion_expected.tsv` | One analogue, dose and time | `dose_nm` is nominal nM, `time_min` is minutes, `depletion_pct` is percent decrease of mean luminescence versus vehicle, rounded to one decimal (Table 1 of the Viewpoint). |
| `btk_depletion_dispersion_expected.tsv` | One analogue, dose and time | As above, plus `sd_pct`, the sample standard deviation (n − 1) of the three treated values each expressed relative to the mean vehicle value, and `n`. |
| `btk_engagement_expected.tsv` | One analogue, dose and time | `signal_ratio` is mean tracer-displacement signal at the dose divided by the mean vehicle signal of the same time block, for 1000 and 333 nM and 0, 6, 12, 18, 24 and 30 min. |
| `claim_evidence.tsv` | One article claim (`claim_id`) | Evidence ledger and source IDs, and the main boundary on interpretation. |

Script outputs (untracked): `depletion.tsv`, `depletion_dispersion.tsv` and `engagement.tsv` with the same schema as the expected tables; `btk_dose_grids.tsv` with nominal nM lists by compound and assay; and `verification.json` with the counts, data version and replay outcome.
