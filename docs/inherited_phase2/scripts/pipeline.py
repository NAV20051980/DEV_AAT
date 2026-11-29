"""Offline source-faithful Phase2 processing. No indicator joins or imputation."""
from pathlib import Path
import csv,io,json,re,zipfile,hashlib,collections,datetime,shutil,math,random,gzip
from decimal import Decimal
import pandas as pd
from normalise import text,key,state,year,number,level,management,gender,social,STATES
FIELDS=['observation_id','state_ut','district','academic_year','reference_period','education_level','gender','social_category','management_category','location_category','indicator','indicator_family','value','unit','raw_value','original_state_name','original_year_label','original_education_level','original_gender','original_social_category','original_management','original_column_header','methodology','methodology_break_flag','comparability_note','structure_edition','coverage_status','provisional_flag','source_id','source_row','source_column','verification_status','scope_group','original_population_code','school_category_as_source','school_type_as_source','footnote_marker','missing_reason','source_edition','value_status','source_page','pdf_page']
BASEFILES=['dropout','retention','transition','ptr','infrastructure','enrolment','management','rural_urban','mpi_state','monetary_poverty']

def sha_file(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()

class Archive:
 def __init__(self,path):self.path=path;self.z=zipfile.ZipFile(path);self.prefix='complete_data_collection_v9/';self.names={n[len(self.prefix):] for n in self.z.namelist() if n.startswith(self.prefix) and not n.endswith('/')}
 def raw(self,p):return self.z.read(self.prefix+p)
 def txt(self,p):return self.raw(p).decode('utf-8-sig')
 def rows(self,p):return list(csv.DictReader(io.StringIO(self.txt(p))))
 def grid(self,p):return list(csv.reader(io.StringIO(self.txt(p))))
 def js(self,p):return json.loads(self.txt(p))
 def paths(self,prefix,suffix='.csv'):return sorted(n for n in self.names if n.startswith(prefix) and n.endswith(suffix))

class Engine:
 def __init__(self,root,archive):
  self.root=root;self.a=archive;self.sources={};self.selection=[];self.logs=collections.defaultdict(list);self.stats=collections.Counter();self.sm={};self.lm={};self.mm={};self.samples=collections.defaultdict(list);self.buffer=collections.defaultdict(list);self.seen={};self.parents={};self.conflict_values=collections.defaultdict(dict);self.source_stats=collections.defaultdict(collections.Counter);self.handles={};self.writers={};self.source_meta={};self.source_files={};self.api_fields=[];self.support_presence=set();self.transition_exceptions=set()
  self.qfields=['record_id','source_id','capture_path','source_row','reason','grain','affected_value_cells','raw_record_json']
  self.qf=(root/'quarantined_records.csv').open('w',newline='');self.qw=csv.DictWriter(self.qf,fieldnames=self.qfields);self.qw.writeheader()
  for n in BASEFILES+['india_rows','government_dropout','government_retention','government_transition','government_infrastructure','government_ptr','government_enrolment','all_school_dropout','all_school_retention','all_school_transition']:
   f=gzip.open(root/(n+('_clean.csv.gz' if n!='india_rows' else '.csv.gz')),'wt',newline='',compresslevel=3);w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();self.handles[n]=f;self.writers[n]=w
 def sid(self,path,meta=None):
  sid='S'+hashlib.sha256(path.encode()).hexdigest()[:12]
  if sid not in self.sources:
   m=dict(meta or {});fn=Path(str(m.get('source_filename',''))).name
   if not m.get('original_file') and fn:m['original_file']=next((n for n in self.a.names if n.startswith('original_files/') and Path(n).name==fn),'')
   self.sources[sid]={'source_id':sid,'capture_path':path,'source_filename':m.get('source_filename',''),'source_url':m.get('source_url',''),'source_table':m.get('table_number',m.get('table_number_as_source','')),'source_page':m.get('printed_page',m.get('printed_page_as_catalogued',m.get('printed_page_number',''))),'pdf_page':m.get('pdf_page',m.get('pdf_page_1_based',m.get('pdf_page_number',''))),'original_file':m.get('original_file',''),'source_edition':m.get('report_year',''),'notes':m.get('limitations',m.get('limits',''))}
  return sid
 def quarantine(self,path,row,raw,reason,affected=1,grain='value_cell',meta=None):
  sid=self.sid(path,meta);self.stats['quarantined_source_records']+=1;self.stats['quarantined_candidate_cells']+=affected;self.source_stats[sid]['quarantined_cells']+=affected
  self.qw.writerow(dict(record_id='Q'+str(self.stats['quarantined_source_records']),source_id=sid,capture_path=path,source_row=row,reason=reason,grain=grain,affected_value_cells=affected,raw_record_json=json.dumps(raw,ensure_ascii=False)))
 def select(self,path,decision,reason,parent=''):
  self.selection.append({'capture_path':path,'decision':decision,'reason':reason,'replaces_or_parent':parent})
 def emit(self,family,path,row,col,raw,original_state,yr='',stage='',g='',cat='',mg='',loc='',unit='',indicator='',meta=None,district='',edition='unknown',method='',note='',ref='',pop='',schoolcat='',schooltype='',verified='Source-supported capture; cleaned conversion checked',coverage='',provisional='',source_edition=''):
  sid=self.sid(path,meta);self.stats['candidate_cells']+=1;self.stats['input_'+family]+=1;self.source_stats[sid]['input_value_cells']+=1
  st=state(original_state)
  if not st:self.quarantine(path,row,{'state':original_state,'column':col,'value':raw},'Unmapped or ambiguous geographical label',meta=meta);return
  self.sm[original_state]={'original_state_name':original_state,'state_ut':st,'mapping_rule':'Exact normalised alias; no historical aggregation','historical_unit':st in ['Dadra and Nagar Haveli','Daman and Diu'],'boundary_note':'Do not combine historical units or assume constant Jammu/Kashmir boundaries; preserve source footnotes'}
  ay=year(yr);ed=edition
  if not ay and not ref and family not in ['mpi_state','monetary_poverty']:
   self.quarantine(path,row,{'year':yr,'value':raw,'column':col},'No defensible single academic year label',meta=meta);return
  val,miss,mark,action=number(raw)
  if text(raw) in ['-','–'] and 'CMS Education2025' in method:miss='Not reported: no sample observation in published survey table'
  if action=='conversion_failed':self.quarantine(path,row,{'column':col,'raw_value':raw},'Numerical conversion failed; multiline/multiple values not guessed',meta=meta);self.stats['numerical_conversion_failures']+=1;return
  if not unit:self.quarantine(path,row,{'column':col,'raw_value':raw},'Source unit/indicator meaning unresolved',meta=meta);return
  exception=(path,str(row),str(col),val) in self.transition_exceptions
  if val!='' and not exception and ((unit=='percent' and not 0<=Decimal(val)<=100) or (unit in ['students','schools','teachers','ratio','index','books','classrooms','buildings','per school ratio'] and Decimal(val)<0)):
   self.quarantine(path,row,{'column':col,'raw_value':raw,'parsed_value':val,'unit':unit},'Source value outside permitted range; retained without clamping; original confirmation unresolved',meta=meta);self.stats['invalid_values_quarantined']+=1;return
  std,lnote=level(stage,ed,family);self.lm[(stage,ed,family)]={'original_education_level':stage,'structure_edition':ed,'indicator_family':family,'education_level':std,'crosswalk_note':lnote}
  mstd=management(mg);self.mm[mg]={'original_management':mg,'management_category':mstd,'rule':'Explicit printed label or documented source management descriptor; aided separate'}
  gs=gender(g);cs=social(cat)
  # No source total label means no invented Total gender.
  if not method:
   if 'udise/' in path or 'Q1131' in path or 'RSUQ_533' in path:method='Student-wise' if ay and ay>='2022-23' else 'School-wise'
   else:method='Unspecified methodology'
  breakflag=method=='Student-wise' and ay>='2022-23'
  comp='2022-23 UDISE methodology break; avoid unqualified historical comparisons' if breakflag else ''
  if ed=='nep':comp+='; NEP stages kept separate from existing structure'
  comp='; '.join(x for x in [comp,note,lnote if not std else ''] if x)
  scope='A' if mstd=='Government' and family in ['dropout','retention','transition'] else 'B' if mstd=='Government' and family in ['ptr','infrastructure','enrolment','management','rural_urban'] else 'C' if mstd!='Unspecified' or family in ['mpi_state','monetary_poverty'] else 'D'
  if 'survey' in method.lower():scope='C'
  if scope=='D':self.quarantine(path,row,{'column':col,'value':raw,'management_as_source':mg},'Management population not established; excluded from usable datasets',meta=meta);return
  if ay and ay not in ['2019-20','2020-21','2021-22','2022-23','2023-24','2024-25','2025-26']:coverage='Outside target academic-year window; original historical observation retained'
  if not coverage:coverage='Partial/availability not independently established' if ay=='2025-26' else 'As published; source-specific coverage'
  if not provisional:provisional='Unknown' if ay=='2025-26' else 'Not identified as provisional'
  d=dict.fromkeys(FIELDS,'');d.update(state_ut=st,district=district,academic_year=ay,reference_period=ref,education_level=std,gender=gs,social_category=cs,management_category=mstd,location_category=loc or 'Not specified',indicator=indicator or family,indicator_family=family,value=val,unit=unit,raw_value=raw,original_state_name=original_state,original_year_label=yr,original_education_level=stage,original_gender=g,original_social_category=cat,original_management=mg,original_column_header=col,methodology=method,methodology_break_flag=breakflag,comparability_note=comp,structure_edition=ed,coverage_status=coverage,provisional_flag=provisional,source_id=sid,source_row=row,source_column=col,verification_status=verified,scope_group=scope,original_population_code=pop,school_category_as_source=schoolcat,school_type_as_source=schooltype,footnote_marker=mark,missing_reason=miss.strip(),source_edition=source_edition or self.sources[sid]['source_edition'],source_page=(meta or {}).get('printed_page',(meta or {}).get('printed_page_as_catalogued',(meta or {}).get('printed_page_number',''))),pdf_page=(meta or {}).get('pdf_page',(meta or {}).get('pdf_page_1_based',(meta or {}).get('pdf_page_number',''))),value_status='Source-confirmed out-of-range transition rate' if exception else 'Missing' if val=='' else 'Valid numeric source value')
  # Detailed management and school descriptors remain dimensions, even after broad category mapping.
  dim=[family,st,district,ay,ref,std,stage,gs,cs,pop,mstd,text(mg),loc,indicator,unit,method,ed,schoolcat,schooltype,note]
  dk=hashlib.sha256(json.dumps(dim,ensure_ascii=False).encode()).hexdigest()[:24];obs='O'+hashlib.sha256((dk+'|'+val+'|'+str(miss)).encode()).hexdigest()[:20];d['observation_id']=obs
  # Strict exact duplicates only; same values but different detailed populations remain legitimate.
  duplicate=(dk,val,miss.strip())
  if '/udise_public_api/' not in path and duplicate in self.seen:
   old=self.seen[duplicate];self.logs['duplicate_records_log'].append({'family':family,'observation_id':obs,'kept_source_id':old[0],'kept_source_row':old[1],'duplicate_source_id':sid,'duplicate_source_row':row,'duplicate_source_column':col,'value':val,'removed_value_cells':1,'reason':'Identical complete normalised dimensions and value; provenance retained here'});self.stats['duplicates_removed']+=1;self.source_stats[sid]['duplicates_removed']+=1;return
  if '/udise_public_api/' not in path:self.seen[duplicate]=(sid,row)
  cv=self.conflict_values[dk] if '/udise_public_api/' not in path else {}
  if cv and val not in cv and val!='':
   self.logs['source_conflict_register'].append({'conflict_key':dk,'family':family,'state_ut':st,'district':district,'academic_year':ay,'indicator':indicator,'existing_alternatives':json.dumps(cv),'new_value':val,'new_source_id':sid,'new_source_row':row,'resolution':'Unresolved; retain alternatives; no explicit source supersession identified','preferred_value':''});self.stats['conflict_events']+=1
  if val!='' and '/udise_public_api/' not in path:cv[val]=sid
  if action!='unchanged':self.logs['numeric_conversion_log'].append({'source_id':sid,'source_row':row,'source_column':col,'raw_value':raw,'value':val,'action':action,'footnote_marker':mark})
  if miss.strip():self.logs['missing_value_report'].append({'observation_id':obs,'family':family,'source_id':sid,'source_row':row,'original_marker':raw,'missing_reason':miss.strip()});self.stats['missing_values']+=1
  self.stats['base_output_observations']+=1;self.source_stats[sid]['output_value_cells']+=1
  if len(self.samples[sid])<15:self.samples[sid].append((path,row,col,str(raw),val,family,str((meta or {}).get('pdf_page',(meta or {}).get('pdf_page_1_based',(meta or {}).get('pdf_page_number',''))))))
  destination='india_rows' if st=='India' else family
  self.writers[destination].writerow(d);self.stats['rows_'+destination]+=1
  if st!='India':
   if mstd=='Government' and scope in ['A','B'] and family in ['dropout','retention','transition','ptr','infrastructure','enrolment']:
    self.writers['government_'+family].writerow(d);self.stats['rows_government_'+family]+=1
   if mstd=='All Managements' and family in ['dropout','retention','transition']:
    self.writers['all_school_'+family].writerow(d);self.stats['rows_all_school_'+family]+=1
  # Reusing records as a requested location view is not an indicator join.
  if st!='India' and loc in ['Rural','Urban'] and family in ['infrastructure','management','enrolment']:
   self.writers['rural_urban'].writerow(d);self.stats['rows_rural_urban_view']+=1
 def finish(self):
  for f in self.handles.values():f.close()
  self.qf.close()
  for n,rr,heads in [('state_name_mapping',list(self.sm.values()),['original_state_name','state_ut']),('education_level_mapping',list(self.lm.values()),['original_education_level','education_level']),('management_category_mapping',list(self.mm.values()),['original_management','management_category']),('source_registry',list(self.sources.values()),['source_id']),('source_capture_selection',self.selection,['capture_path','decision','reason']),*[(n,r,[]) for n,r in self.logs.items()]]:write_csv(self.root/(n+'.csv'),rr,heads)
  for n in ['duplicate_records_log','source_conflict_register','missing_value_report','numeric_conversion_log']:
   p=self.root/(n+'.csv')
   if not p.exists():write_csv(p,[],['status','note'])
  write_csv(self.root/'source_processing_counts.csv',[dict(source_id=sid,**st) for sid,st in self.source_stats.items()])
  (self.root/'processing_metrics.json').write_text(json.dumps(dict(self.stats),indent=2))

def write_csv(path,rows,fields=None):
 fields=fields if not rows else list(dict.fromkeys(k for r in rows for k in r))
 with path.open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=fields or ['status']);w.writeheader();w.writerows(rows)

