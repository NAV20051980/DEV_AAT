#!/usr/bin/env python3
"""Usage: python run_cleaning.py --input ../complete_data_collection_v9.zip"""
from pathlib import Path
import sys,argparse,json,hashlib,csv,datetime,os
sys.path.insert(0,str(Path(__file__).resolve().parent/'scripts'))
from pipeline import Archive,Engine,sha_file,write_csv,parse_udise,parse_api,parse_kerala,parse_v9_outcomes,parse_wide_originals,parse_mpi,parse_mospi,verify_transition_exceptions,register_unselected

def main():
 base=Path(__file__).resolve().parent;(base/'run.pid').write_text(str(os.getpid()));cfg=json.loads((base/'config.json').read_text());ap=argparse.ArgumentParser();ap.add_argument('--input',type=Path,default=(base/cfg['input_archive']).resolve());ap.add_argument('--skip-archive-validation',action='store_true');args=ap.parse_args();a=Archive(args.input)
 digest=sha_file(args.input)
 if digest!=cfg['expected_input_sha256']:raise ValueError('Input SHA256 differs from frozen Version9 master')
 checks=[]
 if not args.skip_archive_validation:
  expected={r['path']:r for r in a.rows('file_manifest_v9.csv')}
  for n in sorted(a.names):
   b=a.raw(n);actual=hashlib.sha256(b).hexdigest();x=expected.get(n);ok=(len(b)==int(x['bytes']) and actual==x['sha256']) if x else n=='file_manifest_v9.csv';checks.append({'path':n,'bytes':len(b),'sha256':actual,'result':'PASS' if ok else 'FAIL','basis':'Master manifest' if x else 'Manifest self-reference exception'})
  assert all(x['result']=='PASS' for x in checks)
  write_csv(base/'input_archive_validation.csv',checks)
 print('Input validated',len(a.names),'members',flush=True)
 # Independently reproduce the ledger, source table counts and supporting-record presence.
 ledger=a.rows('verification_v9/logical_verification_ledger_v9.csv');n=sum(int(r['included_in_numerator']) for r in ledger);assert(len(ledger),n)==(637,589)
 original=a.js('verification_v9/metrics_v9.json');assert original['numerical_verification_percent']==round(n/len(ledger)*100,2)
 (base/'input_validation_metrics.json').write_text(json.dumps({'archive_sha256':digest,'archive_members':len(a.names),'member_hash_failures':sum(x['result']=='FAIL' for x in checks),'logical_tables':len(ledger),'verified_tables':n,'verified_percent':round(n/len(ledger)*100,2),'remaining_partial':len(ledger)-n,'full_new_source_comparison_cells':len(a.rows('verification_v9/new_source_corrected_cell_checks.csv')),'general_rubric_points':sum(int(x['v9']) for x in a.rows('collection_score_v9.csv')),'verification_limit':'Independently recounted ledger; inherited verification evidence not treated as a fresh recheck of every original table.'},indent=2))
 e=Engine(base,a)
 verify_transition_exceptions(e)
 for fn in [parse_udise,parse_kerala,parse_v9_outcomes,parse_wide_originals,parse_mpi,parse_mospi,parse_api,register_unselected]:
  fn(e);print(fn.__name__,dict(e.stats),flush=True)
 e.finish()
 from quality import run_qa
 run_qa(e,a,base)
 from reports import write_reports
 write_reports(e,a,base)
 print('Phase2 cleaning finished; see reports and quarantine register',flush=True)
if __name__=='__main__':main()
