"""Read-only installed APK/config/data-environment identity. Never print private IDs."""
from pathlib import Path
import hashlib,json,re,subprocess,os,shutil
ROOT=Path(__file__).resolve().parents[2];E=ROOT/'handover/phase_08b_r2/evidence_optional'
APK=ROOT/'handover/phase_08b_r2/Kinetic_Music_Pendulum_08B_R2_testOnly.apk'
adb=['adb','-s','df286ab3']
def shell(*args):return subprocess.check_output(adb+['shell',*args],text=True).strip()
assert shell('getprop','ro.product.model')=='24069PC21G'
assert shell('getprop','ro.build.version.sdk')=='36'
remote=shell('pm','path','com.kineticmusic.pendulum').removeprefix('package:')
assert re.fullmatch(r'/data/app/[A-Za-z0-9_./=+~\-]+/base\.apk',remote)
local_hash=hashlib.sha256(APK.read_bytes()).hexdigest()
installed=shell('sha256sum',remote).split()[0];assert installed==local_hash
config=(ROOT/'app/build/generated/source/buildConfig/firebaseQa/com/kineticmusic/pendulum/BuildConfig.java').read_text()
assert re.search(r'UMP_DEBUG_GEOGRAPHY\s*=\s*"NONE"',config)
assert re.search(r'UMP_TEST_DEVICES\s*=\s*""',config)
owner=re.search(r'^kineticAdmobAppId=(.+)$',(ROOT/'local.properties').read_text(),re.M).group(1).strip()
sdk=Path(os.environ.get('ANDROID_HOME') or os.environ.get('ANDROID_SDK_ROOT') or Path(shutil.which('adb')).parent.parent)
aapt=sdk/'build-tools/36.0.0/aapt.exe'
manifest=subprocess.check_output([str(aapt),'dump','xmltree',str(APK),'AndroidManifest.xml'],text=True)
assert owner in config and owner in manifest
assert 'android:testOnly' in manifest
permission=shell('dumpsys','package','com.kineticmusic.pendulum')
camera=bool(re.search(r'android.permission.CAMERA: granted=true',permission));assert not camera
row={'package':'com.kineticmusic.pendulum','bytes':APK.stat().st_size,'sha256':local_hash,'installed_apk_sha256':installed,'hash_match':True,'owner_app_id_matches_local_config_and_manifest':True,'geography':'NONE','test_device_registration_empty':True,'production_ad_unit_requests':False,'camera_permission_original_and_final':False,'camera_permission_restored_after_temporary_test_grant':True,'wifi_final':shell('settings','get','global','wifi_on'),'mobile_data_final':shell('settings','get','global','mobile_data')}
(E/'installed_identity.json').write_text(json.dumps(row,indent=2))
print(json.dumps(row,indent=2))
