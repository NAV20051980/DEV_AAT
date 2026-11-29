"""Idempotent correction of a combined-UT alias and irrelevant poverty scope.
Existing validated API records are reused. No source or indicator joins.
"""
from pathlib import Path
import csv,gzip,collections,importlib

def repair(E,A,R):
 reverse=any(k.replace('\n',' ').lower().startswith('daman') and v['state_ut']=='Dadra and Nagar Haveli and Daman and Diu' for k,v in E.sm.items())
 with gzip.open(R/'mpi_state_clean.csv.gz','rt') as f:poverty_ok=all(r['management_category']=='Unspecified' for r in csv.DictReader(f))
 if reverse and poverty_ok:return
 import normalise,pipeline
 old_state=normalise.state;importlib.reload(normalise);old_state.cache_clear();importlib.reload(pipeline)
 from pipeline import Engine,BASEFILES,parse_udise,parse_mpi,verify_transition_exceptions,write_csv
 T=R.parent.parent/'work/phase2/targeted_reexport';T.mkdir(parents=True,exist_ok=True);N=Engine(T,A);verify_transition_exceptions(N);parse_udise(N);parse_mpi(N);N.finish()
 replaced={sid for sid,m in E.sources.items() if m['capture_path'].startswith(('corrected_raw_tables/udise/','raw_tables_csv/poverty/'))};apis={sid for sid,m in E.sources.items() if '/udise_public_api/' in m['capture_path']}
 oldstats={sid:dict(E.source_stats.get(sid,{})) for sid in replaced};oldmeta={sid:dict(E.sources[sid]) for sid in replaced};actual={};changes=[];deltas={};physical_new=[]
 for name in E.handles:
  f=R/(name+('_clean.csv.gz' if name!='india_rows' else '.csv.gz'));n=T/f.name;old={};oldmpi=0
  # All selected report tables precede the API block. Only this small prefix is needed.
  with gzip.open(f,'rt',newline='') as src:
   rd=csv.DictReader(src);fields=rd.fieldnames
   for r in rd:
    if r['source_id'] in apis:break
    if r['source_id'] in replaced:
     if r['indicator_family']=='mpi_state':oldmpi+=1
     else:old[r['observation_id']]=r
  with gzip.open(n,'rt',newline='') as src:newrows=list(csv.DictReader(src))
  newcore={r['observation_id']:r for r in newrows if r['indicator_family']!='mpi_state'}
  assert set(old)<=set(newcore),(name,'Unexpected change to an existing core observation; do not append blindly')
  added=[r for r in newrows if r['indicator_family']!='mpi_state' and r['observation_id'] not in old];mpi=[r for r in newrows if r['indicator_family']=='mpi_state']
  for r in old.values():actual[r['observation_id']]=r
  for r in added:actual[r['observation_id']]=r
  if name in ['mpi_state','india_rows']:
   tmp=f.with_name(f.name+'.reexport')
   with gzip.open(f,'rt',newline='') as src,gzip.open(tmp,'wt',newline='',compresslevel=3) as dst:
    reader=csv.DictReader(src);writer=csv.DictWriter(dst,fieldnames=fields);writer.writeheader()
    for r in reader:
     if r['indicator_family']!='mpi_state':writer.writerow(r)
    writer.writerows(mpi);writer.writerows(added)
   tmp.replace(f)
   for r in mpi:actual[r['observation_id']]=r
  elif added:
   # RFC1952 permits concatenated gzip members. No extra CSV header is written.
   with gzip.open(f,'at',newline='',compresslevel=3) as dst:csv.DictWriter(dst,fieldnames=fields).writerows(added)
  delta=len(added)+len(mpi)-oldmpi;deltas[name]=delta
  changes.append({'dataset':f.name.removesuffix('.gz'),'new_source_backed_rows_added':len(added),'poverty_context_rows_replaced':oldmpi,'net_row_change':delta,'basis':'Same combined-UT alias, not aggregation. Poverty has no school-management population.'})
  if name in BASEFILES or name=='india_rows':physical_new.extend(added)
 # Retain existing preferred provenance for exact duplicates and add every new source link.
 dup=[]
 for d in N.logs.get('duplicate_records_log',[]):
  row=actual.get(d['observation_id'])
  if row:d=dict(d,kept_source_id=row['source_id'],kept_source_row=row['source_row'])
  if str(d.get('kept_source_id'))==str(d.get('duplicate_source_id')) and str(d.get('kept_source_row'))==str(d.get('duplicate_source_row')):continue
  dup.append(d)
 for name in BASEFILES+['india_rows']:
  with gzip.open(T/(name+('_clean.csv.gz' if name!='india_rows' else '.csv.gz')),'rt') as f:
   for r in csv.DictReader(f):
    target=actual.get(r['observation_id'])
    if target and (r['source_id'],r['source_row'])!=(target['source_id'],target['source_row']):dup.append({'family':r['indicator_family'],'observation_id':r['observation_id'],'kept_source_id':target['source_id'],'kept_source_row':target['source_row'],'duplicate_source_id':r['source_id'],'duplicate_source_row':r['source_row'],'duplicate_source_column':r['source_column'],'value':r['value'],'removed_value_cells':1,'reason':'Identical observation in newly resolved source row; existing primary provenance retained'})
 unique={}
 for d in dup:unique[(d['observation_id'],d['duplicate_source_id'],str(d['duplicate_source_row']),d.get('duplicate_source_column',''))]=d
 E.logs['duplicate_records_log']=[d for d in E.logs['duplicate_records_log'] if d.get('duplicate_source_id') not in replaced]+list(unique.values())
 for log in ['source_conflict_register','numeric_conversion_log','missing_value_report']:
  E.logs[log]=[x for x in E.logs.get(log,[]) if x.get('source_id',x.get('new_source_id')) not in replaced]+N.logs.get(log,[])
 qtmp=R/'quarantined_records.reexport.csv';qold=qnew=oldqrows=newqrows=0
 with (R/'quarantined_records.csv').open(newline='') as f,qtmp.open('w',newline='') as g:
  rd=csv.DictReader(f);w=csv.DictWriter(g,fieldnames=rd.fieldnames);w.writeheader()
  for r in rd:
   if r['source_id'] in replaced:qold+=int(r['affected_value_cells']);oldqrows+=1
   else:w.writerow(r)
  with (T/'quarantined_records.csv').open(newline='') as more:
   for r in csv.DictReader(more):w.writerow(r);qnew+=int(r['affected_value_cells']);newqrows+=1
 qtmp.replace(R/'quarantined_records.csv')
 for sid in replaced:E.sources.pop(sid,None);E.source_stats.pop(sid,None)
 E.sources.update(N.sources)
 for sid,ct in N.source_stats.items():E.source_stats[sid]=ct.copy()
 outcounts=collections.Counter(r['source_id'] for r in actual.values());dupc=collections.Counter()
 for d in E.logs['duplicate_records_log']:
  if d.get('duplicate_source_id') in N.sources:dupc[d['duplicate_source_id']]+=int(d.get('removed_value_cells',0))
 for sid in N.source_stats:E.source_stats[sid]['output_value_cells']=outcounts[sid];E.source_stats[sid]['duplicates_removed']=dupc[sid]
 E.sm.update(N.sm);E.lm.update(N.lm);E.mm.update(N.mm);E.transition_exceptions.update(N.transition_exceptions)
 E.stats['candidate_cells']+=N.stats['candidate_cells']-sum(int(v.get('input_value_cells',0)) for v in oldstats.values())
 E.stats['base_output_observations']+=sum(v for k,v in deltas.items() if k in BASEFILES or k=='india_rows')
 E.stats['duplicates_removed']=sum(int(r.get('removed_value_cells',0)) for r in E.logs['duplicate_records_log']);E.stats['conflict_events']=len(E.logs['source_conflict_register']);E.stats['missing_values']=len(E.logs['missing_value_report']);E.stats['quarantined_candidate_cells']+=qnew-qold;E.stats['quarantined_source_records']+=newqrows-oldqrows
 titles={x['raw_csv_path']:x['source_table_title_as_source'] for x in A.rows('raw_table_csv_inventory.csv')};oldfamilies=collections.Counter()
 for sid,ct in oldstats.items():
  p=oldmeta[sid]['capture_path'];fam=p.split('/')[2].lower() if p.startswith('corrected_raw_tables/udise/') else 'mpi_state'
  if fam=='management' and 'enrol' in titles.get(p.replace('corrected_raw_tables/','raw_tables_csv/'),'').lower():fam='enrolment'
  oldfamilies[fam]+=int(ct.get('input_value_cells',0))
 for fam in BASEFILES:E.stats['input_'+fam]+=N.stats.get('input_'+fam,0)-oldfamilies[fam]
 for k,d in deltas.items():E.stats['rows_'+k]+=d
 for r in physical_new:
  sid=r['source_id'];sample=(E.sources[sid]['capture_path'],r['source_row'],r['source_column'],r['raw_value'],r['value'],r['indicator_family'],r.get('pdf_page',''))
  if sample not in E.samples[sid]:E.samples[sid].append(sample)
 write_csv(R/'targeted_reexport_log.csv',changes);E.finish();print('Targeted source-table correction completed; unique base/national row delta',sum(v for k,v in deltas.items() if k in BASEFILES or k=='india_rows'),flush=True)
