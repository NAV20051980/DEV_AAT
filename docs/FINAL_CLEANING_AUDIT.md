# FINAL CLEANING AUDIT

**Public School Dropout and Retention Rates in India**

**Readiness verdict: CONDITIONAL PASS. Weighted cleaning quality: 87/100 (87%).**

Usable individual datasets can proceed to a separately approved integration phase with explicit scope/compatibility gates. This is not approval to integrate now, and is not a claim of nationwide Government outcome completeness.

## Inputs and independent audit scope

All three named archives were automatically located in outputs/. Metadata/scripts/evidence were extracted automatically; every cleaned CSV was streamed directly from the complete master, not inferred from the lightweight sample. The lightweight archive was reconciled against the master for complete matching files. No broad collection, imputation, integration, EDA or visualisation occurred.

The final pass independently scans all exported records for numeric/raw consistency, ranges, missing values, duplicate IDs, state/year validity, national separation, management filters and source paths in the actual V9 archive. The 10,617 recorded source-cell comparisons were reconciled with their source-cell text; they were not misrepresented as a new exhaustive PDF extraction. Previous reports remain historical evidence, not unquestioned authority.

## Record accounting

- Outputs:20 CSV datasets,18 populated; Government transition and monetary-poverty files intentionally have zero observations.
- Known original candidate cells:30,867,548. Unique base/national output observations:13,506,505.
- Previous exact duplicate cells removed:256,346; no additional removals or numerical changes in this final pass.
- Unique base missing numeric observations:1,811. Filtered Government/comparison/location views repeat base records and must not be summed.
- Quarantine register:449,391 rows, representing 17,104,697 known value cells plus unparsed source records of unknown grain. This is not that many distinct student observations.
- Unresolved conflicts:33 groups; Kerala2019–20 GovernmentSC totals220 versus213 andST579 versus583 retain both editions, without averaging/preference.
- Published transition exceptions:96 source-confirmed values above100 retained and flagged, never clamped.

## Verified final corrections

- Fresh source verification:105cells re-extracted from7original UDISE PDFs, all passed. Post-correction metadata were reread across16,009,563rows, all passed; see the two dedicated evidence CSVs.
- Corrected institutional methodology tags in 61,776 physical CSV rows, including repeated filtered views. A school/facility/teacher profile is not a student-level measurement simply because the report is in the student-register era. These are metadata changes only.
- Added explicit NFHS-4/NFHS-5 survey_round to poverty observations (including national poverty rows); academic_year remains blank.
- Earlier supported corrections remain:317 corrected grids selected,109 combined-UT reverse-order source labels recovered with1,135 unique additional observations, and216 continued-table check locations fixed. The latter changed verification pointers, not data values.
- No source numbers changed; no missing cells filled. Existing observation IDs are stable lineage IDs, not promises that mutable metadata hashes are recomputed.

## Dataset-wise coverage and rerun QA

|Dataset|Rows in/out|Missing|States/UT labels|Academic years|Final QA|
|---|---:|---:|---:|---|---|
|dropout_clean.csv|5,007/5,007|9|38|2018-19;2019-20;2020-21;2021-22;2022-23;2023-24;2024-25;2025-26|PASS|
|retention_clean.csv|2,722/2,722|27|38|2016-17;2017-18;2018-19;2019-20;2020-21;2021-22;2022-23;2023-24;2024-25;2025-26|PASS|
|transition_clean.csv|2,277/2,277|9|38|2019-20;2020-21;2021-22;2022-23;2023-24;2024-25;2025-26|PASS|
|ptr_clean.csv|16,342/16,342|0|38|2019-20;2020-21;2021-22;2022-23;2023-24;2024-25;2025-26|PASS|
|infrastructure_clean.csv|1,794,223/1,794,223|9|38|2019-20;2020-21;2021-22;2022-23;2023-24;2024-25;2025-26|PASS|
|enrolment_clean.csv|11,664,427/11,664,427|1,746|38|2019-20;2020-21;2021-22;2022-23;2023-24;2024-25;2025-26|PASS|
|management_clean.csv|15,967/15,967|11|38|2019-20;2020-21;2021-22;2022-23;2023-24;2024-25;2025-26|PASS|
|rural_urban_clean.csv|13,334,814/13,334,814|1,290|38|2019-20;2020-21;2021-22;2022-23;2023-24;2024-25;2025-26|PASS|
|mpi_state_clean.csv|864/864|0|36|Survey period / unavailable|PASS|
|monetary_poverty_clean.csv|0/0|0|0|Survey period / unavailable|PASS|
|india_rows.csv|4,316/4,316|0|0|2019-20;2020-21;2021-22;2022-23;2023-24;2024-25;2025-26|PASS|
|government_dropout_clean.csv|539/539|5|37|2018-19;2019-20;2020-21;2021-22;2022-23;2023-24;2024-25|PASS|
|government_retention_clean.csv|5/5|0|1|2016-17;2017-18;2018-19;2019-20;2020-21|PASS|
|government_transition_clean.csv|0/0|0|0|Survey period / unavailable|PASS|
|government_infrastructure_clean.csv|859,379/859,379|0|38|2019-20;2020-21;2021-22;2022-23;2023-24;2024-25;2025-26|PASS|
|government_ptr_clean.csv|9,534/9,534|0|38|2019-20;2020-21;2021-22;2022-23;2023-24;2024-25;2025-26|PASS|
|government_enrolment_clean.csv|8,782,362/8,782,362|0|38|2019-20;2020-21;2021-22;2022-23;2023-24;2024-25;2025-26|PASS|
|all_school_dropout_clean.csv|3,832/3,832|4|38|2019-20;2020-21;2021-22;2022-23;2023-24;2024-25;2025-26|PASS|
|all_school_retention_clean.csv|2,717/2,717|27|38|2016-17;2017-18;2018-19;2019-20;2020-21;2021-22;2022-23;2023-24;2024-25;2025-26|PASS|
|all_school_transition_clean.csv|2,277/2,277|9|38|2019-20;2020-21;2021-22;2022-23;2023-24;2024-25;2025-26|PASS|

