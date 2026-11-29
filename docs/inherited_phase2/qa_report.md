# Phase2 QA report

Pandas checks cover numeric conversion, non-negative counts, percentage bounds, academic-year format, state mapping, source scope, unique observation IDs, missing values and separation of national rows. Results are in dataset_qa_checks.csv. Exported-record hard failures: 0.

Source spot checks: {'PASS': 10617}. At least15 exported/source values were checked per selected source table where15were available, otherwise all available exported values. Checks use exact independent original PDF cells or native government HTML/JSON cells; special rotated NITI tables use original page orientation and printed column order. Any row-membership-only check is explicitly labelled and is not a claim of full new column verification. Native API full response equality is separately documented. Unresolved spot checks must be reviewed; they are not hidden by archive validation.

Percentage exceptions: 96 published transition rates exceed100 and were independently confirmed against the exact original PDF cells. They remain unchanged, flagged in value_status and source_confirmed_range_exceptions.csv. These are not silently treated as ordinary bounded probabilities. No other invalid values are clamped or replaced.

Missing values: 1,811 exported blank numeric observations, with original marker and reason retained. Genuine zero stays numeric0. Source dash meanings remain conservative unless a published definition exists; CMS survey dash indicates no sample observation. No imputation.

Conflicts: 33 unresolved full-dimension conflict groups; all alternatives retain source IDs/editions. Kerala2019-20 Government SC dropout totals220(Review2020) versus213(Review2021), andST579versus583, remain separate. Different survey definitions, management populations, native stage codes and methodology periods are not collapsed merely because their values match.

Quarantine: 449,391 register rows covering 17,104,697 known candidate cells plus source rows/lines whose observation grain cannot be established. See the summary by reason and full source-row JSON. Religious population codes are not guessed as caste groups; unknown Trans fields are not guessed as transfers or genders. Source capture versions replaced by supported alternatives are logged, not deleted from V9.

No nationwide Government outcome completeness or unconditional integration readiness is claimed. Partial/unknown2025-26coverage, source-defined retention, NEP/existing distinctions and the2022-23methodology break remain explicit.

Continued-table check references:216initial verification lookups used a repeated grid row number on the wrong PDF page. The per-record page was then used and all216passed. No numeric dataset values changed. See source_check_page_reference_corrections.csv. Final source checks:{'PASS': 10617}.