def edition(meta):
 s=' '.join(str(v) for v in meta.values()).lower()
 return 'nep' if 'nep' in s else 'existing' if 'existing' in s else 'unknown'

def source_headers(rows):
 # Expand only actual merged header positions. None denotes continuation; blank denotes an empty printed cell.
 out=[]
 for row in rows:
  if all(c is None or re.fullmatch(r'\(?\s*\d[\d\s]*\s*\)?',str(c)) or text(c)=='' for c in row):continue
  expanded=[];last=''
  for c in row:
   if c is not None:last=text(c)
   expanded.append(last)
  out.append(expanded)
 return out

def header_label(h,j):return ' | '.join(dict.fromkeys(r[j] for r in h if j<len(r) and r[j]))
def stage_from(h):
 candidates=[x for x in h.split(' | ') if re.search('primary|secondary|elementary|preparatory|foundational|middle',x,re.I)]
 return candidates[-1] if candidates else ''
def gender_from(h):
 for x in reversed(h.split(' | ')):
  if text(x).lower() in ['boys','girls','total','overall','male','female']:return text(x)
 return ''
def mg_from(h,default='All Managements'):
 seg=h.split(' | ')
 for i,t in enumerate(seg):
  tail=re.split(r'\s*[–—]\s*|\s-\s',t)[-1]
  if len(tail)>55 or any(w in tail.lower() for w in ['number of','percentage of','availability of','enrolment of']):continue
  if management(tail) not in ['Unspecified','All Managements']:return tail+(' '+seg[i+1] if i+1<len(seg) and seg[i+1] in ['KVS','NVS','Other Central Government','State Government'] else '')
 return default

