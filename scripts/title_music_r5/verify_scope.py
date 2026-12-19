"""Prove every pre-existing changed source is an authorized exact substitution."""
from pathlib import Path
import hashlib,json,os
R=Path(__file__).resolve().parents[2];H=R/'handover/title_music_r5';E=H/'evidence_optional'
OLD=b'Kinetic: Pendulum Melody';NEW=b'Kinetic: Pendulum Music'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    baseline=json.loads((E/'baseline.json').read_text());changed=[];preserved=0
    for rel,data in baseline['workspace'].items():
        p=R/rel;assert p.is_file(),'Unexpected deletion: '+rel
        current=sha(p)
        if current==data['sha256']:preserved+=1;continue
        raw=p.read_bytes();original=raw
        if rel=='app/build.gradle.kts':
            original=raw.replace(b'versionCode = 41',b'versionCode = 40').replace(b'versionName = "2.4.9"',b'versionName = "2.4.8"').replace(NEW,OLD)
        elif rel=='app/src/main/java/com/kineticmusic/pendulum/video/ExportSignature.kt':
            original=raw.replace(b'// Keep the existing plate/icon/baseline; fit the complete current title.\n        paint.textScaleX=minOf(1f,184f/paint.measureText("Kinetic: Pendulum Music"))\n        canvas.drawText("Kinetic: Pendulum Music",60f,33f,paint)',b'canvas.drawText("Kinetic Music",60f,33f,paint)')
        elif rel=='app/src/androidTest/java/com/kineticmusic/pendulum/OptimizedUiVerification.java':
            original=raw.replace(b'activity=launch();\n                        // Startup now owns four visible seconds; await the real Home\n                        // and official demo dismissal instead of racing a 3.5s sleep.\n                        awaitEntryHome();',
                b'activity=launch();sleep(3500);\n                        dismissDemoFullscreen();\n                        if(visible("Continue to app")) { capture("layout_entry_app_open_"+width+"_"+font);check(click("Continue to app"),"Dismiss official App Open control");sleep(1200); }')
            original=original.replace(b'                        check(scrollClick(text("about_app")),"Layout About title");sleep(700);\n',b'')
        elif (rel.startswith('app/src/main/res/') and p.suffix=='.xml') or rel.startswith('app/src/main/assets/information/') or rel=='app/src/androidTest/java/com/kineticmusic/pendulum/IdentityMigrationVerification.kt':
            original=raw.replace(NEW,OLD).replace(NEW.upper(),OLD.upper())
        else:raise AssertionError('Unexpected modification: '+rel)
        assert hashlib.sha256(original).hexdigest()==data['sha256'],'Non-title change: '+rel
        changed.append(rel)
    for p,data in baseline['external_read_only'].items():assert sha(Path(p))==data['sha256'],p
    assert len(changed)==16,changed
    remaining=[]
    for p in (R/'app/src/main').rglob('*'):
        if p.is_file() and p.suffix in {'.kt','.xml','.txt','.json','.svg'}:
            assert OLD.lower() not in p.read_bytes().lower(),p
    result=dict(status='PASS_EXACT_TITLE_ONLY_SCOPE',changed_existing=changed,preserved_baseline_files=preserved,
        no_deletions=True,original_signing_inputs_and_previous_aab_and_10_store_png_unchanged=True,
        audio_ads_ump_camera_room_permissions_models_icons_dependency_sources_unchanged=True,
        version_name='2.4.9',version_code=41,application_id='com.akrh.mlb_guide',git='NO_GIT_REPO')
    (H/'SCOPE_VERIFICATION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
