"""Extract already-collected definition evidence; no network access."""
from pathlib import Path
import re,hashlib,json,csv
import pypdfium2 as pdf
from pipeline import write_csv

def collect_evidence(A,R):
 evidence=R/'evidence';evidence.mkdir(exist_ok=True);s=A.txt('evidence/v8/dashboard_main.js');h=hashlib.sha256(A.raw('evidence/v8/dashboard_main.js')).hexdigest();clips=[]
 for label,term in [('student social codes','et={1:"General",2:"SC",3:"ST",4:"OBC"}'),('religion codes','tt={5:"Muslim",6:"Christian",7:"Sikh",8:"Buddhist",9:"PARSI",10:"Jain"}'),('aggregate code0','"0"==e.casteId'),('Preparatory versus Primary','headerNameKey:"Preparatory",children:'),('PTR Preparatory','headerName:"Preparatory",field:"ptrPry"')]:
  at=s.find(term);clips.append({'topic':label,'source_path':'evidence/v8/dashboard_main.js','source_sha256':h,'offset_0_based':at,'excerpt':s[max(0,at-120):at+len(term)+250] if at>=0 else 'Not found; no unsupported definition assertion'})
 (evidence/'official_frontend_definition_excerpts.json').write_text(json.dumps(clips,indent=2))
 write_csv(R/'student_population_code_mapping.csv',[{'original_code':c,'standardised_social_category':v,'population_type':'Social category' if c!='0' else 'All categories aggregate','source':'Official collected frontend, exact excerpts and hash in evidence/official_frontend_definition_excerpts.json'} for c,v in [('0','All Categories'),('1','General'),('2','SC'),('3','ST'),('4','OBC')]])
 cache=R.parent.parent/'work/phase2/pdf_cache';cache.mkdir(parents=True,exist_ok=True);notes=[]
 files=sorted(p for p in A.names if p.startswith('original_files/udise/') and p.lower().endswith('.pdf'))
 for original in files:
  p=cache/Path(original).name
  if not p.exists():p.write_bytes(A.raw(original))
  d=pdf.PdfDocument(p);found=0
  for pn in range(min(30,len(d))):
   page=d[pn];tp=page.get_textpage();t=tp.get_text_range();tp.close();page.close()
   for pattern in [r'student[- ]wise',r'school[- ]wise',r'existing structure',r'NEP structure',r'National Education Policy']:
    m=re.search(pattern,t,re.I)
    if m:notes.append({'original_file':original,'pdf_page':pn+1,'definition_topic':pattern,'source_excerpt':re.sub(r'\s+',' ',t[max(0,m.start()-150):m.end()+260])});found+=1
   if found>=6:break
  d.close()
 write_csv(evidence/'methodology_and_edition_source_evidence.csv',notes)
 metadata_checks(A,R)

def metadata_checks(A,R):
 import collections
 from normalise import state,text,number
 years={str(r['yearId']):r['yearDesc'] for r in A.js('evidence/v8/years.body')['data']};out=[]
 for it in A.rows('public_api_table_inventory_v8.csv'):
  ids=sorted({r.get('yearId','') for r in A.rows(it['dataset_id'])});labels=[years.get(k,'Unmapped') for k in ids];out.append({'capture_path':it['dataset_id'],'catalogued_academic_year':it['academic_year'],'response_year_ids':';'.join(ids),'master_year_labels':';'.join(labels),'result':'PASS' if labels==[it['academic_year']] else 'REVIEW'})
 write_csv(R/'api_year_filter_checks.csv',out)
 checks=[];issues=[]
 for p in A.paths('corrected_raw_tables/udise/'):
  groups=collections.defaultdict(list)
  for r in A.rows(p):groups[(r['pdf_page_1_based'],r['grid_index'])].append(r)
  for (pn,gi),rs in groups.items():
   first=next((i for i,r in enumerate(rs) if any(c is not None and state(c) for c in json.loads(r['source_cells_json'])[:4])),None)
   if first is None:continue
   known=unknown=0
   for r in rs[first:]:
    cells=json.loads(r['source_cells_json']);lab=next((c for c in cells[:4] if c and text(c) and not number(c)[0]),'')
    if any(c is not None and state(c) for c in cells[:4]):known+=1
    elif lab and any(number(c)[0] for c in cells[1:] if c is not None) and not text(lab).lower().startswith(('source','note')):issues.append({'capture_path':p,'pdf_page':pn,'grid_row':r['grid_row'],'label':lab,'raw_row':r['source_cells_json']});unknown+=1
   checks.append({'capture_path':p,'pdf_page':pn,'grid':gi,'recognised_state_or_india_rows':known,'unmapped_numeric_rows':unknown})
 write_csv(R/'source_row_coverage_checks.csv',checks);write_csv(R/'unmapped_source_rows.csv',issues,['capture_path','label'])
 assert all(r['result']=='PASS' for r in out)
 assert not issues
 print('Metadata QA',len(out),'API years and',len(checks),'source grids passed',flush=True)