def geometry_headers(gr,first,active):
 result={}
 for j in active:
  box=next((json.loads(r['source_cell_bboxes_json'])[j] for r in gr[first:] if j<len(json.loads(r['source_cell_bboxes_json'])) and json.loads(r['source_cell_bboxes_json'])[j] is not None),None)
  if box is None:continue
  cx=(box[0]+box[2])/2;parts=[]
  for r in gr[:first]:
   for cell,b in zip(json.loads(r['source_cells_json']),json.loads(r['source_cell_bboxes_json'])):
    if cell is None or b is None or not b[0]-.05<=cx<=b[2]+.05:continue
    t=text(cell)
    if not t or re.fullmatch(r'\(?\s*\d[\d\s]*\s*\)?',t):continue
    if t not in parts:parts.append(t)
  result[j]=' | '.join(parts)
 return result

def parse_udise(E):
 A=E.a;catalog={x['raw_csv_path']:x['source_table_title_as_source'] for x in A.rows('raw_table_csv_inventory.csv')}
 for path in A.paths('corrected_raw_tables/udise/'):
  fam=path.split('/')[2].lower();rs=A.rows(path);meta=rs[0] if rs else {};meta=dict(meta,source_filename=meta.get('source_filename',''),source_url=meta.get('source_url',''),table_number=meta.get('table_number_as_source',''))
  # Edition follows the source URL, which can contradict a local filename.
  ed=edition({'url':meta.get('source_url','')});E.select(path,'Selected corrected grid','Latest supported ruled-grid capture; old positional raw-long is not used',path.replace('corrected_raw_tables/','raw_tables_csv/'))
  groups=collections.defaultdict(list)
  for r in rs:groups[(r['pdf_page_1_based'],r['grid_index'])].append(r)
  for (page,gi),gr in groups.items():
   cells=[json.loads(x['source_cells_json']) for x in gr];data=[]
   for i,cr in enumerate(cells):
    matches=[(j,c) for j,c in enumerate(cr[:4]) if c is not None and state(c)]
    if matches:data.append((i,matches[0][0],matches[0][1]))
   if not data:E.quarantine(path,1,{'page':page},'No confidently identifiable state/India data grid',affected=0,grain='table',meta=meta);continue
   first=data[0][0];hdr=source_headers(cells[:first]);title=catalog.get(path.replace('corrected_raw_tables/','raw_tables_csv/'),'')+' '+ ' '.join(text(c) for row in cells[:first] for c in row if c)
   defaultindicator={'dropout':'dropout_rate','retention':'retention_rate','transition':'transition_rate','ptr':'pupil_teacher_ratio'}.get(fam,'')
   unit={'dropout':'percent','retention':'percent','transition':'percent','ptr':'ratio'}.get(fam,'')
   ff=fam if fam!='rural_urban' else 'rural_urban'
   if fam=='management':
    ff='enrolment' if re.search('enrol',title,re.I) else 'management'
   active=set(j for i,si,st in data for j,c in enumerate(cells[i]) if j>si and c is not None and text(c)!='')
   gh=geometry_headers(gr,first,active)
   tails=[re.split(r'\s*[–—]\s*|\s-\s',text(c))[-1] for row in cells[:first] for c in row if c and re.search(r'[–—]| - ',text(c))]
   known=[t for t in tails if management(t)!='Unspecified']
   defaultmg=known[0] if known and len(set(known))==1 else 'All Managements'
   for i,si,st in data:
    cr=cells[i]
    for j in sorted(active):
     if j>=len(cr) or cr[j] is None:continue
     h=gh.get(j,header_label(hdr,j));raw=cr[j];stage=stage_from(h);g=gender_from(h);mg=mg_from(h,defaultmg)
     if fam=='management':
      gm=re.search(r'\((Girls|Boys|Overall)\)',title,re.I);g=gm[1] if gm else (g if g in ['Boys','Girls'] and re.search('enrol',title,re.I) else '')
     if fam=='infrastructure':g=''
     loc='Rural' if re.search(r'\brural\b',h,re.I) and not re.search(r'\burban\b',h,re.I) else 'Urban' if re.search(r'\burban\b',h,re.I) and not re.search(r'\brural\b',h,re.I) else ''
     u=unit;ind=defaultindicator
     if not u:
      if re.search(r'percentage|percent|\(\s*%\s*\)|%',h,re.I):u='percent'
      elif 'per school' in h.lower():u='per school ratio'
      elif re.search(r'number of books',h,re.I):u='books'
      elif re.search(r'number of classrooms',h,re.I):u='classrooms'
      elif re.search(r'number of buildings',h,re.I):u='buildings'
      elif ff=='enrolment' or re.search('enrol|students|pupils',title,re.I):u='students'
      elif re.search('teacher',title,re.I):u='teachers'
      elif re.search('schools|school',title+' '+h,re.I):u='schools'
      ind=('percentage' if u=='percent' else 'enrolment_count' if u=='students' else 'teacher_count' if u=='teachers' else 'school_count')+' :: '+h
     if fam in ['dropout','retention','transition'] and not stage:
      E.quarantine(path,gr[i]['grid_row'],{'column':j,'header':h,'value':raw},'Unresolved source education-stage header',meta=meta);continue
     # Multiple unlabelled gender columns cannot be silently assigned Boys/Girls/Total.
     if fam in ['dropout','retention','transition'] and not g:
      same=[k for k in active if stage_from(gh.get(k,header_label(hdr,k)))==stage]
      if len(same)>1:E.quarantine(path,gr[i]['grid_row'],{'column':j,'header':h,'value':raw},'Multiple stage columns but missing printed gender labels; no positional gender inference',meta=meta);continue
     m=dict(meta,pdf_page=page,printed_page=gr[i]['printed_page_as_catalogued'],limitations='Printed table title: '+catalog.get(path.replace('corrected_raw_tables/','raw_tables_csv/'),''))
     E.emit(ff,path,gr[i]['grid_row'],f'grid{gi}:column{j+1} '+h,raw,st,meta['academic_year_as_source'],stage,g,('Overall' if ff in ['dropout','retention','transition','enrolment'] else ''),mg,loc,u,ind,m,edition=ed,note='Printed cumulative class range preserved for retention' if fam=='retention' else '')

