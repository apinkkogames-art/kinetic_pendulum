"""Official test-device geography only in instrumentation; never print the private registration."""
from pathlib import Path
import argparse,json,subprocess

ROOT=Path(__file__).resolve().parents[2]
E=ROOT/'handover/phase_08b_r1/evidence_optional'
p=argparse.ArgumentParser();p.add_argument('scenario');p.add_argument('geography',choices=['EEA','US','OTHER','NONE']);p.add_argument('--reset-test-consent',action='store_true');args=p.parse_args()
private=json.loads((E/'ump_device_private.json').read_text())
command=['adb','-s','df286ab3','shell','am','instrument','-w','-e','scenario',args.scenario,'-e','geography',args.geography,
    '-e','testDeviceHash',private['testDeviceHash']]
if args.reset_test_consent:command+=['-e','resetTestConsent','true']
command+=['com.kineticmusic.pendulum.firebaseqatest/com.kineticmusic.pendulum.UmpRuntimeVerification']
path=E/f'ump_{args.geography.lower()}_{args.scenario}.txt'
with path.open('w',encoding='utf-8') as stream:result=subprocess.run(command,stdout=stream,stderr=subprocess.STDOUT)
print('Official UMP instrumentation completed:',path.name,'adb_exit',result.returncode)
