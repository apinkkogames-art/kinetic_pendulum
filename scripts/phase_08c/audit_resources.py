from pathlib import Path
import xml.etree.ElementTree as ET
import json,re,csv
root=Path(__file__).resolve().parents[2]
res=root/'app/src/main/res'
def entries(folder):
 out={}
 for p in (res/folder).glob('*.xml'):
  for n in ET.parse(p).getroot():
   if n.tag in ('string','plurals','string-array') and n.get('name'):
    out[n.get('name')]=(n.tag,''.join(n.itertext()), n.get('translatable')!='false',p.relative_to(root).as_posix())
 return out
base=entries('values')
langs={'en':['values'],'de':['values-de','values-de-rDE'],'fr':['values-fr','values-fr-rFR'],
 'es':['values-es','values-es-rES'],'pt-BR':['values-pt','values-pt-rBR'],
 'ja':['values-ja','values-ja-rJP'],'ko':['values-ko','values-ko-rKR'],'zh-Hant':['values-b+zh+Hant']}
fmt=lambda v:sorted(set(re.findall(r'%(?:\d+\$)?[dsf]',v)))
details={}
for lang,folders in langs.items():
 actual={}
 for folder in folders:actual.update(entries(folder))
 missing=[k for k,v in base.items() if v[2] and k not in actual]
 mismatched=[k for k,v in base.items() if k in actual and fmt(v[1])!=fmt(actual[k][1])]
 details[lang]={'source_keys':len(base),'missing':missing,'format_mismatch':mismatched}
out=root/'handover/phase_08c/evidence_optional/resource_audit.json'
out.write_text(json.dumps(details,ensure_ascii=False,indent=2),encoding='utf-8')
for lang,v in details.items():print(lang,'missing',len(v['missing']),'format mismatch',v['format_mismatch'])
print('Missing example:',details['de']['missing'])
sources={p.stem:p for p in (root/'app/src/main/java/com/kineticmusic/pendulum/ui').glob('*.kt')}
for area in ['audio','video','hand','face','privacy']:
 for p in (root/'app/src/main/java/com/kineticmusic/pendulum'/area).glob('*.kt'):
  if 'R.string.' in p.read_text(encoding='utf-8'):sources[area+'/'+p.stem]=p
with (root/'docs/reports/phase_08c/04_LOCALIZATION_SETTINGS_BRANDING_AUDIT.csv').open('w',newline='',encoding='utf-8-sig') as f:
 writer=csv.DictWriter(f,fieldnames=['locale','surface','source','resource_keys','missing_keys','format_mismatches','code_coverage','ui_sample','native_proofreader','limits'])
 writer.writeheader()
 for lang,folders in langs.items():
  for surface,p in sources.items():
   keys=set(re.findall(r'R\.string\.(\w+)',p.read_text(encoding='utf-8')))
   if not keys:continue
   missing=sorted(keys.intersection(details[lang]['missing']))
   mismatch=sorted(keys.intersection(details[lang]['format_mismatch']))
   writer.writerow(dict(locale=lang,surface=surface,source=p.relative_to(root).as_posix(),resource_keys=len(keys),
    missing_keys='|'.join(missing),format_mismatches='|'.join(mismatch),code_coverage='PASS' if not missing and not mismatch else 'BLOCKED',
    ui_sample='SEE_POCO_MATRIX' if surface=='SettingsScreen' else 'NOT_TESTED_ALL_LOCALES',
    native_proofreader='OWNER_ACTION_PENDING',limits='Static reference coverage; dynamic text, SDK/system UI and all truncation states require separate review'))
