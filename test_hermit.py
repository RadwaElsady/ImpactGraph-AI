"""Run on a machine with Java and Owlready2. Writes measured HermiT results only."""
import csv
from reason import actual_owl, report, BASE
p=BASE/'hermit_test_results.csv'
# Clear stale status if a new run fails before measurements.
with p.open('w',newline='',encoding='utf-8') as f:
    csv.writer(f).writerow(['id','description','expected','actual_HermiT','status'])
a=actual_owl(); b=actual_owl(remove_demo_edge=True)
d,c=a['direct'],a['closure']; r=report('DiagnosticRule',d,c,a['trace'])
checks=[('IG-01','Direct Diagnosis dependency',True,('Diagnosis','DiagnosticRule') in d),('IG-02','Indirect WebInterface dependency',True,('WebInterface','DiagnosticRule') in c),('IG-03','WebInterface not a direct dependency',False,('WebInterface','DiagnosticRule') in d),('IG-04','After removing Diagnosis edge, WebInterface dependency no longer inferred',False,('WebInterface','DiagnosticRule') in b['closure']),('IG-05','TC08 recommended',True,any(t['test']=='TC08' for t in r['tests'])),('IG-06','TC22 not recommended',False,any(t['test']=='TC22' for t in r['tests'])),('IG-07','Equivalent class classifies Diagnosis',True,'Diagnosis' in a['classified'])]
with p.open('a',newline='',encoding='utf-8') as f:
    w=csv.writer(f)
    for i,desc,e,v in checks:
        w.writerow([i,desc,e,v,'PASS' if e==v else 'FAIL']); print(i,'PASS' if e==v else 'FAIL',desc)
assert all(e==v for _,_,e,v in checks)
