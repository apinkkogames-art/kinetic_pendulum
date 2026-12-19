"""Collect only known QA outputs and inspect native title bounds/resources."""
from pathlib import Path,PurePosixPath
import hashlib,io,json,os,re,subprocess,tarfile
import xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[2];H=R/'handover/title_music_r5';E=H/'evidence_optional'
P='com.akrh.mlb_guide.fixr3qa';ADB=Path(os.environ['LOCALAPPDATA'])/'Android/Sdk/platform-tools/adb.exe'
def main():
    raw=(E/'layouts_title_retry.log').read_bytes()
    text=raw.decode('utf-16' if raw.startswith(b'\xff\xfe') else 'utf-8-sig')
    result=next(json.loads(s) for s in text.splitlines() if s.startswith('{'))
    assert result['status']=='PASS_EXECUTED_UI_ASSERTIONS' and len(result['cases'])==4
    apk=R/'app/build/outputs/apk/debug/app-debug.apk'
    with apk.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==result['installed_apk_sha256']
    label=result['run_label'];assert re.fullmatch(r'layouts_\d+',label)
    stream=subprocess.check_output([str(ADB),'-s','emulator-5556','exec-out','run-as',P,'tar','-C','files/qa_evidence/phase08c','-cf','-',label],timeout=30)
    dest=E/'native_layouts';dest.mkdir(exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(stream)) as tar:
        for member in tar.getmembers():
            path=PurePosixPath(member.name)
            assert not path.is_absolute() and '..' not in path.parts and not member.issym() and not member.islnk()
        tar.extractall(dest,filter='data')
    about=[]
    for path in sorted((dest/label).glob('layout_*.json')):
        if path.name.endswith('_window.json'):continue
        nodes=json.loads(path.read_text())
        title=[n for n in nodes if n['text']=='Kinetic: Pendulum Music']
        assert len(title)==1,(path,title)
        assert not any('Kinetic: Pendulum Melody' in n['text'] for n in nodes)
        x1,y1,x2,y2=map(int,re.findall(r'\d+',title[0]['bounds']))
        assert 0<=x1<x2<=1440 and 72<=y1<y2<=3128,title[0]
        window=json.loads(path.with_name(path.stem+'_window.json').read_text());assert window['root_package']==P
        about.append(dict(evidence=path.relative_to(R).as_posix(),title_bounds=title[0]['bounds'],title_fully_present_in_native_tree=True))
    assert len(about)==4
    locales=[]
    for folder in ['values','values-de-rDE','values-fr-rFR','values-es-rES','values-ja-rJP','values-ko-rKR','values-pt-rBR','values-b+zh+Hant']:
        strings={n.get('name'):n.text for n in ET.parse(R/'app/src/main/res'/folder/'strings_r3.xml').getroot()}
        assert 'Kinetic: Pendulum Music' in strings['share_app_text']
        locales.append(folder)
    (E/'layouts_native_result.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    (E/'title_about_native_result.json').write_text(json.dumps(dict(status='PASS_NATIVE_ABOUT_FOUR_CONFIGURATIONS',
        package=P,cases=about,share_copy_locales=locales,production_data_touched=False,global_settings_changed=False),indent=2),encoding='utf-8')
    print(json.dumps(dict(native_about_cases=len(about),locales=len(locales),status='PASS')))
if __name__=='__main__':main()
