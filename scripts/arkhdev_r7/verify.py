"""Targeted R7 resource, compiled identity and source preservation checks."""
from pathlib import Path
import json, zipfile, re, base64, io, subprocess, os, xml.etree.ElementTree as ET
from baseline import digest, inventory, ROOT as R, EVIDENCE as E

H = E.parent
baseline=json.loads((E/'source_before.json').read_text(encoding='utf-8'))
allowed={
    'app/src/main/java/com/kineticmusic/pendulum/ui/'+name for name in (
        'PremiumComponents.kt','FaceMusicScreen.kt','PendulumApp.kt','ExportMotionHero.kt',
        'ArrangementScreen.kt','ExportPremiumComponents.kt','HandMusicScreen.kt','NativeAdLayouts.kt','SongsScreen.kt')
} | {'app/src/main/res/values/styles.xml','app/src/main/res/raw/export_loading_premium.json',
     'app/src/main/res/drawable/face_guide_brows.xml','app/src/main/res/drawable/ic_launcher_monochrome.xml',
     'app/src/androidTest/AndroidManifest.xml','design/source/brand/kinetic_music_mark.svg'}
allowed |= {'app/src/main/res/drawable-nodpi/'+n for n in ('brand_mark.png','brand_mark_foreground.png','ic_launcher_foreground.png')}
allowed |= {f'app/src/main/res/mipmap-{d}/{n}.png' for d in ('mdpi','hdpi','xhdpi','xxhdpi','xxxhdpi') for n in ('ic_launcher','ic_launcher_round')}
allowed |= {f'design/export/previews/kinetic_music_mark_{s}.png' for s in (24,48,512)}
changed=[]
for path,old in baseline['current'].items():
    current=R/path
    assert current.is_file(), 'Deleted protected baseline: '+path
    if digest(current)!=old['sha256']:
        changed.append(path)
assert set(changed)==allowed, ('Unexpected or missing source modifications',set(changed)^allowed)
for path,old in baseline['read_only_original'].items():
    assert digest(Path('D:/PROJECT/KINETIC_PENDULUM')/path)==old['sha256'],path
closed=json.loads((E/'closed_test_before.json').read_text())
for path,old in closed.items(): assert digest(R/path)==old['sha256'],path

protected=[{'path':p,'sha256_before':v['sha256'],'sha256_after':digest(R/p),'unchanged':True}
    for p,v in baseline['current'].items()
    if '/gl/' in p or p.startswith('music/src/main/') or p.endswith('ui/KineticConfiguration.kt')]
(E/'protected_source_hashes.json').write_text(json.dumps(protected,indent=2),encoding='utf-8')

def luminance(hex):
    rgb=[int(hex[i:i+2],16)/255 for i in (0,2,4)]
    linear=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb]
    return sum(a*b for a,b in zip(linear,(.2126,.7152,.0722)))
def contrast(a,b):
    x,y=sorted((luminance(a),luminance(b)))
    return round((y+.05)/(x+.05),3)
ratios={
    'normal_white_on_primary_start':contrast('FCFAFF','6035BF'),
    'normal_white_on_primary_end':contrast('FCFAFF','713ED6'),
    'normal_secondary_on_brightest_panel':contrast('C1B4D8','382351'),
    'control_accent_on_surface':contrast('8854FF','1B122B'),
    'normal_highlight_on_surface':contrast('B779FF','1B122B'),
    'normal_highlight_on_selected_panel':contrast('B779FF','382351'),
    'control_border_on_brightest_panel':contrast('8976AA','382351'),
    'control_accent_on_brightest_panel':contrast('8854FF','382351')}
assert all(v>= (3 if k.startswith('control_') else 4.5) for k,v in ratios.items()),ratios
for file in (R/'app/src/main/res').rglob('*.xml'): ET.parse(file)
lottie=[]
def structure(value):
    if isinstance(value,dict):
        return {k: ('DECORATIVE_COLOR' if k=='c' and value.get('ty') in ('st','fl') else structure(v)) for k,v in value.items()}
    if isinstance(value,list): return [structure(v) for v in value]
    return value