def parse_api(E):
 A=E.a;inv=A.rows('public_api_table_inventory_v8.csv');mglabels={};loclabels={};currentcodes={r['udiseStateCode'] for r in A.js('evidence/v8/states.body')['data']}
 for it in inv:
  if it['family']=='school_counts_and_facilities':
   for r in A.rows(it['dataset_id']):
    mglabels[r['schManagementCode']]=r['schManagementDesc'];loclabels[r['schLocationCode']]=r['schLocationDesc']
 E.api_code_evidence={'management_labels':mglabels,'location_labels':loclabels,'caste0_basis':'Original public frontend filters casteId==0 for aggregate enrolment/class tables. Other caste codes not inferred from teacher codebook.'}
 sourcechecks=[]
 for it in inv:
  path=it['dataset_id'];fam=it['family'];rr=A.rows(path);orig=A.js(it['original_file'])['data']
  matches=len(rr)==len(orig) and all(all(str(v) if v is not None else '' for v in []) for _ in [])
  diff=0
  for a,b in zip(rr,orig):
   for k,v in a.items():
    z=b.get(k);z='' if z is None else json.dumps(z,ensure_ascii=False) if isinstance(z,(dict,list)) else str(z)
    if v!=z:diff+=1
  sourcechecks.append({'capture_path':path,'source_rows':len(orig),'capture_rows':len(rr),'different_cells':diff,'result':'PASS' if matches and diff==0 else 'FAIL'})
  if not matches or diff:E.select(path,'Quarantined','Native source-response equality failed');E.quarantine(path,0,{'capture':path},'Native JSON source/capture mismatch',affected=0,grain='table',meta=it);continue
  if fam not in ['enrolment','repeaters','PTR','school_counts_and_facilities']:
   E.select(path,'Quarantined','Unresolved management/stage semantics of outcome/flow/GER records; not relabelled Government or substituted for requested rates')
   for ri,r in enumerate(rr,2):E.quarantine(path,ri,r,'API outcome/flow/GER indicator stage/management definition not resolved; not admitted as verified outcome',affected=sum('Rate' in k for k in r),grain='source_row',meta=it)
   continue
  E.select(path,'Selected with field-level quarantine','Original JSON equality independently rechecked. Native fields not silently relabelled across structures.')
  for ri,r in enumerate(rr,2):
   code=r.get('schMgmtCenterId',r.get('schManagementCode',r.get('managementCode','')));mg=r.get('schMgmtCenterIdDesc',r.get('schManagementDesc',mglabels.get(code,'')))
   if code in ['1','2','3','6'] and r.get('regionCode','') in currentcodes:
    for sf in (['school_counts','facilities'] if fam=='school_counts_and_facilities' else ['PTR' if fam=='PTR' else fam]):E.support_presence.add((r['regionCode'],it['academic_year'],sf))
   st=r.get('regionName','');loc=r.get('schLocURDesc',r.get('schLocationDesc',loclabels.get(r.get('locationCode',''),'')))
   category=r.get('schCategoryIdDesc',r.get('schCategoryDesc',''));schooltype=r.get('schTypeDesc','');pop=r.get('casteId',r.get('itemId',''))
   if fam in ['enrolment','repeaters']:
    measures=[k for k in r if k.startswith(('totEnr','class','prePry'))]
    if pop not in ['0','1','2','3','4']:E.quarantine(path,ri,r,('Source religion/population group is not a caste category; kept outside comparable social-category datasets' if pop in ['5','6','7','8','9','10'] else 'Source population code is unresolved; no student-category guess'),affected=len(measures),grain='source_row',meta=it);continue
    accepted=[k for k in measures if k.startswith('totEnr') or re.fullmatch(r'class(?:[1-9]|1[0-2])(?:B|G|Tot)',k) or re.fullmatch(r'prePry[123][BG]',k)]
    excluded={k:r[k] for k in measures if k not in accepted}
    if excluded:E.quarantine(path,ri,excluded,'Native Trans field meaning not independently defined; not guessed as a transfer or gender category',affected=len(excluded),grain='source_row_field_group',meta=it)
    family='enrolment';unit='students'
   elif fam=='PTR':accepted=[k for k in r if k.startswith('ptr')];family='ptr';unit='ratio'
   else:accepted=[k for k in r if k.startswith('totSch') and k not in ['totSchBuilding','totSchClassroom']];family='infrastructure';unit='schools'
   if fam=='school_counts_and_facilities':
    excluded={k:r[k] for k in ['totSchBuilding','totSchClassroom'] if k in r}
    if excluded:E.quarantine(path,ri,excluded,'Native building/classroom unit definition not established: school counts vs room/building counts must not be inferred',affected=len(excluded),grain='source_row_field_group',meta=it)
   dims={k:v for k,v in r.items() if k not in accepted and not k.startswith(('totEnr','class','prePry','ptr','totSch'))};dims['regionName']=state(st);pkey=(fam,json.dumps(dims,sort_keys=True),it['academic_year']);values=json.dumps({k:r[k] for k in accepted},sort_keys=True)
   prior=E.parents.setdefault(pkey,{})
   emitfields=[];ndup=0
   for k in accepted:
    v=number(r[k])[0];sig=(k,v,number(r[k])[1].strip())
    if sig in prior:
     old=prior[sig];ndup+=1
     E.logs['duplicate_records_log'].append({'family':family,'observation_id':'Native source field duplicate','kept_source_id':old[0],'kept_source_row':old[1],'duplicate_source_id':E.sid(path,it),'duplicate_source_row':ri,'duplicate_source_column':k,'removed_value_cells':1,'reason':'Complete native dimensions and converted value identical; source provenance preserved'})
    else:prior[sig]=(E.sid(path,it),ri);emitfields.append(k)
   if ndup:E.stats['duplicates_removed']+=ndup;E.stats['candidate_cells']+=ndup;E.stats['input_'+family]+=ndup;E.source_stats[E.sid(path,it)]['input_value_cells']+=ndup;E.source_stats[E.sid(path,it)]['duplicates_removed']+=ndup
   accepted=emitfields
   for k in accepted:
    stage='';g='';ind=k;note='Native stage fields are not crosswalked to Primary/NEP; source class/population codes retained'
    if fam in ['enrolment','repeaters']:
     stage='Overall' if k in ['totEnr','totEnrB','totEnrG'] else 'Class-'+re.search(r'class(\d+)',k)[1] if k.startswith('class') else re.sub(r'(?:B|G)$','',k);g='Boys' if k.endswith('B') else 'Girls' if k.endswith('G') else 'Total';ind='enrolment_count' if fam=='enrolment' else 'repeater_count'
    elif fam=='PTR':
     stage='all_school_levels' if k=='ptrTotal' else k;note='Native PTR field stage left uncrosswalked: current frontend uses NEP terminology; not mapped to Primary. Source zeros retained; no assumption zero means missing.';g=''
    m=it.copy();E.emit(family,path,ri,k,r[k],st,it['academic_year'],stage,g,{'0':'Overall','1':'General','2':'SC','3':'ST','4':'OBC'}.get(pop,'') if fam in ['enrolment','repeaters'] else '',mg,loc,unit,ind,m,edition='unknown',method='Unspecified methodology',note=note,pop=pop,schoolcat=category,schooltype=schooltype)
 write_csv(E.root/'api_source_equality_checks.csv',sourcechecks)
 (E.root/'api_code_evidence.json').write_text(json.dumps(E.api_code_evidence,indent=2))

