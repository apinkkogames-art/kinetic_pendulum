"""Prepare the release handover; preserve failed runtime assertions honestly."""
from pathlib import Path, PurePosixPath
from collections import Counter
import csv, hashlib, json, os, shutil, subprocess, zipfile
import xml.etree.ElementTree as ET

R = Path(__file__).resolve().parents[2]
H = R / 'handover/fix_appopen_r4'
E = H / 'evidence_optional'
D = R / 'docs/reports/fix_appopen_r4'
SDK = Path(os.environ['LOCALAPPDATA']) / 'Android/Sdk/build-tools/36.0.0'

def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()

def info(p): return dict(path=str(p), bytes=p.stat().st_size, sha256=sha(p))

def read(p):
    b = p.read_bytes()
    return b.decode('utf-16' if b.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig', errors='replace')

def result(name):
    return next(json.loads(line) for line in read(E / name).splitlines() if line.startswith('{'))

def write(p, value): p.write_text(json.dumps(value, indent=2), encoding='utf-8')

def main():
    verification = json.loads((H / 'AAB_VERIFICATION.json').read_text())
    assert verification['status'] == 'TECHNICAL_AAB_PASS'
    artifacts = verification['artifacts'].copy()
    for value in artifacts.values(): assert info(Path(value['path'])) == value
    tests = {}
    for module, variant, expected in [('app', 'Debug', 103), ('app', 'Release', 103), ('music', 'Debug', 137)]:
        count = Counter()
        task = f'test{variant}UnitTest' if module == 'app' else 'test'
        for p in (R / f'{module}/build/test-results/{task}').glob('TEST-*.xml'):
            root = ET.parse(p).getroot()
            for k in ['tests', 'failures', 'errors', 'skipped']: count[k] += int(root.get(k, '0'))
        assert count['tests'] >= expected and count['failures'] == count['errors'] == 0, (module, variant, count)
        tests[f'{module}_{variant}_jvm'] = dict(count)
    for name in ['actual_aab_api30_songs.txt', 'actual_aab_api30_hand.txt',
                 'optimized_appopen_lifecycle_retry.txt', 'final_api30_core.txt',
                 'api30_songs_preview_retry.txt']:
        tests[name] = result(name)
    assert tests['actual_aab_api30_songs.txt']['status'] == 'PASS_EXECUTED_UI_ASSERTIONS'
    assert tests['optimized_appopen_lifecycle_retry.txt']['status'] == 'PASS_EXECUTED_APP_OPEN_LIFECYCLE'
    derived = E / 'release40_from_aab.apk'
    assert tests['actual_aab_api30_songs.txt']['installed_apk_sha256'] == sha(derived)
    tests['overall'] = 'PARTIAL_LEGACY_HAND_AND_PLAYBACK_DEVICE_UAT_PENDING'
    tests['owner_gate'] = 'INTERNAL_TESTING_PENDING'
    write(H / 'TEST_SUMMARY.json', tests)

    qa = H / 'Kinetic_Pendulum_Melody_2.4.8_40_QA.apk'
    shutil.copy2(R / 'app/build/outputs/apk/debug/app-debug.apk', qa)
    badging = subprocess.check_output([str(SDK / 'aapt2.exe'), 'dump', 'badging', str(qa)], text=True, encoding='utf-8', errors='replace')
    xml = subprocess.check_output([str(SDK / 'aapt2.exe'), 'dump', 'xmltree', str(qa), '--file', 'AndroidManifest.xml'], text=True, encoding='utf-8', errors='replace')
    assert "name='com.akrh.mlb_guide.fixr3qa'" in badging and "versionCode='40'" in badging
    assert 'testOnly(0x01010272)=false' in xml and 'debuggable(0x0101000f)=true' in xml
    with zipfile.ZipFile(qa) as z:
        assert z.testzip() is None
        dex = b''.join(z.read(n) for n in z.namelist() if n.endswith('.dex'))
        for unit in ['9257395921', '2247696110', '1033173712']:
            assert ('ca-app-pub-3940256099942544/' + unit).encode() in dex
        for unit in ['6698919370', '8113457565', '7887445489']:
            assert ('ca-app-pub-2977279147214946/' + unit).encode() not in dex
        for model in ['face_landmarker.task', 'hand_landmarker.task']:
            assert hashlib.sha256(z.read('assets/' + model)).hexdigest() == sha(R / 'app/src/main/assets' / model)
    for executable, args, log in [('apksigner.bat', ['verify', '--verbose', '--print-certs'], 'qa_signature.log'),
                                  ('zipalign.exe', ['-c', '-P', '16', '4'], 'qa_alignment.log')]:
        run = subprocess.run([str(SDK / executable), *args, str(qa)], capture_output=True, text=True, encoding='utf-8', errors='replace')
        assert run.returncode == 0, run.stderr
        (E / log).write_text(run.stdout + run.stderr, encoding='utf-8')
    artifacts['qa_debug_apk'] = info(qa)
    artifacts['actual_aab_derived_apk'] = info(derived)
    write(D / 'ARTIFACTS.json', artifacts)

    baseline = json.loads((E / 'baseline.json').read_text())
    before = baseline['workspace']
    modified = []; preserved = 0
    for relative, data in before.items():
        p = R / relative
        assert p.is_file(), 'Unapproved deletion: ' + relative
        if sha(p) != data['sha256']: modified.append(relative)
        else: preserved += 1
    for p, data in baseline['external_read_only'].items(): assert sha(Path(p)) == data['sha256'], p
    old = R / 'handover/repack_mythic_r2/Kinetic_Pendulum_Melody_2.4.7_39_RELEASE.aab'
    assert sha(old) == '1b1cf8bfece031f77f21249ac9e6aa43b1e70f022878382f93dadb12ba13863a'
    for name, digest in [('Kinetic_Pendulum_Melody_FIX_R3_DEBUG.apk', 'fdf066b6e27aaee73ba0dcb611a57bae72f9de724df2961e72c49360b7cdacaf'),
                         ('Kinetic_FIX_R3_LEAN_DELTA.zip', '5d2f574c08fda8913c329517ea3b7d8c68be22d5d28f0870effb1c7fd535fcdf')]:
        assert sha(R / 'handover/fix_r3' / name) == digest
    with (D / 'EVIDENCE_INDEX.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['path', 'bytes', 'sha256']); writer.writeheader()
        for p in sorted(E.rglob('*')):
            if p.is_file() and 'sdk_cache' not in p.relative_to(E).parts and p.suffix not in ['.apk', '.apks']:
                writer.writerow(dict(path=p.relative_to(R).as_posix(), bytes=p.stat().st_size, sha256=sha(p)))
    ignored = {'build', '.gradle', '.kotlin', '__pycache__', '.git', 'handover'}
    manifest = D / 'DELTA_MANIFEST.csv'; added = []
    for current, dirs, files in os.walk(R):
        dirs[:] = [d for d in dirs if d not in ignored]
        for name in files:
            p = Path(current) / name; rel = p.relative_to(R).as_posix()
            if rel not in before and p != manifest: added.append(rel)
    helper = 'scripts/fix_appopen_r4/preflight.py'
    if helper not in added: added.append(helper); preserved -= 1
    paths = sorted(set(modified + added))
    assert all(p.startswith(('app/', 'music/', 'scripts/fix_appopen_r4/', 'docs/reports/fix_appopen_r4/')) for p in paths), paths
    with manifest.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['path', 'action', 'bytes', 'sha256']); writer.writeheader()
        for p in paths: writer.writerow(dict(path=p, action='MODIFY' if p in modified else 'ADD', bytes=(R / p).stat().st_size, sha256=sha(R / p)))
    archive = H / 'Kinetic_2.4.8_40_LEAN_DELTA.zip'
    members = paths + [manifest.relative_to(R).as_posix()]
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in members: z.write(R / p, p)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and set(z.namelist()) == set(members)
        assert not any(v > 1 for v in Counter(n.casefold() for n in z.namelist()).values())
        for p in z.namelist():
            q = PurePosixPath(p)
            assert not q.is_absolute() and '..' not in q.parts and ':' not in p and '\\' not in p
            assert hashlib.sha256(z.read(p)).hexdigest() == sha(R / p)
    integrity = dict(status='PASS_DELIVERY_INTEGRITY', technical_aab='PASS', runtime='PARTIAL', owner_gate='INTERNAL_TESTING_PENDING',
                     artifacts=artifacts, delta=info(archive), manifest=info(manifest), changes=dict(ADD=len(set(added)), MODIFY=len(set(modified)), DELETE=0),
                     zip_crc='PASS', duplicate_and_traversal='PASS', manifest_membership_and_hashes='PASS',
                     preserved_baseline_files=preserved, external_inputs_unchanged=True, previous_handovers_unchanged=True,
                     git='NO_GIT_REPO', git_operations='NONE', play_uploaded=False)
    write(H / 'DELIVERY_INTEGRITY.json', integrity)
    print(json.dumps(integrity, indent=2))

if __name__ == '__main__': main()
