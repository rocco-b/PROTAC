# Scope and decision rules

## 1. First-transfer question

The seven pairs were nominated for a feasibility audit completed 24 November 2026.

| Gate | Mark `met` when | Insufficient on its own |
|---|---|---|
| G1 · Initial sites in WT | Both exact degraders have quantitative, site-resolved measurements on wild-type target under an isolated first transfer or a validated early low-conversion mono-Ub regime, with replicate and coverage information. | Late diGly enrichment, an endpoint abundance ratio, a lysine mutant, a chain on a protein, or an unresolved bulk transfer curve. |
| G2 · Assay correspondence | The biochemical context or cell line and construct are comparable for both compounds; relevant enzyme, dosing, controls, and time conditions are matched or explicitly justified. This gate describes assay comparability; G1 determines whether that matched endpoint is the one sought. | Similar target name, a dose overlap across distinct endpoints, or two measurements in different cell systems without a bridging comparison. |
| G3 · Experimental coordinates | Both exact, stereochemically assigned degrader ternaries are experimentally determined and their relevant chains, constructs and residue numbers can be mapped onto the assays. | A structure for an analogue or paralog, or an exact ligand with an unmapped or different target construct. |
| G4 · Assembly accounting | Absolute rates are accompanied by a compatible, calibrated estimate of assembled ternary or a justified model; a quantitative relative site contrast can qualify if it cancels a demonstrably shared factor in the measured regime. | A proximity signal measured in a different assay context, or equating signal height with a number of productive ternaries. |

A gate is `blocked` when inspected evidence cannot serve the defined purpose, and `unresolved` when evidence or inspection is insufficient to settle it. A pair is `blocked` if any gate is blocked, `unresolved` if none is blocked and at least one remains unresolved, and `eligible` only if all four are met. These statuses concern evidence. They are not biological activity or inactivity labels. No new experiments or raw-spectrum processing were performed for this review package.

## 2. Engagement and early loss

Trace candidates in `kinetics_screen.tsv`. The HDAC6 paper is the within-study reference (Hanl Tables 2–3). An external mechanistic comparison would require the same type of target engagement, an aligned or validated assay system, sufficient exact dose and timing matches, a noncompressed signal, and a common definition of the kinetic endpoint. The focused search did not verify such a second series. No model was fitted. BTK is an independent source, not a quantitative validation series.

For the BTK check, read the positive nominal doses in column C of each compound block in publisher Source Data sheets `Figure 5B` and `Figure 5C`. The last row of each block designated in the cell map is vehicle (0 nM) and is excluded from the active-dose intersection. No nearby doses are rounded, merged, or interpolated. The engagement signal is expressed relative to the vehicle block of the same compound and time, at 1000 and 333 nM, for the six time blocks from 0 to 30 min in `Figure 5C`; the 60 min block holds starred entries and is not used. These ratios are descriptive; they are not a calibration of occupancy or a fitted signal floor.

For each analogue and each of 15, 30 and 60 min at 1000 nM, use `100 × (1 − mean treated RLU / mean vehicle RLU)` within the same sheet, compound block and time, on three values per group. Exact rows and columns are in `btk_workbook_map.tsv`. Report one decimal. Report the sample standard deviation (n − 1) of the three treated values, each expressed relative to the mean vehicle value. Do not treat the three readouts as time replicates. These ratios are descriptive, depend on the reporter response and do not establish equal occupancy, equivalent degradation or a rate.