States include historical and current units, not38 simultaneously current states. Blank standardised stages with native source labels are deliberately uncrosswalked, not silently Primary. See FINAL_DATASET_QA.csv for units, management, year/state lists and corrected-row counts.

## Government-school coverage — separate from quality

- Dropout:539 exported rows including counts, rates and source-missing cells;375 nonmissing rate rows and159 nonmissing count rows. Conservative current-jurisdiction target-year presence:74/252 (36×7). This means any published category/stage presence, not complete gender/social/stage coverage.
- Retention:5 TamilNadu source-defined grade9-to10 observations, only2 within2019–20..2025–26. They are not UDISE cumulative retention. Nationwide Government retention panel unavailable.
- Transition:0 verified Government observations; all-school transition is not relabelled Government.
- Government supporting-data source presence remains1,249/1,260 in the frozen collection; this is not complete indicator/submanagement coverage.
- Missing Government outcomes, unavailable monetary-poverty sources and unavailable original annexures are coverage limitations. They do not mechanically reduce the cleaning-quality score.

## Complete weighted scorecard

|Requirement|Weight|Points|Evidence and limitation|
|---|---:|---:|---|
|Numerical accuracy|20|18|Full exported-record raw-to-number checks pass; 10,617 retained original-source checks independently reconciled; no new exhaustive PDF re-extraction.|
|Structural and schema consistency|10|9|All20 datasets scanned; 18 populated; two supported empty schemas. Units/indicators remain distinct; native-stage definitions remain incomplete.|
|Missing-value handling|10|9|Blank/zero/raw markers checked across all exports;1,811 unique base missing observations retained. Some dash/suppression semantics remain source-unspecified.|
|Duplicate and conflict handling|10|8|All exported IDs rechecked for duplicates;256,346 prior removals retain provenance;33 conflict groups remain alternatives. Full historical duplicate-selection replay not performed.|
|State, year and category standardisation|15|13|All exported state/year values validated; historical units remain separate;109 reverse-order combined-UT rows recovered earlier. No unsafe NEP crosswalk; coded-field definitions incomplete.|
|Management scope accuracy|15|13|Every Government/comparison view scope rechecked; source registry/original paths resolved. Institutional methodology corrected; some detailed code classifications rely on documented source descriptors.|
|Source traceability|10|9|Every used source ID resolves to original/capture paths in V9 and URL; old continuation-page check errors documented. Not every PDF page/footnote independently revisited.|
|Reproducibility|10|8|Frozen inputs, scripts, correction adapter and checksums provided; full original cleaning replay deliberately avoided. Historical repair ordering/primary duplicate citations can differ.|
|TOTAL|100|87|Evidence-based audit judgement, not a fraction of source data available.|

The former56.99% was a strict fully-parsed-table proxy(363/637), not the requested quality rubric. It is retained as historical source-processing progress and is not renamed87% source completeness. Points above are conservative professional judgements supported by tests and explicit limits, not a statistical confidence interval.

## Integration gates and remaining limitations

1. Select/restrict conflicting source editions before producing one value per analytical key; retain rejected alternatives and provenance. No automatic conflict winner was introduced.
2. Retain management, original class range/stage, edition, unit, location, population code and methodology in integration keys. Government Aided remains separate. Never join only on a broad standardised level.
3. Native PTR stage codes remain uncrosswalked; ptrTotal is not replicated across levels. Source zero ratios may need interpretation; they were not changed to missing by guess.
4. Preserve the2022–23 student-indicator break. Institutional-profile tags corrected here do not prove invariant definitions over time. Separate NEP/existing classifications and the TamilNadu retention definition.
5. Keep NFHS survey periods and CMS survey quarters outside academic-year chronology. No annual poverty change or unrelated-year assignment.
6. Treat partial/unknown2025–26 coverage explicitly. Quarantined records remain excluded until source/layout/codebook issues are resolved. Historical duplicate-removal selection was inspected, not fully replayed from scratch.

## Delivery and reproducibility

phase2_final_cleaned_data.zip contains complete corrected individual CSVs, inherited scripts/evidence, final audit adapter, rerun QA, correction log and SHA-256 manifest. FINAL_CLEANING_AUDIT.md and FINAL_CLEANING_SCORECARD.csv are also saved outside the ZIP. Large datasets are compressed; read selected members/chunks rather than assuming the entire archive fits on disk.

Reproduce this final pass with the supplied final_audit script against the unchanged three input archives and the documented bundled/requirements Python dependencies. Input values are retained; the final adapter applies only the documented metadata/round corrections. No full original cleaning replay or Phase3 work was performed.
