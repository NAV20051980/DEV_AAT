"""Offline source spot checks, dataset QA and record-count reconciliation."""
from pathlib import Path
import gzip
import csv,json,re,collections,hashlib,io
from decimal import Decimal
import pandas as pd
import pdfplumber,pypdfium2 as pdfium
from html.parser import HTMLParser
from pipeline import write_csv,FIELDS,BASEFILES,source_headers,header_label
from normalise import number,text,state,STATES

class HTMLTables(HTMLParser):
 def __init__(self):super().__init__();self.tables=[];self.depth=0;self.table=[];self.row=None;self.cell=None
 def handle_starttag(self,t,a):
  if t=='table':
   if self.depth==0:self.table=[]
   self.depth+=1
  if self.depth and t=='tr':self.row=[]
  if self.depth and t in ['td','th']:self.cell=''
 def handle_data(self,d):
  if self.cell is not None:self.cell+=d
 def handle_endtag(self,t):
  if t in ['td','th'] and self.cell is not None:
   if self.row is not None:self.row.append(self.cell)
   self.cell=None
  if t=='tr' and self.row is not None:
   self.table.append(self.row);self.row=None
  if t=='table':
   self.depth-=1
   if self.depth==0:self.tables.append(self.table)

def run_qa(E,A,R):
 from repair_tables import repair
 repair(E,A,R)
 with gzip.open(R/'dropout_clean.csv.gz','rt') as check:
  if 'source_page' not in next(csv.reader(check)):raise RuntimeError('Pilot schema superseded: regenerate source-page-aware exports before final QA')
 # Native source dimensions, including caste/location/management codes, govern API conflicts.
 api_conflicts=[]
 for pk,entries in E.parents.items():
  byfield=collections.defaultdict(dict)
  for sig,provenance in entries.items():
   k,v,missing=sig
   if v!='':byfield[k][v]=provenance
  for k,vs in byfield.items():
   if len(vs)>1:api_conflicts.append({'conflict_key':hashlib.sha256((str(pk)+k).encode()).hexdigest()[:24],'family':pk[0],'academic_year':pk[2],'indicator':k,'existing_alternatives':json.dumps(vs),'resolution':'Unresolved native-source alternatives retained; no averaging','preferred_value':''})
 if api_conflicts:
  existing=list(csv.DictReader((R/'source_conflict_register.csv').open()));write_csv(R/'source_conflict_register.csv',existing+api_conflicts)
 E.seen.clear();E.parents.clear();E.conflict_values.clear()
 cache=R.parent.parent/'work/phase2/pdf_cache';cache.mkdir(parents=True,exist_ok=True);docs={};pldocs={};rowscache={};texts={};tablecache={};spot=[];apimap={x['dataset_id']:x for x in A.rows('public_api_table_inventory_v8.csv')};nativecache={}
 def original(meta):
  if meta['original_file'] and meta['original_file'] in A.names:return meta['original_file']
  fn=Path(meta['source_filename']).name
  exact=[n for n in A.names if n.startswith('original_files/') and Path(n).name==fn]
  return sorted(exact)[0] if exact else ''
 def local(p):
  f=cache/Path(p).name
  if not f.exists():f.write_bytes(A.raw(p))
  return f
 def bounded(p,pn,box):
  if p not in docs:docs[p]=pdfium.PdfDocument(local(p))
  pg=docs[p][pn-1];tp=pg.get_textpage();h=pg.get_height();l,t,r,b=box;s=tp.get_text_bounded(l+.12,h-b+.12,r-.12,h-t-.12);tp.close();pg.close();return s
 def tables(p,pn):
  if (p,pn) not in tablecache:tablecache[(p,pn)]=page(p,pn).find_tables()
  return tablecache[(p,pn)]
 def page(p,pn):
  if p not in pldocs:pldocs[p]=pdfplumber.open(local(p))
  return pldocs[p].pages[pn-1]
 # Fully verify every exported direct Government outcome cell, not just a15cell sample.
 for name in ['government_dropout','government_retention','government_transition']:
  with gzip.open(R/(name+'_clean.csv.gz'),'rt') as gf:
   for r in csv.DictReader(gf):
    sid=r['source_id'];p=E.sources[sid]['capture_path'];sample=(p,r['source_row'],r['source_column'],r['raw_value'],r['value'],r['indicator_family'],r.get('pdf_page',''))
    if sample not in E.samples[sid]:E.samples[sid].append(sample)
 for sid,samples in E.samples.items():
  meta=E.sources[sid];orig=original(meta)
  for sample in samples:
   path,row,col,raw,val,fam=sample[:6];sample_page=sample[6] if len(sample)>6 else ''
   sourcecell='';basis='';status='UNRESOLVED';why='';loc=''
   try:
    if '/udise_public_api/' in path:
     it=apimap[path];
     if path not in nativecache:nativecache[path]=A.js(it['original_file'])['data']
     data=nativecache[path];sourcecell=str(data[int(row)-2].get(col,''));basis='Exact original native JSON field and record';orig=it['original_file']
    elif path.startswith('corrected_raw_tables/udise/'):
     rr=rowscache.setdefault(path,A.rows(path));m=re.match(r'grid(\d+):column(\d+)',col);candidates=[r for r in rr if r['grid_row']==str(row) and r['grid_index']==m[1] and (not sample_page or r['pdf_page_1_based']==sample_page)];rec=next(r for r in candidates if str(json.loads(r['source_cells_json'])[int(m[2])-1])==str(raw));box=json.loads(rec['source_cell_bboxes_json'])[int(m[2])-1];pn=int(rec['pdf_page_1_based']);sourcecell=bounded(orig,pn,box);loc=f'PDF{pn},grid{m[1]},row{row},column{m[2]}';basis='Independent PDFium bounded original cell'
    elif path.endswith('LS2444_AnnexureIII_full_source_corrected.csv'):
     geo=A.js('verification_v9/LS2444_extraction_geometry.json');yr=re.search(r'20\d\d-\d\d',col)[0];j=1+(['2018-19','2019-20','2020-21'].index(yr))+(3 if 'Secondary' in col else 0);box=geo['data_cells'][int(row)-4][j];sourcecell=bounded(orig,5,box);basis='Independent PDFium original physical source cell';loc=f'PDF5,row{row},column{j+1}'
    elif path.endswith('TN_CAG2022_Table2_1_source.csv'):
     rr=A.grid(path);yr=re.search(r'20\d\d-\d\d',col)[0];j=rr[0].index(yr);tb=tables(orig,26)[0];sourcecell=bounded(orig,26,tb.rows[int(row)-1].cells[j+1]);basis='Independent PDFium bounded original table cell';loc=f'PDF26,printed8,row{row},column{j+2}'
    elif '/kerala/' in path and path.startswith('corrected_raw_tables_v8'):
     g=A.js('verification_v8/'+Path(path).name+'.geometry.json');mg=col.split(' | ')[0];hd=col.split(' | ')[1];j=['Govt. School','Private Aided School','Private Un-Aided School','Total'].index(mg)*3+['Enrolment','Drop out','%Drop out'].index(hd)+2;box=g['bboxes'][int(row)-1][j];pn=int(meta['pdf_page']);sourcecell=bounded(orig,pn,box);basis='Independent PDFium original numeric cell; corrected vertical header';loc=f'PDF{pn},row{row},column{j+1}'
    elif '/kerala/' in path and 'nativeHTML' in path:
     h=HTMLTables();h.feed(A.txt(orig));html_tables=[t for t in h.tables if len(t)>=8];t=html_tables[0];mg=col.split(' | ')[0];hd=col.split(' | ')[1];rr=rowscache.setdefault(path,A.grid(path));r=rr[int(row)-1];offset=2 if len(r)==14 else 1;j=['Govt. School','Private Aided School','Private Un-Aided School','Total'].index(mg)*3+['Enrolment','Drop out','%Drop out'].index(hd)+offset;sourcecell=t[int(row)-1][j];basis='Exact original government HTML table cell; no reader surrogate';loc=f'HTMLtable,row{row},cell{j+1}'
    elif 'Q1131' in path:
     rr=A.rows(path);cells=[json.loads(r['cells_as_source_json']) for r in rr];first=next(i for i,r in enumerate(cells) if state(r[0]));heads=source_headers(cells[:first]);j=next(j for j in range(1,len(cells[first])) if header_label(heads,j)==col);pn=int(rr[0]['pdf_page']);tb=tables(orig,pn)[0];sourcecell=bounded(orig,pn,tb.rows[int(row)-1].cells[j]);basis='Independent PDFium original source cell';loc=f'PDF{pn},row{row},column{j+1}'
    elif '/mospi/' in path:
     rr=A.rows(path);r=rr[int(row)-2];st=r['State/UT'];pn=int(meta['pdf_page']);lines=(page(orig,pn).extract_text() or '').splitlines();line=next(l for l in lines if re.sub(r'\s+','',l).lower().startswith(re.sub(r'\s+','',st).lower()));tail=line[re.search(r'\d|[-–]',line).start():];nums=re.findall(r'\d+(?:\.\d+)?|[-–]',tail);mg,loc,stage,g=col.split(' | ');j=['Male','Female','Person'].index(g)+3*(['Rural','Urban','Rural+Urban'].index(loc) if pn<49 else ['Government','Private aided','Private unaided (recognised)','Others'].index(mg));sourcecell=nums[j];basis='Independent original PDF state row, printed management/location/gender column order';loc=f'PDF{pn},state{st},column{j+2}'
    elif 'RBI_Table10' in path:
     if orig:
      h=HTMLTables();h.feed(A.txt(orig));t=max(h.tables,key=len);rr=A.rows(path);r=rr[int(row)-2];st=r['html_cell_1_as_source'];tr=next(r for r in t if r and state(r[0])==state(st));ind=col.split(' | ')[1];j=1+(['headcount_ratio','intensity','mpi'].index(ind))+(3 if 'NFHS-5' in col else 0);sourcecell=tr[j];basis='Original RBI native HTML table cell';loc=f'HTMLrow for {st},column{j+1}'
    elif 'NITI_MPI_Progress' in path:
     rr=A.rows(path);r=rr[int(row)-2];st=r['State/UT_as_source'];pn=int(r['pdf_page_number']);p=page(orig,pn);full=p.extract_text(line_dir_rotated='ltr',char_dir_rotated='btt') or '';label=r'\s*'.join(re.escape(c) for c in st if not c.isspace());match=re.search(label,full,re.I);tail=full[match.end():];nums=re.findall(r'[-−]?\d+(?:\.\d+)?%?',tail);keys=[k for k in r if k.startswith(('Headcount Ratio','Intensity','MPI'))];sourcecell=nums[keys.index(col)];basis='Independent original PDF state row and printed numeric-column order';loc=f'PDF{pn},state{st},field{col}'
    elif 'LSQ5814' in path:
     rr=A.rows(path);r=rr[int(row)-2];cat=r['Social Category'];tb=tables(orig,3)[0];tr=next(x for x in tb.extract() if x[0]==cat);cols=[k for k in r if re.match(r'(Primary|Upper Primary|Secondary) (Girls|Boys|Overall)',k)];j=cols.index(col)+1;sourcecell=tr[j];basis='Original national SC/ST PDF table, exact social row and stage/gender column';loc=f'PDF3,{cat},column{j+1}'
    elif orig and orig.lower().endswith('.pdf'):
     rr=A.rows(path);r=rr[int(row)-2];pn=int(meta['pdf_page']);p=page(orig,pn);st=next((v for k,v in r.items() if 'State' in k and state(v)),r.get('geography_as_source',''));tbrows=[]
     for tb in tables(orig,pn):tbrows+=tb.extract()
     candidates=[r for r in tbrows if any(state(c)==state(st) and state(st) for c in r if c)]
     if candidates:
      matches=[text(v) for r in candidates for v in r if v is not None and number(v)[0]==val and val!=''];sourcecell=matches[0] if matches else '';basis='Original PDF state-row numeric membership; inherited full column verification retained';loc=f'PDF{pn},state{st}'
     else:
      lines=(p.extract_text() or '').splitlines();sourcecell=next((v for l in lines if text(st).lower() in text(l).lower() for v in re.findall(r'[-−]?\d+(?:\.\d+)?%?',l) if number(v)[0]==val),'');basis='Original PDF labelled row membership; no new full-column verification claim';loc=f'PDF{pn},state{st}'
    else:why='Original source/layout not available for independent exact cell comparison'
    if sourcecell!='':
     v2,m2,mark2,ac2=number(sourcecell)
     if ((val!='' and v2!='' and Decimal(val)==Decimal(v2)) or (val==v2=='' and text(raw)==text(sourcecell))):status='PASS'
     else:status='FAIL';why='Original source-cell numerical conversion differs; do not silently repair'
    elif raw=='' and val=='' and basis:status='PASS'
   except Exception as ex:why=type(ex).__name__+': '+str(ex)
   spot.append({'source_id':sid,'capture_path':path,'source_row':row,'source_column':col,'original_file':orig,'source_location':loc,'raw_value':raw,'cleaned_value':val,'independent_source_cell':sourcecell,'check_basis':basis,'result':status,'limitation':why})
  nativecache.clear()
 write_csv(R/'source_spot_checks.csv',spot)
 for d in docs.values():d.close()
 for d in pldocs.values():d.close()
 # Validate actual exported CSVs with pandas, retaining numeric strings when reading.
 qa=[];coverage=[];covmap={};summ=[];scop=[];allnumericfail=0
 for name,f in E.handles.items():
  path=R/(name+('_clean.csv.gz' if name!='india_rows' else '.csv.gz'));
  if not path.exists():path=R/(name+('_clean.csv' if name!='india_rows' else '.csv'))
  count=missing=numericfail=rangefail=statefail=yearfail=nationalfail=duplicatefail=consistencyfail=provenancefail=0;states=set();years=set();mgs=set();units=set();genders=set();groups=collections.Counter();sids=set();seen=set()
  for df in pd.read_csv(path,dtype=str,keep_default_na=False,chunksize=50000):
   count+=len(df);missing+=int(df.value.eq('').sum());values=pd.to_numeric(df.value.replace('',pd.NA),errors='coerce');numericfail+=int((df.value.ne('') & values.isna()).sum());rangefail+=int(((df.unit.eq('percent') & ((values<0)|(values>100)) & ~df.value_status.eq('Source-confirmed out-of-range transition rate'))|(~df.unit.eq('percent') & (values<0))).sum());statefail+=int((~df.state_ut.isin(STATES)).sum());yearfail+=int((df.academic_year.ne('') & ~df.academic_year.str.fullmatch(r'20\d{2}-\d{2}')).sum());nationalfail+=int(df.state_ut.eq('India').sum()) if name!='india_rows' else int(df.state_ut.ne('India').sum())
   expected=df.raw_value.map(lambda x:number(x)[0]);consistencyfail+=int(df.value.ne(expected).sum());bad_sources={sid for sid in set(df.source_id) if sid not in E.sources or not E.sources[sid]['source_url'] or not E.sources[sid]['source_filename']};provenancefail+=int(df.source_id.isin(bad_sources).sum())
   ids=df.observation_id.tolist();duplicatefail+=len(ids)-len(set(ids));duplicatefail+=sum(v in seen for v in set(ids));seen.update(ids);states.update(df.state_ut);years.update(v for v in df.academic_year if v);mgs.update(df.management_category);units.update(df.unit);genders.update(df.gender);groups.update(df.scope_group);sids.update(df.source_id)
   if name.startswith('government_'):statefail+=int(df.management_category.ne('Government').sum())
   if name.startswith('all_school_'):statefail+=int(df.management_category.ne('All Managements').sum())
   for cols,grp in df.groupby(['academic_year','reference_period','indicator_family','unit','education_level','original_education_level','structure_edition','methodology','management_category','coverage_status'],dropna=False):
    ck=(path.name.removesuffix('.gz'),*cols)
    if ck not in covmap:covmap[ck]={'rows':0,'states':set(),'genders':set(),'categories':set()}
    covmap[ck]['rows']+=len(grp);covmap[ck]['states'].update(grp.state_ut);covmap[ck]['genders'].update(grp.gender);covmap[ck]['categories'].update(grp.social_category)
  failures=numericfail+rangefail+statefail+yearfail+nationalfail+duplicatefail+consistencyfail+provenancefail;allnumericfail+=failures
  qa.append({'dataset':path.name.removesuffix('.gz'),'rows':count,'blank_values':missing,'numeric_failures':numericfail,'range_failures':rangefail,'state_or_scope_failures':statefail,'year_format_failures':yearfail,'national_separation_failures':nationalfail,'duplicate_observation_ids':duplicatefail,'raw_to_clean_value_failures':consistencyfail,'provenance_failures':provenancefail,'status':'PASS' if failures==0 else 'FAIL'})
  scop.append({'dataset':path.name.removesuffix('.gz'),'groups':json.dumps(groups),'management_categories':';'.join(sorted(mgs)),'rows':count,'original_provenance':'source_id -> source_registry.csv -> original V9 archive; source row and column retained','scope_limitation':'Empty header-only dataset has no invented records' if not count else 'Detailed source definitions and comparability notes retained'})
  summ.append({'dataset':path.name.removesuffix('.gz'),'output_rows':count,'missing_values':missing,'academic_years':';'.join(sorted(years)),'state_ut_count':len(states-{'India'}),'states_uts':';'.join(sorted(states)),'management_coverage':';'.join(sorted(mgs)),'units':';'.join(sorted(units)),'source_tables':len(sids),'verification_status':'Exported record checks passed' if not failures else 'Unresolved QA failures','view_note':'Filtered view of base families; do not add these rows to unique base totals' if name.startswith(('government_','all_school_')) or name=='rural_urban' else 'Base family / separately held national records'})
 coverage=[dict(zip(['dataset','academic_year','reference_period','indicator_family','unit','education_level','original_education_level','structure_edition','methodology','management_category','coverage_status'],k),rows=v['rows'],states_uts=';'.join(sorted(v['states'])),gender_labels=';'.join(sorted(v['genders'])),social_categories=';'.join(sorted(v['categories']))) for k,v in covmap.items()]
 write_csv(R/'dataset_qa_checks.csv',qa);write_csv(R/'cleaning_summary.csv',summ);write_csv(R/'cleaned_dataset_scope_register.csv',scop);write_csv(R/'cleaned_data_coverage_matrix.csv',coverage)
 # Record source-level input/output reconciliation including rejected cells and excluded versions.
 ss=[]
 for sid,ct in E.source_stats.items():ss.append(dict(E.sources[sid],**ct))
 write_csv(R/'source_cleaning_summary.csv',ss)
 write_csv(R/'data_dictionary.csv',[{'field':f,'type':'decimal string / numeric CSV value' if f=='value' else 'string','description':{'value':'Converted numeric value in source units; blank for source missing marker','raw_value':'Original source-capture value, unchanged','source_id':'Lookup in source_registry.csv; exact original URL, filename, table and page','indicator_family':'Separate base indicator family; not a merged measurement','reference_period':'Poverty/survey reference period, not an academic-year assignment','original_population_code':'Native source category/item code, retained without unsupported interpretation','source_edition':'Publication/report edition; conflicting editions are not averaged','methodology_break_flag':'True for verified student-wise UDISE period from2022-23; source-specific methods distinct','scope_group':'A direct Govt outcome; B Govt support; C comparison/context; D excluded/quarantined','original_education_level':'Original printed class range/stage or native field code; no NEP crosswalk guessed','missing_reason':'Conservative reason from source marker; dash not assigned zero'}.get(f,'Source-preserving observation dimension or provenance field; see README and mappings')} for f in FIELDS])
 results=collections.Counter(r['result'] for r in spot);metrics=dict(E.stats);metrics['independently_recomputed_v9_government_support_presence']=len(E.support_presence);metrics.update(dataset_qa_failures=allnumericfail,source_spot_check_results=dict(results),source_tables_with_spotchecks=len(E.samples),datasets_nonempty=sum(r['output_rows']>0 for r in summ),output_datasets=len(summ),unique_base_plus_national_rows=E.stats['base_output_observations'])
 (R/'phase2_metrics.json').write_text(json.dumps(metrics,indent=2))
 print('Export QA',len(qa),'files; failed checks',allnumericfail,'spot',dict(results),flush=True)