def parse_kerala(E):
 A=E.a
 for it in A.rows('kerala_table_inventory_v8.csv'):
  if it['family']!='social_category_dropout':continue
  path=it['dataset_id'];yy=it['report_year'];cat='SC' if '_SC_' in path else 'ST';rr=A.grid(path)
  if yy in ['2024','2025']:
   corrected=next((x for x in A.rows('kerala_corrected_inventory_v8.csv') if x['pdf_page']==it['pdf_page'] and x['dataset_id'].endswith('grid_1_orientation_corrected.csv') and f'ER{yy}_' in x['dataset_id']),None)
   if corrected:path=corrected['dataset_id'];rr=A.grid(path)
  E.select(path,'Selected','Government and other management blocks printed explicitly; orientation-corrected source used where present',it['dataset_id'])
  for ri,row in enumerate(rr,1):
   if len(row)==14 and row[0].strip().isdigit():district=text(row[1]);vals=row[2:]
   elif len(row)==14 and any(text(c)=='Total' for c in row[:2]):district='';vals=row[2:]
   elif len(row)==13 and text(row[0])=='Total':district='';vals=row[1:]
   else:continue
   if len(vals)!=12:E.quarantine(path,ri,row,'Kerala source row does not contain four original management blocks of three fields',affected=len(vals),grain='source_row',meta=it);continue
   for bi,mg in enumerate(['Govt. School','Private Aided School','Private Un-Aided School','Total']):
    for off,(head,ind,u,fam) in enumerate([('Enrolment','enrolment_count','students','enrolment'),('Drop out','dropout_count','students','dropout'),('%Drop out','dropout_rate','percent','dropout')]):
     E.emit(fam,path,ri,f'{mg} | {head}',vals[bi*3+off],'Kerala',it['academic_year'],'','',cat,mg,'',u,ind,it,district=district,method='Kerala Economic Review school statistics; source-specific',note='District/source Kerala Total; title Stagewise does not supply stage or gender columns. Source editions conflict for2019-20; no edition arbitrarily preferred.',provisional='Source provisional note retained; see original table' if cat=='ST' else '',source_edition=yy)

