from pathlib import Path
import json,hashlib,zipfile
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).parent
def run():
    name='app/src/main/java/com/kineticmusic/pendulum/ui/PendulumApp.kt'
    baseline=json.loads((OUT/'BASELINE_INVENTORY.json').read_text())
    with zipfile.ZipFile(ROOT/'handover/phase_01a_r3/PHASE_01A_R3_PREMIUM_UIUX_DELTA.zip') as z:old=z.read(name)
    assert hashlib.sha256(old).hexdigest()==baseline[name]['sha256'],'Historical source is not the actual baseline; do not infer preservation'
    before=old.decode('utf8').replace('\r\n','\n');after=(ROOT/name).read_text(encoding='utf8')
    regions=[('Navigation','@Composable fun PendulumApp(', '@Composable private fun CogButton('),
        ('Home/cards','@Composable private fun Home(', '@Composable private fun Onboarding('),
        ('Onboarding','@Composable private fun Onboarding(', '@Composable internal fun Header('),
        ('Name dialog','@Composable private fun NameDialog(',None),
        ('Creations presentation','@Composable private fun Creations(', '@Composable private fun NameDialog('),
        ('Premium dialogs','@Composable private fun PremiumDialog(', '@Composable private fun Preview(')]
    results=[]
    for label,start,end in regions:
        a=before[before.index(start):before.index(end) if end else len(before)]
        b=after[after.index(start):after.index(end) if end else len(after)]
        assert a==b,'Unintended protected UI section change: '+label
        results.append({'section':label,'normalizedSourceIdentical':True,'sha256':hashlib.sha256(a.encode()).hexdigest()})
    (OUT/'evidence/PRESERVED_UI_SECTIONS.json').write_text(json.dumps(results,indent=2))
    print('PASS: six accepted UI sections are identical to hash-verified actual R3 baseline (line endings normalized)')
if __name__=='__main__':run()
