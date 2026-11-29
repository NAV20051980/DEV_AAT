"""Conservative, reversible scalar and category normalisation. No imputation."""
import re,unicodedata
from decimal import Decimal,InvalidOperation
from functools import lru_cache

@lru_cache(maxsize=100000)
def text(s):return re.sub(r'\s+',' ',str(s or '')).strip()
@lru_cache(maxsize=100000)
def key(s):return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKC',text(s)).lower().replace('&','and'))
STATES=['Andaman and Nicobar Islands','Andhra Pradesh','Arunachal Pradesh','Assam','Bihar','Chandigarh','Chhattisgarh','Dadra and Nagar Haveli and Daman and Diu','Delhi','Goa','Gujarat','Haryana','Himachal Pradesh','Jammu and Kashmir','Jharkhand','Karnataka','Kerala','Ladakh','Lakshadweep','Madhya Pradesh','Maharashtra','Manipur','Meghalaya','Mizoram','Nagaland','Odisha','Puducherry','Punjab','Rajasthan','Sikkim','Tamil Nadu','Telangana','Tripura','Uttar Pradesh','Uttarakhand','West Bengal','Dadra and Nagar Haveli','Daman and Diu','India']
ALIASES={key(s):s for s in STATES}
for names,target in [(['A & N Islands','A&N Islands','Andaman & Nicobar','A and N Islands'],'Andaman and Nicobar Islands'),(['Orissa'],'Odisha'),(['Uttaranchal'],'Uttarakhand'),(['NCT of Delhi','Delhi NCT','New Delhi','NCT Delhi'],'Delhi'),(['Pondicherry'],'Puducherry'),(['All India','All India/National','National','INDIA'],'India'),(['D & N Haveli','Dadra & Nagar Haveli'],'Dadra and Nagar Haveli'),(['Dadra & Nagar Haveli and Daman & Diu','DNH and DD','Daman and Diu and Dadra and Nagar Haveli','Daman & Diu and Dadra & Nagar Haveli'],'Dadra and Nagar Haveli and Daman and Diu'),(['Jammu & Kashmir','Jammu Kashmir'],'Jammu and Kashmir'),(['Chattisgarh'],'Chhattisgarh')]:
 for n in names:ALIASES[key(n)]=target

@lru_cache(maxsize=100000)
def state(s):return ALIASES.get(key(s),'')
@lru_cache(maxsize=100000)
def year(s):
 t=text(s).replace('–','-').replace('—','-').replace('_','-');m=re.fullmatch(r'(20\d{2})\s*-\s*(20\d{2}|\d{2})',t)
 if not m:return ''
 a=int(m[1]);b=int(m[2]);b=b if b>99 else 2000+b
 return f'{a}-{str(b)[-2:]}' if b==a+1 else ''

@lru_cache(maxsize=100000)
def number(raw):
 s=text(raw);norm=s.replace('−','-').replace('–','-');missing={'':'Missing','NA':'Unavailable','N/A':'Not applicable or unavailable; source does not distinguish','NOT AVAILABLE':'Unavailable','NOT REPORTED':'Not reported','NR':'Not reported','-':'Missing; source dash meaning unspecified','--':'Missing; source double dash meaning unspecified','*':'Missing or suppressed; source meaning unspecified','..':'Missing; source marker unspecified','...':'Missing; source marker unspecified'}
 if re.fullmatch(r'--?[#@*†‡]+',norm):return '', 'Missing: source dash with footnote; refer to original note', norm.lstrip('-'), 'missing_marker'
 if norm.upper() in missing:return '',missing[norm.upper()],'','missing_marker'
 marks='';m=re.fullmatch(r'([+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|[+-]?\.\d+)\s*%?\s*([#@*†‡]*)',norm)
 if not m:return '','', '', 'conversion_failed'
 n=m[1].replace(',','');marks=m[2]
 try:v=Decimal(n)
 except InvalidOperation:return '','','','conversion_failed'
 return format(v,'f'),' ',marks,'converted' if s!=format(v,'f') else 'unchanged'

@lru_cache(maxsize=100000)
def level(s,edition='unknown',family=''):
 t=text(s);l=t.lower();std='';note=''
 if not t:return '', 'Not reported'
 if ' to ' in l and family=='transition':
  for a,b in [('primary to upper primary','Primary to Upper Primary'),('upper primary to secondary','Upper Primary to Secondary'),('secondary to higher secondary','Secondary to Higher Secondary')]:
   if a in l:return b,'Source transition spans retained'
 if 'preparatory' in l or 'foundational' in l or re.search(r'\bmiddle\b',l):return '', 'NEP stage retained without existing-structure crosswalk'
 if 'pre-primary' in l or 'pre primary' in l or 'preprimary' in l:std='Pre-Primary'
 elif 'higher secondary' in l or 'higher sec.' in l:std='Higher Secondary'
 elif 'upper primary' in l or 'upper-primary' in l:std='Upper Primary'
 elif 'elementary' in l:std='Elementary'
 elif 'secondary' in l:std='Secondary'
 elif 'primary' in l:std='Primary'
 elif l in ['overall','all_school_levels','all school levels','all levels']:std='Overall'
 elif re.fullmatch(r'class[- ]?\d+',l):std='Class '+re.search(r'\d+',l)[0]
 return std, 'Original class span and edition retained; no cross-edition equivalence asserted' if std else 'No defensible crosswalk established'

@lru_cache(maxsize=100000)
def management(s):
 t=text(s);l=t.lower().replace('.','')
 if not t:return 'Unspecified'
 if any(w in l for w in ['all management','all types of management']) or l in ['overall','total','all']:return 'All Managements'
 if ('aided' in l and 'unaided' not in l and 'un-aided' not in l):return 'Government Aided'
 if any(w in l for w in ['private unaided','private un-aided','pvt unaided','pvt un-aided','private unaided recognized']):return 'Private Unaided'
 if any(w in l for w in ['government','govt','department of education','tribal welfare','social welfare','local body','kendriya vidyalaya','jawahar navodaya','railway school','ministry of labour','sainik school','central tibetan']):return 'Government'
 if l in ['others','other'] or any(w in l for w in ['madarsa','madrasa','unrecognized']):return 'Other'
 return 'Unspecified'

@lru_cache(maxsize=100000)
def gender(s):
 l=text(s).lower()
 return {'boys':'Boys','male':'Boys','girls':'Girls','female':'Girls','total':'Total','overall':'Total','all':'Total','person':'Total','persons':'Total','other':'Other','transgender':'Other'}.get(l,'Not specified')
@lru_cache(maxsize=100000)
def social(s):
 l=key(s)
 return {'sc':'SC','scheduledcaste':'SC','scheduledcastes':'SC','st':'ST','scheduledtribe':'ST','scheduledtribes':'ST','obc':'OBC','otherbackwardclasses':'OBC','general':'General','overall':'All Categories','all':'All Categories','allcategories':'All Categories','other':'Other'}.get(l,'Not specified')
