from normalise import number,state,year,level,management

def run():
 assert number('0')[0]=='0' and number('-')[0]==''
 assert number('1,234')[0]=='1234' and number('12.3%')[0]=='12.3'
 assert number('0.0@')[0]=='0.0' and number('0.0@')[2]=='@'
 assert number('-*')[0]=='' and number('-*')[2]=='*'
 assert number('12 34')[3]=='conversion_failed'
 assert year('2023–2024')=='2023-24' and year('NFHS-5 (2019-21)')==''
 assert state('Orissa')=='Odisha' and state('Daman & Diu')=='Daman and Diu'
 assert state('Dadra & Nagar Haveli')!='Dadra and Nagar Haveli and Daman and Diu'
 assert management('Government Aided')!='Government'
 assert management('All Managements')!='Government'
 assert level('Preparatory','nep')[0]=='' and level('Primary (1 to 5)','existing')[0]=='Primary'
 assert level('Elementary (1 to 8)','existing','retention')[0]=='Elementary'
 assert level('Primary to Upper Primary (5 to 6)','existing','transition')[0]=='Primary to Upper Primary'
 return {'policy_checks':'PASS','checks':18,'covers':'Zero vs missing, numeric commas/percent/footnotes, multiline errors, survey periods, historical UTs, management scope, NEP stages and transition semantics'}
if __name__=='__main__':print(run())
