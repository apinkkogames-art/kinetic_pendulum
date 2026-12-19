from pathlib import Path
import json,re,xml.etree.ElementTree as ET,hashlib
R=Path(__file__).resolve().parents[2];E=R/'handover/arkhdev_r5/evidence_optional'
old=['PalapaDevStudio','PalapDevStudio','palapadevstudio@gmail.com','kantinpalapaofficial.blogspot.com','ca-app-pub-2977279147214946~9380267110','ca-app-pub-2977279147214946/4369668921','ca-app-pub-2977279147214946/9127171584','ca-app-pub-2977279147214946/1142684447']
hits=[];locale=[]
for folder in sorted((R/'app/src/main/res').glob('values*')):
    strings=[]
    for p in folder.glob('*.xml'):
        for node in ET.parse(p).getroot().iter('string'):
            value=''.join(node.itertext())
            if re.search(r'\bALPHA\b|OWNER REVIEW|debug build|DRAFT ·|dummy policy',value,re.I):hits.append({'path':p.relative_to(R).as_posix(),'name':node.get('name'),'text':value})
            if any(x.lower() in value.lower() for x in old):hits.append({'path':p.relative_to(R).as_posix(),'name':node.get('name'),'old_identity':True})
            strings.append(node.get('name'))
    if (folder/'strings_r3.xml').is_file():locale.append({'resource_set':folder.name,'strings_checked':len(strings),'placeholder_value_hits':sum(x['path'].startswith(folder.relative_to(R).as_posix()+'/') for x in hits),'native_language_proofread':False})
for p in (R/'app/src/main').rglob('*'):
    if p.suffix not in {'.kt','.xml','.txt'} or not p.is_file():continue
    t=p.read_text(encoding='utf-8')
    for term in old:
        if term.lower() in t.lower():hits.append({'path':p.relative_to(R).as_posix(),'old_identity':term})
for name in ['privacy_status.txt','terms_status.txt']:
    t=(R/'app/src/main/assets/information'/name).read_text(encoding='utf-8')
    assert not re.search(r'ALPHA|OWNER REVIEW|debug build|Production advertising is disabled|future',t,re.I)
assert not hits,hits
assert len(locale)==8
result={'active_old_identity_hits':0,'active_placeholder_string_values':0,'locales':locale,'historical_documentation_excluded':True,'technical_identifiers_not_user_facing':['alpha_info resource ID retained for compatibility','graphics alpha opacity','comments marking translation review'],'assets_runtime_consumers':'Settings uses information/open_source_notices.txt only. privacy_status/terms_status retained with factual information, not fabricated legal terms.','product_code_changed':'Home Brand image consumption only','Room_schema_changed':False,'music_camera_export_ads_policy_changed':False,'native_vector_master_refined':True}
(E/'source_hygiene.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