def parse_v9_outcomes(E):
 A=E.a;inv=A.rows('new_table_inventory_v9.csv')
 path='corrected_raw_tables_v9/LS2444_AnnexureIII_full_source_corrected.csv';it=next(x for x in inv if x['dataset_id']==path);rr=A.grid(path);E.select(path,'Selected','Full507source-cell checks and separately documented footnote corrections; subsets excluded as duplicates')
 for ri,row in enumerate(rr[3:],4):
  for bi,mg in enumerate(['Government Schools','Private Schools']):
   for li,stage in enumerate(['Primary(1 to 5)','Secondary(9 to 10)']):
    for yi,yr in enumerate(['2018-19','2019-20','2020-21']):
     j=1+bi*6+li*3+yi
     # Private Schools does not establish aided/unaided split; preserve as unspecified comparison, not Government.
     if mg=='Private Schools':
      E.quarantine(path,ri,{'state':row[0],'column':j,'raw_value':row[j],'management':mg},'Private Schools source does not distinguish aided/unaided; requested broad management crosswalk unavailable',meta=it);continue
     E.emit('dropout',path,ri,f'{mg} | {stage} | {yr}',row[j],row[0],yr,stage,'','','Government Schools','', 'percent','dropout_rate',it,method='UDISE source in Lok Sabha Q2444; school-wise period',note='Original # includesLadakh for2018-19; @ includesDamanandDiu for2020-21. Historical units not aggregated. No gender/social split.',source_edition='2022')
 path='raw_tables_v9/TN_CAG2022_Table2_1_source.csv';it=next(x for x in inv if x['dataset_id']==path);rr=A.grid(path);E.select(path,'Selected','Full source-cell comparison; retention definition explicitly kept distinct')
 for ri,row in enumerate(rr,1):
  if not row or not ('government schools' in text(row[0]).lower() or 'private' in row[0].lower() or 'overall' in row[0].lower()):continue
  mg='Government schools' if 'government schools' in text(row[0]).lower() else 'All Managements' if 'overall' in row[0].lower() else ''
  for j,raw in enumerate(row[1:],1):
   yr=rr[0][j] if j<len(rr[0]) else ''
   E.emit('retention',path,ri,f'{row[0]} | {yr}',raw,'Tamil Nadu',yr,'Secondary level','','',mg,'','percent','retention_grade9_to_grade10',it,method='CAG Tamil Nadu: current grade10 enrolment divided by previous grade9 enrolment',note='Not UDISE cumulative class1-to10 retention.2020-21automatic-passCOVIDcaveat.',source_edition='2022')

