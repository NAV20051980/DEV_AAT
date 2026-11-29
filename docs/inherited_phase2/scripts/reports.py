"""Phase2 documentation and transparent cleaning-progress accounting."""
from pathlib import Path
import csv,json,collections,gzip,hashlib,re
import pandas as pd
from pipeline import write_csv,BASEFILES
from evidence_notes import collect_evidence
from check_policy import run as policy_checks

def write_reports(E,A,R):
 collect_evidence(A,R);(R/'policy_checks.json').write_text(json.dumps(policy_checks(),indent=2));M=json.loads((R/'phase2_metrics.json').read_text());summ=list(csv.DictReader((R/'cleaning_summary.csv').open()));registry={x['source_id']:x for x in csv.DictReader((R/'source_registry.csv').open())};counts={x['source_id']:x for x in csv.DictReader((R/'source_processing_counts.csv').open())};choices={x['capture_path']:x for x in E.selection};by_path={x['capture_path']:sid for sid,x in registry.items()};logical=[]
 for x in A.rows('verification_v9/logical_verification_ledger_v9.csv'):
  original=x['logical_dataset_id'];selected=original
  if original.startswith('raw_tables_csv/udise/'):selected=original.replace('raw_tables_csv/','corrected_raw_tables/')
  if original.startswith('raw_tables_v8/kerala/') and 'PDF_grid' in original:
   match=[s for s in registry.values() if s['capture_path'].startswith('corrected_raw_tables_v8/kerala/') and s['source_filename'] in original]
   # Match through exact original source page/year inventory, not a guessed indicator crosswalk.
   it=next((z for z in A.rows('kerala_table_inventory_v8.csv') if z['dataset_id']==original),None)
   if it:
    matches=[z for z in A.rows('kerala_corrected_inventory_v8.csv') if z['source_filename']==it['source_filename'] and z['pdf_page']==it['pdf_page'] and ('grid_1' in z['dataset_id']) and it['family']=='social_category_dropout']
    if matches:selected=matches[0]['dataset_id']
  sid=by_path.get(selected,'');ct=counts.get(sid,{});out=int(ct.get('output_value_cells') or 0);dups=int(ct.get('duplicates_removed') or 0);q=int(ct.get('quarantined_cells') or 0)
  status='Fully parsed and converted relevant values' if (out or dups) and q==0 else 'Partially cleaned; some fields quarantined' if out or dups else 'Quarantined/unparsed; no usable values exported'
  logical.append({'v9_logical_table':original,'selected_capture':selected,'source_id':sid,'status':status,'output_values':out,'duplicates_removed':dups,'quarantined_known_cells':q,'note':'Table-level processing progress is not source numerical-verification or public-school completeness'})
 write_csv(R/'logical_table_cleaning_status.csv',logical);full=sum(x['status'].startswith('Fully') for x in logical);partial=sum(x['status'].startswith('Partially') for x in logical);estimate=round(full/len(logical)*100,2)
 # Exact raw source codebooks and method evidence remain citations to the frozen archive.
 source_results=collections.Counter(x['result'] for x in csv.DictReader((R/'source_spot_checks.csv').open()));M['source_spot_check_results']=dict(source_results);conflicts=list(csv.DictReader((R/'source_conflict_register.csv').open()));nconf=len({x.get('conflict_key') for x in conflicts if x.get('conflict_key')});ranges=list(csv.DictReader((R/'source_confirmed_range_exceptions.csv').open()));qreasons=collections.Counter();qgrains=collections.Counter();qcells=collections.Counter();rawqrows=0
 for r in csv.DictReader((R/'quarantined_records.csv').open()):qreasons[r['reason']]+=1;qgrains[r['grain']]+=1;qcells[r['reason']]+=int(r['affected_value_cells']);rawqrows+=1
 write_csv(R/'quarantined_records_summary.csv',[{'reason':reason,'quarantine_register_rows':n,'affected_known_value_cells':qcells[reason],'note':'Source-row groups may hold multiple values; do not equate register rows with observations'} for reason,n in qreasons.items()])
 govslots=set();govrate=govcount=0
 with gzip.open(R/'government_dropout_clean.csv.gz','rt') as f:
  for r in csv.DictReader(f):
   if r['indicator']=='dropout_rate' and r['value']!='':
    govrate+=1
    if r['academic_year'] in ['2019-20','2020-21','2021-22','2022-23','2023-24','2024-25','2025-26'] and r['state_ut'] not in ['Dadra and Nagar Haveli','Daman and Diu']:govslots.add((r['state_ut'],r['academic_year']))
   elif r['indicator']=='dropout_count':govcount+=1
 known_input=M['base_output_observations']+M['duplicates_removed']+M['quarantined_candidate_cells']
 M.update(logical_tables_fully_parsed=full,logical_tables_partially_cleaned=partial,logical_tables_unparsed=len(logical)-full-partial,estimated_cleaning_completion_percent=estimate,cleaning_completion_denominator=len(logical),unresolved_conflict_groups=nconf,quarantine_register_rows=rawqrows,known_input_value_cells=known_input,source_confirmed_transition_range_exceptions=len(ranges),government_dropout_rate_rows=govrate,government_dropout_count_rows=govcount,government_dropout_current_state_year_slots=len(govslots),government_dropout_state_year_denominator=252,monetary_poverty_available=False,government_transition_available=False,phase3_started=False)
 (R/'phase2_metrics.json').write_text(json.dumps(M,indent=2))
 # Required record-count changes by dataset; views explicitly excluded from base totals.
 for r in summ:
  name=r['dataset'].removesuffix('_clean.csv');r['input_value_cells_presented_to_normalisation']=E.stats.get('input_'+name,'Not separately applicable: filtered view/national rows');r['duplicate_records_removed']=sum(int(x.get('removed_value_cells',0)) for x in E.logs['duplicate_records_log'] if x.get('family')==name);r['conversion_failures_total_pipeline']=M.get('numerical_conversion_failures',0);r['unresolved_conflicts_total_pipeline']=nconf;r['quarantined_cells_total_pipeline']=M['quarantined_candidate_cells'];r['record_count_note']='Unique base output count excludes Government/comparison/location views. Full source-level inputs, duplicates and quarantine counts in source_cleaning_summary.csv; grouped quarantines are not single observations.'
 write_csv(R/'cleaning_summary.csv',summ)
 def md(name,t):(R/name).write_text(t.strip()+'\n')
 md('input_validation_report.md',f'''# Input validation

Project: Public School Dropout and Retention Rates in India.

Frozen input: complete_data_collection_v9.zip, SHA-256 {A.path and hashlib.sha256(A.path.read_bytes()).hexdigest()}. The actual master archive was used, not its lightweight audit. Every one of its {len(A.names):,} files was read and checked against the embedded manifest; the manifest itself is the documented self-reference exception. See input_archive_validation.csv. Subsequent runs can reuse this evidence only while the archive SHA-256 remains identical.

The V9 report, source inventory, missing-data register, raw/corrected captures, historical raw-long README and parse checks, numerical ledgers, structural mismatch resolutions, management audit, coverage and readiness documents were inspected. Historical raw-long files demonstrably predate later source corrections and were excluded. source_capture_selection.csv records every physical capture's disposition, including superseded/duplicate versions.

Independent baseline reproduction: 589/637 logical tables =92.46% full numerical verification; 48 partial. The weighted general rubric sums to93/100 and is not a measured completeness fraction. Government supporting presence was independently recomputed from original source records: {M.get('independently_recomputed_v9_government_support_presence')}/1,260, against V9's1,249/1,260. New direct Government source-year presence was reproduced from the cleaned rate records conservatively, excluding historical Dadra/Daman units: {len(govslots)}/252. Neither supporting presence nor source-year presence establishes stage/gender/social completeness. Nationwide Government retention and transition panels remain absent.

The 317 later ruled-grid UDISE captures replace outdated positional versions. Printed merged header bounds, source table titles, management population and original class spans govern interpretation. Blanks in Higher Secondary gender headers are genuine on inspected source pages, so no positional Boys/Girls/Total assignment was invented. Current API frontend labels Preparatory differ from historical Primary terminology; native codes retain no unsupported crosswalk.

V9 originals are unchanged and are not duplicated in the Phase2 archive. Each cleaned row resolves through source_registry.csv, capture path, source row/column, source page and original archive hash. Input validation confirms archive fidelity, not perfection of the government's underlying data.
''')
 md('cleaning_log.md',f'''# Cleaning log

Only frozen V9 sources were used offline. No new broad collection, joins between indicator families, EDA, modelling or visualisation.

1. Verified the master archive and independently recounted V9 metrics.
2. Registered every capture version; selected supported corrected grids and orientation corrections. Rebuilt long records rather than reusing historical raw-long errors.
3. Expanded merged headers using actual PDF cell bounds, not blind forward fill. Consulted original printed table titles for units and explicit Boys/Girls/Overall management panels. Used the documented student population codebook from the already-collected official frontend.
4. Standardised unambiguous state aliases, academic-year formats, gender/social labels and equivalent existing-structure education labels. Historical UT units remain separate. India observations are exported only to india_rows.csv.
5. Converted numeric commas, percent signs, Unicode minus, whitespace and supported footnote suffixes. raw_value and markers remain. Values stay in source units; no percent scaling, PTR-to-percent conversion or imputation.
6. Retained all {len(ranges)} source-confirmed transition values above100 with explicit value_status flags and exact original-cell evidence. No clamping. Unknown numerical/layout/semantic fields are quarantined with reasons.
7. Removed only exact full-dimension duplicates and retained provenance in duplicate_records_log.csv. Preserved conflicting alternatives, including Kerala2019-20, without averaging or selecting an unsupported preferred edition.
8. Validated exported records and performed original-source spot checks; source_spot_checks.csv records every outcome and limitation. Native API source equality was independently checked across every captured field before cleaning.

Record accounting: {known_input:,} known candidate value cells = {M['base_output_observations']:,} unique exported base/national observations + {M['duplicates_removed']:,} duplicate cells removed + {M['quarantined_candidate_cells']:,} quarantined candidate cells. Unparsed source-line/table records with unknown measurement grain are listed separately, not invented into that denominator. Filtered Government/comparison/location views repeat base observations intentionally and must not be added to unique totals.

Source numerical values altered without support:0. Supported inherited corrections were selected; Phase2 changed structure, labels and numeric representation, not underlying measurements. No silent unusual-value deletion.
''')
 md('qa_report.md',f'''# Phase2 QA report

Pandas checks cover numeric conversion, non-negative counts, percentage bounds, academic-year format, state mapping, source scope, unique observation IDs, missing values and separation of national rows. Results are in dataset_qa_checks.csv. Exported-record hard failures: {M.get('dataset_qa_failures')}.

Source spot checks: {dict(source_results)}. At least15 exported/source values were checked per selected source table where15were available, otherwise all available exported values. Checks use exact independent original PDF cells or native government HTML/JSON cells; special rotated NITI tables use original page orientation and printed column order. Any row-membership-only check is explicitly labelled and is not a claim of full new column verification. Native API full response equality is separately documented. Unresolved spot checks must be reviewed; they are not hidden by archive validation.

Percentage exceptions: {len(ranges)} published transition rates exceed100 and were independently confirmed against the exact original PDF cells. They remain unchanged, flagged in value_status and source_confirmed_range_exceptions.csv. These are not silently treated as ordinary bounded probabilities. No other invalid values are clamped or replaced.

Missing values: {M['missing_values']:,} exported blank numeric observations, with original marker and reason retained. Genuine zero stays numeric0. Source dash meanings remain conservative unless a published definition exists; CMS survey dash indicates no sample observation. No imputation.

Conflicts: {nconf} unresolved full-dimension conflict groups; all alternatives retain source IDs/editions. Kerala2019-20 Government SC dropout totals220(Review2020) versus213(Review2021), andST579versus583, remain separate. Different survey definitions, management populations, native stage codes and methodology periods are not collapsed merely because their values match.

Quarantine: {rawqrows:,} register rows covering {M['quarantined_candidate_cells']:,} known candidate cells plus source rows/lines whose observation grain cannot be established. See the summary by reason and full source-row JSON. Religious population codes are not guessed as caste groups; unknown Trans fields are not guessed as transfers or genders. Source capture versions replaced by supported alternatives are logged, not deleted from V9.

No nationwide Government outcome completeness or unconditional integration readiness is claimed. Partial/unknown2025-26coverage, source-defined retention, NEP/existing distinctions and the2022-23methodology break remain explicit.
''')
 md('research_question_readiness.md',f'''# Source readiness after Phase2

Public School Dropout and Retention Rates in India.

Individual usable records are structured for a later approved integration phase, with unresolved alternatives and provenance preserved. This is not a complete nationwide Government-school panel.

- Government dropout: {govrate:,} rate rows and {govcount:,} dropout-count rows, including district/state totals and historical context. Conservative target-year current-jurisdiction presence is {len(govslots)}/252. Counts are not rates; SC/ST Kerala district observations and overall primary/secondary parliamentary observations are not interchangeable.
- Government retention: Tamil Nadu's source-defined grade9-to10 series; not UDISE cumulative retention. No nationwide stage/gender panel.
- Government transition: no valid observations; the CSV is header-only. All-school transition remains comparison data.
- Government supporting records: enrolment, school facilities/counts and source-labelled PTR are available, but native stage codes without a defensible crosswalk remain unstandardised. Do not treat ptrTotal as separately measured at every level.
- Poverty: survey-round headcount, intensity andMPI stay outside academic-year chronology. Baseline/revised/publisher methods are not silently combined. Monetary poverty has no supported collected source and its CSV is header-only.
- Gender/social comparisons, trends, facility relationships, poverty integration and anomaly questions still require a justified compatible population, stage and time window. No such analysis or integration has been performed.

No original nationwide Government research question is fully supported across all requested years/dimensions. Proceeding to Phase3 requires explicit approval and documented decisions on conflicts, partial coverage and methodological compatibility.
''')
 md('phase2_completion_report.md',f'''# Phase2 completion report

Project: Public School Dropout and Retention Rates in India.

| Required measure | Result |
|---|---:|
| Requested CSV outputs | {M['output_datasets']} |
| Non-empty cleaned outputs, including filtered views | {M['datasets_nonempty']} |
| Known input candidate value cells | {known_input:,} |
| Unique base/national output observations | {M['base_output_observations']:,} |
| Exact duplicate value cells removed | {M['duplicates_removed']:,} |
| Unsupported numerical corrections |0|
| Unresolved conflict groups | {nconf} |
| Quarantined known value cells | {M['quarantined_candidate_cells']:,} |
| Quarantine register rows, mixed grains explicitly labelled | {rawqrows:,} |
| Exported missing numeric observations | {M['missing_values']:,} |
| Government dropout target state-year presence, conservative | {len(govslots)}/252 |
| Fully parsed logical tables, strict proxy | {full}/637 |
| Partially cleaned logical tables | {partial}/637 |
| Estimated cleaning completion, strict table proxy | {estimate}% |

The completion estimate counts only frozen V9 logical tables with relevant values parsed/converted and no known quarantined cells. It is an auditable conservative table-level progress measure, not the percentage of every underlying public measurement cleaned. Replaced/subset versions do not earn extra credit. Some deliberate exclusions are outside the target taxonomy, while unparsed line records have unknown observation counts; these limits prevent a defensible100%claim.

Extraction handling:317corrected UDISE grids were selected instead of outdated positionals; merged headers and printed table-context units were reconstructed. No underlying source numbers were invented or altered. Four inherited V9 footnote-order corrections remain traceable. Unresolved extraction/layout/definition issues were quarantined, not repaired by guess.

Integration readiness: **conditional at the individual-record level; not ready as a complete nationwide Government outcome dataset.** Accepted records retain original labels, units, scope, methods, page references and missing markers. Conflicts and native-stage comparability must be resolved or explicitly restricted during an approved Phase3. Government transition and monetary-poverty outputs are intentionally empty, with no fabricated records.

No data integration, EDA, correlation, modelling or visualisation occurred. V9 is unchanged. Phase3 has not started and requires user approval.
''')
 md('README.md','''# Public School Dropout and Retention Rates in India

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
''')
 print('Reports written; strict logical-table completion proxy',estimate,flush=True)
