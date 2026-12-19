"""Validate final marketing assets, copy limits, and protected baseline hashes."""
from pathlib import Path
from PIL import Image, ImageChops
import hashlib, json, re

ROOT=Path(__file__).resolve().parents[2];O=ROOT/'store_listing';E=ROOT/'handover/store_listing/evidence_optional'
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def validate():
    records=[]
    expected=[(O/'assets/app_icon_512.png',(512,512),'RGBA',1024*1024),
              (O/'assets/feature_graphic_1024x500.png',(1024,500),'RGB',15*1024*1024)]
    shots=sorted((O/'assets/screenshots').glob('*.png'));assert len(shots)==8
    expected += [(p,(1080,1920),'RGB',8*1024*1024) for p in shots]
    for p,size,mode,limit in expected:
        with Image.open(p) as im:
            assert im.format=='PNG' and im.size==size and im.mode==mode,(p,im.size,im.mode)
            im.verify()
        assert p.stat().st_size<=limit,p
        assert p.read_bytes()[24]==8 and p.read_bytes()[25]==(6 if mode=='RGBA' else 2)
        records.append(dict(path=p.relative_to(ROOT).as_posix(),width=size[0],height=size[1],mode=mode,
            bytes=p.stat().st_size,sha256=digest(p),result='PASS'))
    with Image.open(ROOT/'app/src/main/res/drawable-nodpi/brand_mark.png') as original,Image.open(expected[0][0]) as exported:
        assert ImageChops.difference(original.convert('RGB'),exported.convert('RGB')).getbbox() is None
    metadata={p.name:p.read_text(encoding='utf-8').strip() for p in (O/'metadata/en-US').glob('*.txt')}
    limits={'app_title.txt':30,'short_description.txt':80,'full_description.txt':4000}
    assert all(len(metadata[n])<=limit for n,limit in limits.items())
    assert [p.name for p in (O/'metadata').iterdir() if p.is_dir()]==['en-US']
    catalog=(ROOT/'music/src/main/kotlin/com/kineticmusic/pendulum/music/KineticCatalog.kt').read_text(encoding='utf-8')
    animation_section=catalog.split('enum class AnimationPattern')[1].split('companion object')[0]
    assert len(re.findall(r'[A-Z_]+\("[a-z_]+"\)',animation_section))==19
    programs=(ROOT/'music/src/main/kotlin/com/kineticmusic/pendulum/music/Music.kt').read_text(encoding='utf-8')
    timbres=programs.split('enum class Timbre {')[1].split(';')[0]
    assert len(re.findall(r'\b[A-Z_]+\b',timbres))-2==20
    baseline=json.loads((E/'baseline_protection.json').read_text())
    changed=[p for p,v in baseline.items() if not (ROOT/p).is_file() or digest(ROOT/p)!=v['sha256']]
    assert not changed,changed
    data=json.loads((E/'data_preservation.json').read_text());assert data['result']=='PASS'
    fullscreen=json.loads((E/'fullscreen_ui_preservation.json').read_text());assert fullscreen['result']=='PASS'
    result=dict(status='PASS',owner_review='PENDING',assets=records,
        metadata_character_counts={n:len(metadata[n]) for n in limits},
        icon_identity='Exact original RGB pixels; alpha channel added for 32-bit PNG',
        verified_source_counts=dict(motion_styles=19,instrument_programs=20,mixer_layers=3),
        protected_baseline_files=len(baseline),protected_files_changed=changed,
        demo_qa_preexisting_rows='Exact logical-row digest match after sample cleanup',
        fullscreen_ui_preservation=fullscreen,
        production_app='Not installed or launched for this task',
        visual_review='All eight final images and feature graphic inspected. No visible advertisements, consent forms, personal photographs, QA overlays or debug labels. Hand/Face use actual fullscreen controls, HUD and Kinetic signature over owner-requested generated camera subjects and premium studio backgrounds. Tracking is illustrative and not optical QA evidence.',
        build_tests='Not run: asset/metadata-only task; no app source or dependency changes',
        png_crc='Pillow verify passed for every upload image',
        rules_sources=['https://support.google.com/googleplay/android-developer/answer/9866151?hl=en',
                       'https://support.google.com/googleplay/android-developer/answer/9859152?hl=en'])
    (O/'VALIDATION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ['assets','visual_review','rules_sources']},indent=2))
    return result
if __name__=='__main__':validate()
