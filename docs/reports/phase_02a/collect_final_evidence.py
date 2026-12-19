"""Final read-only device inventory. Only this run's original-template/QA WAVs."""
from native_exports import *
import tempfile

def run():
    assert b'POCO_F5_PRO' in adb('emu','avd','name')
    artifacts=[];tmp=Path(tempfile.mkdtemp(prefix='kinetic-02a-first-party-wave-'))
    for row in media_rows():
        name=row['_display_name']
        if not name.startswith(('Magenta Current_','Glass Garden_','Untitled melody_','02A_QA_')):continue
        assert row['is_pending']=='0'
        file=tmp/('qa_row_'+row['_id']+'.wav')
        file.write_bytes(adb('exec-out','cat','/sdcard/'+row['relative_path']+name))
        record=analyze(file);record.update({'mediaStore':row,'uri':'content://media/external_primary/audio/media/'+row['_id'],
            'provenance':'Only original bundled templates / new explicitly named 02A QA creations; baseline had no audio exports.'})
        artifacts.append(record)
    (OUT/'ALL_PUBLISHED_QA_EXPORTS.json').write_text(json.dumps(artifacts,indent=2),encoding='utf8')
    remote=adb('shell','pm','path',PACKAGE).decode().strip().split(':',1)[1]
    installed=adb('shell','sha256sum',remote).decode().split()[0]
    built=hashlib.sha256((ROOT/'app/build/outputs/apk/debug/app-debug.apk').read_bytes()).hexdigest()
    assert installed==built
    baseline=json.loads((OUT/'DEVICE_BASELINE.json').read_text())
    resumed=OUT/'RESUMED_AVD_BASELINE.json'
    if resumed.exists():
        active=json.loads(resumed.read_text())
        baseline.update(size=active['size'],density=active['density'],fontScale=active['fontScale'],mediaVolume=active['volumeNow'])
    settings={'size':adb('shell','wm','size').decode(),'density':adb('shell','wm','density').decode(),
        'fontScale':adb('shell','settings','get','system','font_scale').decode().strip(),
        'appLocales':adb('shell','cmd','locale','get-app-locales',PACKAGE).decode().strip()}
    assert settings['size']==baseline['size'] and settings['density']==baseline['density']
    assert settings['fontScale']==baseline['fontScale'] and settings['appLocales'].endswith('[]')
    assert media()==baseline['mediaVolume']
    result={'installedApkEqualsFinalBuild':True,'apkSha256':installed,'publishedQaWavCount':len(artifacts),
        'deviceSettingsRestored':settings,'preservation':preserved(),
        'native5vs12SystemVolumeAB':'NOT_RUN_NO_PERMISSION_TO_CHANGE_SYSTEM_VOLUME',
        'ownerUat':'PENDING','phaseStatus':'PARTIAL'}
    (OUT/'FINAL_DEVICE_VALIDATION.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print(json.dumps(result),flush=True)
if __name__=='__main__':run()