baseline_apk=R/'handover/arkhdev_r6_fast_ads/Kinetic_ARKHDEV_R6_ADS_DEMO_QA.apk'
for file in (R/'app/src/main/res/raw').glob('*.json'):
    j=json.loads(file.read_text(encoding='utf-8'))
    with zipfile.ZipFile(baseline_apk) as z:
        original=json.loads(z.read('res/raw/'+file.name))
    assert structure(j)==structure(original), 'Lottie hierarchy/keyframe/transform/embedded bitmap change'
    from PIL import Image
    for asset in j.get('assets',[]):
        data=asset.get('p','')
        if data.startswith('data:image/'):
            Image.open(io.BytesIO(base64.b64decode(data.split(',',1)[1]))).verify()
    lottie.append({'file':file.relative_to(R).as_posix(),'fps':j['fr'],'frames':j['op']-j['ip'],
                   'layers':len(j['layers']),'embedded_images':len(j.get('assets',[])),
                   'structure_and_bitmap_unchanged':True})

ui=R/'app/src/main/java/com/kineticmusic/pendulum/ui'
assert not [f.name for f in ui.glob('*.kt') if re.search('FF2BB5|19F1FF|C21597|7D145E',f.read_text(encoding='utf-8'))]
assert not [f.name for f in (R/'app/src/main/java/com/kineticmusic/pendulum/gl').glob('*.kt') if 'com.kineticmusic.pendulum.ui' in f.read_text()]
config=(R/'app/build/generated/source/buildConfig/debug/com/kineticmusic/pendulum/BuildConfig.java').read_text()
assert 'ADMOB_DEMO_ONLY = true' in config and 'VERSION_CODE = 3' in config
assert 'APPLICATION_ID = "com.arkhdev.kineticpendulum"' in config
apk=H/'Kinetic_ARKHDEV_R7_VIOLET_UI_DEMO_QA.apk'
with zipfile.ZipFile(apk) as z:
    assert z.testzip() is None
    dex=b''.join(z.read(n) for n in z.namelist() if n.endswith('.dex'))
    demo=['ca-app-pub-3940256099942544/'+x for x in ('9257395921','1033173712','2247696110')]
    assert all(x.encode() in dex for x in demo)
    assert not any(('ca-app-pub-2977279147214946/'+x).encode() in dex for x in ('2201231191','4288338489','9477085987'))
aapt=Path(os.environ['ANDROID_HOME'])/'build-tools/36.0.0/aapt2.exe'
def badging(file): return subprocess.check_output([str(aapt),'dump','badging',str(file)]).decode('utf-8')
before_badging=badging(baseline_apk);after_badging=badging(apk)
def permissions(body): return sorted(x for x in body.splitlines() if x.startswith(('uses-permission:','sdkVersion:','targetSdkVersion:')))
assert permissions(before_badging)==permissions(after_badging)
(E/'apk_badging.txt').write_text(after_badging,encoding='utf-8')
result={'status':'PASS_TARGETED_STATIC_CHECKS','changed_baseline_files':changed,
    'unchanged_baseline_files':len(baseline['current'])-len(changed),
    'unchanged_original_files':len(baseline['read_only_original']),'protected_music_renderer_files':len(protected),
    'closed_test_files_unchanged':len(closed),'contrast_ratios':ratios,'lottie':lottie,
    'apk':{'path':str(apk),'bytes':apk.stat().st_size,'sha256':digest(apk),'demo_units':demo},
    'bitmap_strategy':'UI decorations: native matrix, original alpha/sizes/geometry preserved. Owner-authorized icon: native SVG exports.',
    'manifest_permissions_sdk_unchanged':True,
    'owner_data':'No private files read, no save/delete/migration, no uninstall/clear; install -r, including R6 debug -d for exact before captures',
    'owner_uat':'PENDING'}
(H/'R7_VALIDATION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
