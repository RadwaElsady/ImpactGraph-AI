from reason import load, reference, report
import csv
from pathlib import Path
D={(r['dependent'],r['dependency']) for r in load('dependencies.csv')}
C=reference(D)
checks=[('IG-01','direct dependency',('Diagnosis','DiagnosticRule') in D,True),('IG-02','indirect dependency',('WebInterface','DiagnosticRule') in C,True),('IG-03','not direct',('WebInterface','DiagnosticRule') in D,False),('IG-04','remove dependency',('WebInterface','DiagnosticRule') in reference(D-{('Diagnosis','DiagnosticRule')}),False),('IG-05','test recommendation',any(r['test']=='TC08' for r in report('DiagnosticRule',D,C)['tests']),True),('IG-06','unrelated test excluded',any(r['test']=='TC22' for r in report('DiagnosticRule',D,C)['tests']),False)]
with Path(__file__).with_name('test_results.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['id','description','expected','actual_reference_check','reference_status','HermiT_actual'])
 for i,d,a,e in checks:w.writerow([i,d,e,a,'PASS' if a==e else 'FAIL','Not run'])
for i,d,a,e in checks: print(i,d,'PASS' if a==e else 'FAIL')
assert all(a==e for i,d,a,e in checks)
print(report('DiagnosticRule',D,C))
