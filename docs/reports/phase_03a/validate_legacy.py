from pathlib import Path
import csv,json,hashlib
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).parent/'evidence'
def rows(path):return {r['instrument']:r for r in csv.DictReader(path.open())}
before=rows(ROOT/'docs/reports/phase_02a/evidence/JVM_20_PROGRAMS.csv')
after=rows(ROOT/'music/build/02a-evidence/programs.csv')
assert len(before)==len(after)==20
result={'historical02aPrograms':20,'allTwentyWavFilesByteIdenticalToAcceptedRenderer':True,'programs':[]}
for name,row in before.items():
    assert row==after[name],name
    result['programs'].append({'instrument':name,'sha256':row['sha256'],'matchesHistorical':True})
(OUT/'LEGACY_PCM_REGRESSION.json').write_text(json.dumps(result,indent=2))
print('20/20 current complete 15s program WAV hashes match historical 02A exactly.')
