"""Exact title-only substitutions; historical deliveries remain immutable."""
from pathlib import Path
R=Path(__file__).resolve().parents[2]
OLD='Kinetic: Pendulum Melody'; NEW='Kinetic: Pendulum Music'
for p in sorted((R/'app/src/main').rglob('*')):
    if p.is_file() and p.suffix in {'.xml','.txt'}:
        raw=p.read_bytes(); updated=raw.replace(OLD.encode(),NEW.encode()).replace(OLD.upper().encode(),NEW.upper().encode())
        if raw!=updated: p.write_bytes(updated); print(p.relative_to(R))
p=R/'app/build.gradle.kts'
raw=p.read_bytes()
assert b'versionCode = 40' in raw and b'versionName = "2.4.8"' in raw
p.write_bytes(raw.replace(b'versionCode = 40',b'versionCode = 41').replace(b'versionName = "2.4.8"',b'versionName = "2.4.9"').replace(OLD.encode(),NEW.encode()))
p=R/'app/src/androidTest/java/com/kineticmusic/pendulum/IdentityMigrationVerification.kt'
p.write_bytes(p.read_bytes().replace(OLD.encode(),NEW.encode()))
p=R/'app/src/main/java/com/kineticmusic/pendulum/video/ExportSignature.kt'
raw=p.read_bytes(); token=b'canvas.drawText("Kinetic Music",60f,33f,paint)'
assert raw.count(token)==1
p.write_bytes(raw.replace(token,b'// Keep the existing plate/icon/baseline; fit the complete current title.\n        paint.textScaleX=minOf(1f,184f/paint.measureText("Kinetic: Pendulum Music"))\n        canvas.drawText("Kinetic: Pendulum Music",60f,33f,paint)'))

# A separate verifier targets only the new release; never modify an old verifier.
old=(R/'scripts/fix_appopen_r4/verify_release.py').read_text(encoding='utf-8')
new=old.replace('handover/fix_appopen_r4','handover/title_music_r5').replace('Kinetic_Pendulum_Melody_2.4.8_40','Kinetic_Pendulum_Music_2.4.9_41')
new=new.replace('new_v40','new_v41').replace("==40>39>","==41>40>39>").replace("=='2.4.8'","=='2.4.9'")
new=new.replace("'version_name':'2.4.8','version_code':40","'version_name':'2.4.9','version_code':41").replace(OLD,NEW)
new=new.replace("assert 'Kinetic: Pendulum Music' in res and 'Kinetic Music: Pendulum' not in res", "assert 'Kinetic: Pendulum Music' in res and 'Kinetic: Pendulum Melody' not in res and 'Kinetic Music: Pendulum' not in res")
(R/'scripts/title_music_r5/verify_release.py').write_text(new,encoding='utf-8')
inventory=(R/'scripts/fix_appopen_r4/runtime_inventory.init.gradle').read_text().replace('handover/fix_appopen_r4','handover/title_music_r5')
(R/'scripts/title_music_r5/runtime_inventory.init.gradle').write_text(inventory,encoding='utf-8')
print('Title substitutions complete. Version 2.4.9 (41).')
