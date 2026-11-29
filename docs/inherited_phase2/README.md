# Public School Dropout and Retention Rates in India

## Phase2: cleaning and standardisation only

Install Python3.11+ and requirements.txt. Place the frozen original complete_data_collection_v9.zip next to the extracted Phase2 folder, or pass its path:

    python -m pip install -r requirements.txt
    python run_cleaning.py --input /path/to/complete_data_collection_v9.zip
    python scripts/package_outputs.py

The configured SHA-256 pins the exact input. The first run reads/checks every master member. --skip-archive-validation is only for a rerun with the same verified archive hash; it never disables the input SHA check. All operations are offline. No original source is modified. Source PDFs are cached only for local verification and are not duplicated in the deliverables.

Ordinary CSVs are supplied inside the ZIP. During a rerun, large exports use CSV.gz streaming intermediates to reduce disk usage; package_outputs.py writes ordinary CSV members into the final ZIP. Report/table parsing uses Python; pandas checks final datasets. Modules:normalise.py(categories, years, numbers, missing markers); pipeline.py(capture selection, parsing, duplicates/conflicts and exports); quality.py(QA/source checks); evidence_notes.py(original definition evidence); reports.py(documentation); check_policy.py(critical policy checks).

## Reading the files

The ten base indicator families are separate. Government and all-school CSVs are filtered views, not additional independent observations. rural_urban_clean also provides a location view of relevant supporting records. Never sum file row counts to get unique observation totals. india_rows.csv holds national observations separately, identified by indicator_family.

Each row has a source_id, source row/column and page references. source_registry.csv provides the exact original URL, filename, table and original archive path. Source URLs are not redundantly repeated millions of times. raw_value preserves the captured literal. Empty value means a documented source missing marker; zero remains zero. Percentages stay0–100source scale, except source-confirmed published transition rates above100which are retained with flags. PTR is a ratio, never a percentage. Books/classroom counts and per-school ratios remain distinct units.

State aliases are standardised; historic Dadra/NagarHaveli,Daman/Diu andJammu/Kashmir/Ladakh records are not aggregated. NEP and existing labels remain separate. Native API stage codes may have blank standardised education_level because no safe crosswalk exists; original_education_level preserves the code. This is not evidence they are Primary. Student population codes0aggregate,1General,2SC,3ST,4OBCare supported by the original frontend codebook. Religious/unknown populations remain outside the caste comparison files. UnknownTransfields are quarantined rather than guessed.

Government is separate from GovernmentAided. GroupAis direct Govt outcomes;Bis Govt supporting data;Cis comparison/context including household surveys andpoverty;Dcontains quarantined records. CMS enrolment shares are survey percentages, not annual administrative counts. Survey periods are not academic years. Methodology changes from2022-23remain explicit; source-specific Kerala andTamilNadu definitions are not homogenised.

Conflicting alternatives remain in cleaned files and source_conflict_register.csv; do not select an arbitrary edition or average them. Exact duplicate-source provenance is in duplicate_records_log.csv. Header-only government_transition_clean.csv andmonetary_poverty_clean.csv indicate no supported observations, not zero outcomes. Full quarantine logs use source-row groups where observation grain is ambiguous; affected_value_cells supplies known expansion counts.

Start review with phase2_completion_report.md, input_validation_report.md andqa_report.md. Every exception/failure remains visible. No Phase3integration or statistical analysis was performed.

Large supporting CSVs contain millions of source value cells. Check the uncompressed byte sizes in file_manifest.csv before extracting the entire master; use selected files or pandas CSV chunks directly from ZIP members when disk space is limited. enrolment_clean.csv distinguishes enrolment_count, repeater_count and survey_enrolment_distribution using indicator, unit and methodology; they are never one combined measurement.

Packaging can use the input hash recorded by input validation when the original archive was supplied with --input at another location. Historical correction logs document this first execution; a fresh run uses the corrected aliases directly. CSV row order and equivalent duplicate-primary citations are not analytical dimensions.

Methodology tags on annual UDISE records describe the report collection regime. Institutional facilities/school/teacher observations remain institutional profiles; a student-wise-era tag is not a claim that a facility was measured per student. Use indicator, unit, source definition and comparability notes together.
