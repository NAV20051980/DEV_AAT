# Cleaning log

Only frozen V9 sources were used offline. No new broad collection, joins between indicator families, EDA, modelling or visualisation.

1. Verified the master archive and independently recounted V9 metrics.
2. Registered every capture version; selected supported corrected grids and orientation corrections. Rebuilt long records rather than reusing historical raw-long errors.
3. Expanded merged headers using actual PDF cell bounds, not blind forward fill. Consulted original printed table titles for units and explicit Boys/Girls/Overall management panels. Used the documented student population codebook from the already-collected official frontend.
4. Standardised unambiguous state aliases, academic-year formats, gender/social labels and equivalent existing-structure education labels. Historical UT units remain separate. India observations are exported only to india_rows.csv.
5. Converted numeric commas, percent signs, Unicode minus, whitespace and supported footnote suffixes. raw_value and markers remain. Values stay in source units; no percent scaling, PTR-to-percent conversion or imputation.
6. Retained all 96 source-confirmed transition values above100 with explicit value_status flags and exact original-cell evidence. No clamping. Unknown numerical/layout/semantic fields are quarantined with reasons.
7. Removed only exact full-dimension duplicates and retained provenance in duplicate_records_log.csv. Preserved conflicting alternatives, including Kerala2019-20, without averaging or selecting an unsupported preferred edition.
8. Validated exported records and performed original-source spot checks; source_spot_checks.csv records every outcome and limitation. Native API source equality was independently checked across every captured field before cleaning.

Record accounting: 30,867,548 known candidate value cells = 13,506,505 unique exported base/national observations + 256,346 duplicate cells removed + 17,104,697 quarantined candidate cells. Unparsed source-line/table records with unknown measurement grain are listed separately, not invented into that denominator. Filtered Government/comparison/location views repeat base observations intentionally and must not be added to unique totals.

Source numerical values altered without support:0. Supported inherited corrections were selected; Phase2 changed structure, labels and numeric representation, not underlying measurements. No silent unusual-value deletion.

Final row-coverage check recovered109original source rows using the reverse-order name of the same combinedDadra/NagarHaveliandDaman/DiuUT. Alias standardisation added1,135unique observations; historic separate units were not aggregated. Poverty school-management fields are Unspecified/not applicable, not AllManagements. See targeted_reexport_log.csv.