def parse_wide_originals(E):
 A=E.a
 for path in A.paths('raw_tables_csv/parliament/dropout/')+A.paths('raw_tables_csv/parliament/management/')+A.paths('raw_tables_csv/social_category/'):
  rr=A.rows(path)
  if not rr:continue
  if 'PIB' in path:E.select(path,'Quarantined','Incomplete source layout and source-to-capture verification');E.quarantine(path,0,{'capture':path},'Partial HTML/positional table, not confidently reconstructed',affected=0,grain='table',meta=rr[0]);continue
  E.select(path,'Selected','Original structured source table; preserve source-specific stages and categories')
  for ri,r in enumerate(rr,2):
   st=next((v for k,v in r.items() if (k in ['India/State/UT','India/ State /UT','State/UT','State/UT_as_source','geography_as_source'] or 'State/UT' in k) and state(v)),None)
   if not st:E.quarantine(path,ri,r,'Structured source row lacks confidently identifiable state label',affected=0,grain='source_row',meta=r);continue
   cat=r.get('Social Category','SC' if '_SC_' in path else 'ST' if '_ST_' in path else '')
   for col,raw in r.items():
    if col.startswith(('source_','academic_','pdf_','printed_','table_','geography_')) or raw==st or col=='Social Category':continue
    if 'State' in col or col in ['India/ State /UT','India/State/UT']:continue
    if not re.search(r'primary|secondary|drop|20\d\d',col,re.I):continue
    y=year(col) or year(r.get('academic_year_as_source','')) or (re.search(r'20\d\d[-–](?:20)?\d\d',col)[0] if re.search(r'20\d\d[-–](?:20)?\d\d',col) else '')
    fam='management' if '/management/' in path else 'dropout';mg='Government Schools' if 'Government_Schools' in path else 'Private Unaided' if 'Private_Unaided' in path else 'All Managements';stage=stage_from(col)
    if not stage and fam=='dropout':stage=col
    gg=next((g for g in ['Girls','Boys','Overall','Total'] if re.search(r'\b'+g+r'\b',col,re.I)),'')
    mm=dict(r,table_number=r.get('table_or_section_as_source',r.get('table_title_as_source','')),pdf_page=r.get('pdf_page_number',''),printed_page=r.get('printed_page_number_as_source',r.get('printed_page_number','')))
    E.emit(fam,path,ri,col,raw,st,y,stage,gg,cat,mg,'','schools' if fam=='management' else 'percent','school_count' if fam=='management' else 'dropout_rate',mm,method='Unspecified methodology',note='Source-specific class range retained; no unweighted gender/category calculation')
 # Q1131 original PDF grids: V9 full comparison verified, no gender labels on these tables.
 for path in A.paths('raw_tables_v7/local_original/Q1131_'):
  rows=A.rows(path);meta=rows[0];cr=[json.loads(r['cells_as_source_json']) for r in rows];first=next((i for i,r in enumerate(cr) if r and state(r[0])),None)
  if first is None:continue
  h=source_headers(cr[:first]);page=meta['pdf_page'];cat='SC' if page=='3' else 'ST' if page=='4' else 'Overall';E.select(path,'Selected','V9 full row/cell comparison passed')
  for i,r in enumerate(cr[first:],first):
   if not r or not state(r[0]):continue
   for j,v in enumerate(r[1:],1):
    if v is None:continue
    head=header_label(h,j);ym=re.search(r'20\d\d[-–]\d\d',head);yr=ym[0] if ym else '2024-25' if page in ['3','4'] else ''
    E.emit('dropout',path,i+1,head,v,r[0],yr,stage_from(head),'',cat,'All Managements','','percent','dropout_rate',meta,method='Student-wise' if year(yr)>='2022-23' else 'School-wise',note='Q1131 source has no gender split in these annexures')

def parse_mpi(E):
 A=E.a
 for path in A.paths('raw_tables_csv/poverty/'):
  rr=A.rows(path)
  if not rr:continue
  if 'Baseline' in path:
   E.select(path,'Quarantined','Original dashboard summary layout not numerically reconstructed; revised NFHS4 observations kept separately')
   for i,r in enumerate(rr,2):E.quarantine(path,i,r,'Positioned narrative/dashboard capture cannot establish state-cell correspondence',affected=0,grain='source_line',meta=r)
   continue
  E.select(path,'Selected','Original structured survey-round table; no academic year assigned')
  if 'RBI_Table10' in path:
   for i,r in enumerate(rr,2):
    vals=[r.get(f'html_cell_{k}_as_source','') for k in range(1,8)]
    if not state(vals[0]):continue
    for j,v in enumerate(vals[1:],1):
     ind=['headcount_ratio','intensity','mpi'][(j-1)%3];period='2015-16' if j<=3 else '2019-21';m=dict(r,table_number='Table10',printed_page='Native HTML table; not paginated')
     E.emit('mpi_state',path,i,f'NFHS-{4 if j<=3 else 5} | {ind}',v,vals[0],'','','','','','','index' if ind=='mpi' else 'percent',ind,m,ref=period,method='National MPI survey-round observation, RBI table10',note='NFHS survey observation, not annual poverty; no academic-year alignment',source_edition='2025')
  else:
   for i,r in enumerate(rr,2):
    st=r.get('State/UT_as_source','');loc=r.get('population_label_as_source','');loc=loc if loc in ['Rural','Urban'] else ''
    for col,v in r.items():
     if not any(col.startswith(t) for t in ['Headcount Ratio','Intensity','MPI']):continue
     ind='headcount_ratio' if col.startswith('Headcount') else 'intensity' if col.startswith('Intensity') else 'mpi';change='Change' in col;period='2015-16' if '2015-16' in col else '2019-21' if '2019-21' in col else 'NFHS4-to-NFHS5 change'
     if change:
      E.quarantine(path,i,{'column':col,'raw_value':v},'Published change column retained as context; not an MPI level observation and not an annual change estimate',meta=r);continue
     m=dict(r,table_number=r.get('table_number_as_source',''),printed_page=r.get('printed_page_number',''),pdf_page=r.get('pdf_page_number',''))
     E.emit('mpi_state',path,i,col,v,st,'','','','','',loc,'index' if ind=='mpi' else 'percent',ind,m,ref=period,method='NITI National MPI revised2023 survey-round observation',note='Survey period, not academic year. RevisedNFHS4 baseline is not interchangeable with2021edition.',source_edition='2023')

