#!/usr/bin/env python3
"""Package ordinary cleaned CSVs from disk-efficient gzip intermediates."""
from pathlib import Path
import zipfile,gzip,hashlib,csv,io,json,shutil,collections,sys,re
R=Path(__file__).resolve().parents[1];OUT=R.parent;L=OUT/'phase2_lightweight_audit'

def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def write(path,rr):
 with path.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rr for k in r)));w.writeheader();w.writerows(rr)
def main():
 metrics=json.loads((R/'phase2_metrics.json').read_text());qa=list(csv.DictReader((R/'dataset_qa_checks.csv').open()));assert all(r['status']=='PASS' for r in qa),'Dataset QA must pass before delivery'
 spots=list(csv.DictReader((R/'source_spot_checks.csv').open()));assert not any(r['result']=='FAIL' for r in spots),'Unresolved actual source-value discrepancies block delivery'
 # Ambiguous/unavailable spot checks are disclosed, not silently promoted to passes.
 samplecache=R.parent.parent/'work/phase2/audit_samples';samplecache.mkdir(parents=True,exist_ok=True)
 manifest=[];master=OUT/'phase2_cleaned_data.zip';allfiles=[]
 for p in sorted(R.rglob('*')):
  if not p.is_file() or '__pycache__' in p.parts or p.suffix in ['.pyc','.pid'] or p.name.startswith('.') or p.name in ['file_manifest.csv','audit_file_manifest.csv']:continue
  if p.suffix=='.gz' and p.name.endswith('.csv.gz'):name=str(p.relative_to(R))[:-3]
  else:name=str(p.relative_to(R))
  allfiles.append((name,p))
 assert len({n for n,p in allfiles})==len(allfiles),'Stale duplicate export paths'
 with zipfile.ZipFile(master,'w',zipfile.ZIP_DEFLATED,compresslevel=4,allowZip64=True) as z:
  for name,p in allfiles:
   h=hashlib.sha256();n=0;sample_rows=[];sample_keys=set();last_chunk=b'';fields=None;op=gzip.open if p.name.endswith('.csv.gz') else open
   with op(p,'rb') as f,z.open(R.name+'/'+name,'w',force_zip64=True) as target:
    for b in iter(lambda:f.read(1024*1024),b''):
     if name.endswith('.csv'):
      if fields is None:fields=next(csv.reader(io.StringIO(b.split(b'\n',1)[0].decode('utf-8-sig'))))
      if n%(128*1024*1024)==0:
       starts=[m.start() for m in re.finditer(rb'(?m)^O[a-f0-9]{20},',b)]
       for a,c in list(zip(starts,starts[1:]))[:10]:
        try:rr=next(csv.reader(io.StringIO(b[a:c].decode('utf-8'))))
        except (UnicodeDecodeError,csv.Error):continue
        if len(rr)==len(fields) and rr[0] not in sample_keys:sample_rows.append(dict(zip(fields,rr)));sample_keys.add(rr[0])
      last_chunk=b
     target.write(b);h.update(b);n+=len(b)
   if name.endswith('.csv') and n>20_000_000 and fields:
    starts=[m.start() for m in re.finditer(rb'(?m)^O[a-f0-9]{20},',last_chunk)]
    for a,c in list(zip(starts,starts[1:]))[:10]:
     try:rr=next(csv.reader(io.StringIO(last_chunk[a:c].decode('utf-8'))))
     except (UnicodeDecodeError,csv.Error):continue
     if len(rr)==len(fields) and rr[0] not in sample_keys:sample_rows.append(dict(zip(fields,rr)));sample_keys.add(rr[0])
    if sample_rows:write(samplecache/('SAMPLE_'+Path(name).name),sample_rows)
   manifest.append({'path':name,'bytes':n,'sha256':h.hexdigest()})
   if name.endswith('_clean.csv'):print('Packaged',name,n,flush=True)
  write(R/'file_manifest.csv',manifest);z.write(R/'file_manifest.csv',R.name+'/file_manifest.csv')
 with zipfile.ZipFile(master) as z:assert z.testzip() is None;master_n=len(z.infolist())
 if L.exists():shutil.rmtree(L)
 L.mkdir()
 omitted=[]
 for name,p in allfiles:
  info=next(x for x in manifest if x['path']==name);size=info['bytes'];dest=L/name;dest.parent.mkdir(exist_ok=True,parents=True)
  if name.endswith('.csv') and size>20_000_000:
   cached=samplecache/('SAMPLE_'+Path(name).name)
   if cached.exists() and name!='quarantined_records.csv':
    sampled=dest.with_name('SAMPLE_'+dest.name);shutil.copyfile(cached,sampled);omitted.append({'master_path':name,'uncompressed_bytes':size,'sha256':info['sha256'],'included_audit_sample':str(sampled.relative_to(L)),'sample_scope':'Actual cleaned CSV rows from1MiB windows every128MiB plus final chunk; up to10complete rows/window. Covers the file across its source order; not full coverage.'});continue
   op=gzip.open if p.name.endswith('.csv.gz') else open
   with op(p,'rt',newline='') as f:
    reader=csv.DictReader(f);rows=[]
    # Deterministic representative rows across source IDs/reasons and source dimensions.
    if name=='quarantined_records.csv':
     per=collections.Counter()
     for r in reader:
      k=r['reason']
      if per[k]<15:rows.append(r);per[k]+=1
     label='Up to15 source-row groups per quarantine reason; not the full register'
    else:
     for i,r in enumerate(reader):
      if i<1000:rows.append(r)
      else:break
     label='First1000 rows only; deterministic audit sample, not full coverage'
   sampled=dest.with_name('SAMPLE_'+dest.name)
   if rows:write(sampled,rows)
   else:sampled.write_text(','.join(reader.fieldnames or [])+'\n')
   omitted.append({'master_path':name,'uncompressed_bytes':size,'sha256':info['sha256'],'included_audit_sample':str(sampled.relative_to(L)),'sample_scope':label})
  elif size<=20_000_000 or not name.endswith('.csv'):
   if p.name.endswith('.csv.gz'):
    with gzip.open(p,'rb') as f,dest.open('wb') as g:shutil.copyfileobj(f,g)
   else:shutil.copyfile(p,dest)
  else:omitted.append({'master_path':name,'uncompressed_bytes':size,'sha256':info['sha256'],'included_audit_sample':'','sample_scope':'Omitted; see full master'})
 shutil.copyfile(R/'file_manifest.csv',L/'file_manifest.csv')
 if omitted:write(L/'sampled_or_omitted_files.csv',omitted)
 (L/'AUDIT_SCOPE.md').write_text('''# Phase2 lightweight audit scope

Start with phase2_completion_report.md andqa_report.md. All small cleaned CSVs, mappings, reports, source references and reproducible scripts are included. Large cleaned datasets/logs have explicitly named SAMPLE_files. sampled_or_omitted_files.csv records the exact full-master path, size, SHA-256 and sample scope. A sample is not the complete dataset.

The complete master contains ordinary CSV files, not gzip intermediates. file_manifest.csv covers every master file except itself. Source originals remain in the unchanged Version9 archive and are not duplicated. No integration, EDA, modelling or visualisation has been performed.
''')
 auditmanifest=[{'path':str(p.relative_to(L)),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(L.rglob('*')) if p.is_file()];write(L/'audit_file_manifest.csv',auditmanifest)
 light=OUT/'phase2_lightweight_audit.zip'
 with zipfile.ZipFile(light,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for p in sorted(L.rglob('*')):
   if p.is_file():z.write(p,L.name+'/'+str(p.relative_to(L)))
 with zipfile.ZipFile(light) as z:assert z.testzip() is None;light_n=len(z.infolist())
 assert light.stat().st_size<20_000_000
 receipt={'master':{'path':str(master.resolve()),'bytes':master.stat().st_size,'sha256':sha(master),'members':master_n},'audit':{'path':str(light.resolve()),'bytes':light.stat().st_size,'sha256':sha(light),'members':light_n},'uncompressed_master_bytes':sum(int(x['bytes']) for x in manifest),'every_zip_member_crc_checked':True,'input_v9_sha256':sha(OUT/'complete_data_collection_v9.zip') if (OUT/'complete_data_collection_v9.zip').exists() else json.loads((R/'input_validation_metrics.json').read_text())['archive_sha256'],'metrics':metrics,'phase3_started':False}
 (OUT/'phase2_delivery_receipt.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt,indent=2),flush=True)
if __name__=='__main__':main()
