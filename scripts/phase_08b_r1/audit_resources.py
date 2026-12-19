"""Static XML + Kotlin inventory, not a native-language or screenshot acceptance claim."""
from pathlib import Path
import csv,json,re,xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[2]
RES=ROOT/'app/src/main/res'
REPORT=ROOT/'docs/reports/phase_08b_r1'
BASE=ROOT/'handover/phase_08b_r1/evidence_optional/baseline/app/src/main/res'
LOCALES={'en':['values'],'de-DE':['values-de','values-de-rDE'],'fr-FR':['values-fr','values-fr-rFR'],
    'es-ES':['values-es','values-es-rES'],'pt-BR':['values-pt-rBR'],'ja-JP':['values-ja','values-ja-rJP'],
    'ko-KR':['values-ko','values-ko-rKR'],'zh-Hant':['values-b+zh+Hant']}

def load(root,folders):
    d={}
    for folder in folders:
        for p in sorted((root/folder).glob('*.xml')):
            for x in ET.parse(p).getroot():
                if x.tag in ('string','plurals','string-array'):
                    d[x.get('name')]={'text':''.join(x.itertext()).strip(),'translate':x.get('translatable')!='false',
                        'forms':[''.join(i.itertext()) for i in x if i.tag=='item'],'type':x.tag,'path':p.as_posix(),'quantities':[i.get('quantity') for i in x if i.tag=='item']}
    return d

def formats(s): return sorted(re.findall(r'%(?:\d+\$)?[dsf]',s))

def main():
    REPORT.mkdir(parents=True,exist_ok=True);base=load(RES,['values']);baseline_default=load(BASE,['values']); rows=[];summary={};changed=[]
    for locale,folders in LOCALES.items():
        current=load(RES,folders);before=load(BASE,folders);missing=[];invalid=[];identical=[]
        for k,v in base.items():
            actual=current.get(k);old=before.get(k,baseline_default.get(k,{})).get('text','')
            text=actual['text'] if actual else v['text'];valid=(all(formats(form)==formats(v['forms'][-1]) for form in actual['forms']) if actual and v['type']=='plurals' else formats(text)==formats(v['text']))
            exempt=not v['translate']
            branded=(k.startswith(('song_','r3r1_preset_','r3r1_palette_')) and k not in ['song_ambient','song_count','song_favorites','song_search','song_progress','song_meta','song_section_time'])
            if v['translate'] and not actual: missing.append(k)
            if not valid: invalid.append(k)
            same=locale!='en' and text==v['text'] and v['translate']
            if same: identical.append(k)
            row={'locale':locale,'screen':k.split('_')[0],'string_key_or_literal':k,'before':old,'after':text,
                'resource_exists':bool(actual),'placeholder_valid':valid,'visual_uat':'PENDING_PHYSICAL_SAMPLE',
                'evidence':'static XML inventory','exception_or_blocker': 'NONTRANSLATABLE' if exempt else 'ORIGINAL_CATALOG_NAME_OR_REVIEW_IDENTICAL' if same and branded else 'REVIEW_IDENTICAL_OR_MUSICAL_TERM' if same else 'ENGINEERING_TRANSLATION_NOT_NATIVE_PROOFREAD' if locale!='en' else ''}
            rows.append(row)
            if old!=text:changed.append(row)
        summary[locale]={'covered':len(base)-len(missing),'total':len(base),'missing_translatable':missing,'format_errors':invalid,'identical_to_english_review':identical}
    literals=[];residues=[]
    for p in (ROOT/'app/src/main/java').rglob('*.kt'):
        for line,text in enumerate(p.read_text(encoding='utf-8').splitlines(),1):
            # Capture literal and interpolated Compose text, semantic text, Toast and Canvas/HUD paths.
            if re.search(r'(?:Text\(|contentDescription\s*=|drawText\(|Toast\.makeText\().*?"',text):
                literals.append({'path':p.relative_to(ROOT).as_posix(),'line':line,'source':text.strip(),
                    'classification':'REVIEW_LITERAL_OR_INTERPOLATED_USER_CATALOG_NUMBER_NOT_AUTOMATIC_TRANSLATION_FAILURE'})
    for locale,folders in LOCALES.items():
        for k,v in load(RES,folders).items():
            if re.search(r'\b(?:QA|UAT|DEBUG|DEMO|PROTOTYPE|placeholder|coming soon|planned|owner|phase|not implemented|TODO|UNVERIFIED)\b',v['text'],re.I):
                residues.append({'locale':locale,'key':k,'text':v['text'],'runtime':'UNUSED_RESOURCE_REVIEW' if k in ['home_planned','home_planned_description','draft_review','legal_draft_notice'] else 'REVIEW_CONTEXT'})
    def csvout(path,records,fields=None):
        with path.open('w',encoding='utf-8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=fields or list(records[0]));w.writeheader();w.writerows(records)
    csvout(REPORT/'LOCALIZATION_COVERAGE.csv',rows)
    csvout(REPORT/'COPY_CHANGES.csv',changed)
    csvout(REPORT/'KOTLIN_VISIBLE_TEXT_REVIEW.csv',literals)
    csvout(REPORT/'COPY_RESIDUES.csv',residues,['locale','key','text','runtime'])
    (REPORT/'RESOURCE_AUDIT.json').write_text(json.dumps({'locales':summary,'kotlin_text_paths_for_review':len(literals),'residues':len(residues)},ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:{'covered':v['covered'],'total':v['total'],'missing':len(v['missing_translatable']),'formats':len(v['format_errors'])} for k,v in summary.items()}))

if __name__=='__main__': main()