def register_unselected(E):
 A=E.a;selected={x['capture_path'] for x in E.selection}
 # Every physical capture gets an explicit disposition; obsolete versions never silently enter outputs.
 prefixes=['raw_tables_csv/','corrected_raw_tables/','raw_tables_v7/','raw_tables_v8/','corrected_raw_tables_v8/','raw_tables_v9/','corrected_raw_tables_v9/','raw_long/']
 for path in sorted(p for p in A.names if p.endswith('.csv') and any(p.startswith(x) for x in prefixes)):
  if path in selected:continue
  if path.startswith('raw_long/'):decision='Not used';reason='Historical raw-long predates corrected captures; rebuilt from selected source tables'
  elif path.startswith('raw_tables_csv/udise/'):decision='Replaced';reason='Latest corrected ruled-grid source capture selected'
  elif '/udise_government_support_blocks/' in path or '/kerala_government_columns/' in path:decision='Duplicate view not used';reason='Parent source table selected and management filter applied after cleaning'
  elif path.startswith('raw_tables_v9/') or path.startswith('corrected_raw_tables_v9/'):decision='Duplicate view not used';reason='Full corrected V9 source table selected; subset/grid alternative not additional observations'
  elif '/kerala/' in path:decision='Replaced or quarantined';reason='Social outcomes use latest supported parent/orientation version; teacher layout not confidently parsed'
  else:decision='Quarantined';reason='Partial/unresolved source layout, coded table semantics or unsupported parser; no guessing'
  E.select(path,decision,reason)
  if decision in ['Quarantined','Replaced or quarantined']:
   rr=A.rows(path)
   for i,r in enumerate(rr,2):E.quarantine(path,i,r,reason,affected=0,grain='unparsed_source_row',meta=r if 'source_url' in r else None)

def parse_mospi(E):
 A=E.a
 for it in A.rows('mospi_table_inventory_v8.csv'):
  path=it['dataset_id'];pn=int(it['pdf_page']);rr=A.rows(path);heads=A.txt('verification_v8/'+Path(path).name+'.headers.txt');E.select(path,'Selected','Verified structured survey table; original companion headers identify source columns; no academic-year assignment')
  for ri,r in enumerate(rr,2):
   st=r.get('State/UT','')
   for j,(col,raw) in enumerate(list(r.items())[1:]):
    if pn<=48:mg=['Government','Private aided','Private unaided (recognised)','Others'][pn-45];loc=['Rural','Urban','Rural+Urban'][j//3];stage='School education overall'
    else:mg=['Government','Private aided','Private unaided (recognised)','Others'][j//3];loc='Rural' if pn<54 else 'Urban' if pn<59 else 'Rural+Urban';stage=['pre-primary','primary','upper primary','secondary','higher secondary'][(pn-49)%5]
    g=['Male','Female','Person'][j%3];m=dict(it,source_edition='2025')
    E.emit('enrolment',path,ri,f'{mg} | {loc} | {stage} | {g}',raw,st,'April-June2025',stage,g,'',mg,loc,'percent','survey_enrolment_distribution',m,method='Household survey: NSS CMS Education2025',note='Distribution share, not administrative enrolment count or outcome rate. Source sampling/RSE cautions apply. Pre-primary includesAnganwadi.',ref='April-June2025',coverage='Survey quarter only; no academic-year assignment',provisional='Not identified as provisional',source_edition='2025')

def verify_transition_exceptions(E):
 """Confirm every >100 transition value against its exact original PDF cell."""
 import pypdfium2 as pdfium
 A=E.a;checks=[];cache=E.root.parent.parent/'work/phase2/pdf_cache';cache.mkdir(parents=True,exist_ok=True);docs={}
 for path in A.paths('corrected_raw_tables/udise/Transition/'):
  rs=A.rows(path);groups=collections.defaultdict(list)
  for r in rs:groups[(r['pdf_page_1_based'],r['grid_index'])].append(r)
  for (pn,gi),gr in groups.items():
   cells=[json.loads(r['source_cells_json']) for r in gr];data=[(i,j,c) for i,cr in enumerate(cells) for j,c in enumerate(cr[:4]) if c is not None and state(c)]
   if not data:continue
   active={j for i,si,st in data for j,c in enumerate(cells[i]) if j>si and c is not None and text(c)};gh=geometry_headers(gr,data[0][0],active)
   for i,si,st in data:
    for j in active:
     raw=cells[i][j]
     if raw is None:continue
     val=number(raw)[0]
     if not val or Decimal(val)<=100:continue
     fn=gr[i]['source_filename'];orig=next(n for n in A.names if n.startswith('original_files/') and Path(n).name==fn)
     if orig not in docs:
      f=cache/fn
      if not f.exists():f.write_bytes(A.raw(orig))
      docs[orig]=pdfium.PdfDocument(f)
     pg=docs[orig][int(pn)-1];tp=pg.get_textpage();h=pg.get_height();l,t,r,b=json.loads(gr[i]['source_cell_bboxes_json'])[j];src=tp.get_text_bounded(l+.12,h-b+.12,r-.12,h-t-.12);ok=number(src)[0]==val;tp.close();pg.close();col=f'grid{gi}:column{j+1} '+gh[j]
     if ok:E.transition_exceptions.add((path,gr[i]['grid_row'],col,val))
     checks.append({'capture_path':path,'pdf_page':pn,'source_row':gr[i]['grid_row'],'column':j+1,'raw_value':raw,'independent_original_cell':src,'source_confirmed':ok,'action':'Retain unchanged with range-exception flag; not a 0-100 bounded probability' if ok else 'Quarantine pending source resolution'})
 for d in docs.values():d.close()
 write_csv(E.root/'source_confirmed_range_exceptions.csv',checks)
