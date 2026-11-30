import sys, os
from pathlib import Path
from streamlit.testing.v1 import AppTest
root=Path(sys.argv[1])
sys.path.insert(0,str(root))
os.chdir(root)
# The original landing page was an Overview alias. Re-run its matrix against
# the Overview compatibility entry after moving the route behind navigation.
pages=['pages/1_Overview.py',*sorted(str(p) for p in Path('pages').glob('*.py'))]
results=[]
def description(at):
    return {'titles':[x.value for x in at.title], 'headers':[x.value for x in at.header], 'metrics':[(x.label,x.value) for x in at.metric], 'charts':len(at.get('plotly_chart')), 'tables':len(at.dataframe), 'downloads':len(at.get('download_button')), 'exceptions':[x.message for x in at.exception], 'errors':[x.value for x in at.error]}
def check(at,name):
    at.run()
    d=description(at)
    results.append((name,d))
    print(name,d,flush=True)
def widget(at,kind,label):
    return next((x for x in getattr(at,kind) if x.label==label),None)
for page in pages:
    try:
        at=AppTest.from_file(str(root/page),default_timeout=60)
        check(at,page+' default')
        if at.exception:
            continue
        print('WIDGETS',page,[(k,w.label,len(getattr(w,'options',[]))) for k in ('selectbox','multiselect','checkbox','radio','slider','button','tabs') for w in getattr(at,k)],flush=True)
        for kind,label,value in [('selectbox','School Management','Government'),('selectbox','Academic Year','2020-21'),('multiselect','Academic Years',['2020-21','2022-23']),('selectbox','Gender','Girls'),('selectbox','Social Category','SC'),('multiselect','States / UTs',['Bihar','Kerala']),('checkbox','Include Pre-merger UTs',True),('checkbox','Show NEP / Non-standard Stages',True),('selectbox','Educational Stage (Level)','Middle (Class VI to Class VIII)')]:
            w=widget(at,kind,label)
            if w is not None and (not isinstance(value,str) or value in w.options):
                w.set_value(value)
                check(at,page+' '+label+' = '+str(value))
        if 'State_Comparison' in page:
            for scope in ('All Managements','Government'):
                at=AppTest.from_file(str(root/page),default_timeout=60).run()
                widget(at,'selectbox','School Management').set_value(scope)
                at.run()
                selector=widget(at,'selectbox','Select Metric to Compare:')
                for option in selector.options:
                    widget(at,'selectbox','Select Metric to Compare:').set_value(option)
                    check(at,page+' '+scope+' '+option)
                    stage=widget(at,'selectbox','PTR Stage:')
                    if stage:
                        for level in stage.options[1:]:
                            widget(at,'selectbox','PTR Stage:').set_value(level)
                            check(at,page+' '+scope+' PTR '+level)
        if 'Trends' in page:
            for radio in at.radio:
                for option in radio.options:
                    widget(at,'radio',radio.label).set_value(option)
                    check(at,page+' '+option)
        w=widget(at,'multiselect','Academic Years')
        if w is not None:
            w.set_value([])
            check(at,page+' empty years')
    except Exception as exc:
        print('HARNESS ERROR',page,repr(exc),flush=True)
for stage in ['Primary','Upper Primary','Secondary']:
    at=AppTest.from_file(str(root/'pages/4_Objectives.py'),default_timeout=60).run()
    widget(at,'selectbox','Select Educational Stage for State Gender Gap (Chart A):').set_value(stage)
    check(at,'Objective 6 stage '+stage)
failed = sum(bool(result["exceptions"] or result["errors"]) for _, result in results)
print(f"Interaction cases: {len(results)}; passed: {len(results) - failed}; failed: {failed}", flush=True)
assert len(results) == 69 and not failed
