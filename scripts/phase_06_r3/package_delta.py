"""Package the authorized 06-R3 delta; raw/private evidence and APK never enter it.
Run with Python 3 from the project root, after validation/report completion.
"""
from pathlib import Path, PurePosixPath
import csv
import hashlib
import io
import json
import shutil
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "docs/reports/phase_06_r3"
OUT = ROOT / "handover/phase_06_r3"
BASELINE = OUT / "evidence_optional/BASELINE_FILES.json"
APK_NAME = "Kinetic_Music_Pendulum_06R3_Intentional_Strum_debug.apk"
ZIP_NAME = "PHASE_06_R3_STRUM_AUDIO_WATERMARK_LEAN_DELTA.zip"

def digest(data):
    return hashlib.sha256(data).hexdigest()

def metadata(path):
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": digest(data), "crc32": f"{zlib.crc32(data) & 0xffffffff:08x}"}

def allowed(name):
    exact = {
        "app/build.gradle.kts",
        "app/src/main/java/com/kineticmusic/pendulum/audio/AudioEngine.kt",
        "app/src/main/java/com/kineticmusic/pendulum/ui/HandMusicScreen.kt",
        "app/src/main/java/com/kineticmusic/pendulum/video/NativeMp4Renderer.kt",
        "app/src/main/java/com/kineticmusic/pendulum/video/ExportSignature.kt",
        "app/src/androidTest/AndroidManifest.xml",
        "app/src/androidTest/java/com/kineticmusic/pendulum/HandMusicVerification.kt",
        "app/src/androidTest/java/com/kineticmusic/pendulum/HandR3Verification.kt",
        "music/src/main/kotlin/com/kineticmusic/pendulum/music/HandPcmSynth.kt",
    }
    return (name in exact
        or name.startswith("app/src/main/java/com/kineticmusic/pendulum/hand/")
        or name.startswith("music/src/main/kotlin/com/kineticmusic/pendulum/hand/")
        or name.startswith("music/src/test/kotlin/com/kineticmusic/pendulum/hand/")
        or (name.startswith("app/src/main/res/values") and name.endswith("/strings_hand_strum.xml"))
        or name.startswith("docs/reports/phase_06_r3/")
        or name == "scripts/phase_06_r3/package_delta.py")

def classification(name):
    if name.startswith("docs/"): return "REPORT"
    if name.startswith("scripts/"): return "PACKAGING_TOOL"
    if "/androidTest/" in name or "/test/" in name: return "TEST"
    if "/res/" in name: return "RESOURCE"
    if name.endswith(".gradle.kts"): return "BUILD"
    return "SOURCE"

def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    before = json.loads(BASELINE.read_text(encoding="utf-8"))
    candidates = set(before)
    for folder in ["app/src", "music/src", "docs/reports/phase_06_r3", "scripts/phase_06_r3"]:
        candidates.update(p.relative_to(ROOT).as_posix() for p in (ROOT/folder).rglob("*") if p.is_file())
    meta_names = {"docs/reports/phase_06_r3/DELTA_MANIFEST.csv", "docs/reports/phase_06_r3/DELTA_INTEGRITY.json"}
    rows = []
    protected = []
    for name in sorted(candidates - meta_names):
        path = ROOT/name
        if not path.is_file():
            raise RuntimeError(f"Unauthorized baseline removal: {name}")
        info = metadata(path)
        old = before.get(name)
        if old and old["sha256"] == info["sha256"]:
            protected.append({"path": name, "sha256": info["sha256"]})
            continue
        if not allowed(name):
            raise RuntimeError(f"Change outside approved scope: {name}")
        rows.append({"path": name, "action": "MODIFY" if old else "ADD", "classification": classification(name),
            **info, "reason": "PHASE 06-R3 and direct owner gesture/fullscreen/accompaniment additions"})
    manifest = REPORT/"DELTA_MANIFEST.csv"
    with manifest.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["path", "action", "classification", "bytes", "sha256", "crc32", "reason"])
        writer.writeheader(); writer.writerows(rows)
    counts = {kind: sum(r["action"] == kind for r in rows) for kind in ["ADD", "MODIFY", "DELETE"]}
    inner = {
        "phase": "06-R3", "ownerGate": "PENDING", "git": "NO_GIT_REPO",
        "payloadCounts": counts, "approvedRemovals": [], "protectedBaselineFilesExact": protected,
        "manifest": metadata(manifest), "payload": rows,
        "metadataRule": "CSV describes payload. CSV and this JSON are additional members with hashes verified by external DELIVERY_INTEGRITY.json; no recursive self-hash.",
        "exclusions": ["APK", "raw/private QA evidence", "unchanged source/assets/native libraries/models", "build/cache/SDK", "secrets/user databases"],
    }
    (REPORT/"DELTA_INTEGRITY.json").write_text(json.dumps(inner, indent=2)+"\n", encoding="utf-8")
    names = [r["path"] for r in rows] + sorted(meta_names)
    archive = OUT/ZIP_NAME
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name in sorted(names): z.write(ROOT/name, name)
    with zipfile.ZipFile(archive) as z:
        listed = z.namelist()
        assert len(listed) == len(set(n.lower() for n in listed)) == len(names)
        assert set(listed) == set(names)
        assert z.testzip() is None
        for name in listed:
            p = PurePosixPath(name)
            assert not p.is_absolute() and ".." not in p.parts and ":" not in name and "\\" not in name
            assert z.read(name) == (ROOT/name).read_bytes()
        for row in rows:
            assert digest(z.read(row["path"])) == row["sha256"]
            assert f"{z.getinfo(row['path']).CRC:08x}" == row["crc32"]
    source_apk = ROOT/"app/build/outputs/apk/debug/app-debug.apk"
    apk = OUT/APK_NAME
    shutil.copyfile(source_apk, apk)
    result = {"phase": "06-R3", "ownerGate": "PENDING", "apk": {"path": str(apk), **metadata(apk)},
        "delta": {"path": str(archive), **metadata(archive)}, "payloadCounts": counts,
        "metadataMembers": {n: metadata(ROOT/n) for n in sorted(meta_names)},
        "integrity": {"zipCrc": True, "duplicateCaseInsensitivePaths": False, "pathTraversal": False,
            "manifestMembership": True, "allPayloadHashesAndCrc": True, "unchangedBaselineFiles": len(protected), "deletedFiles": 0},
        "privateEvidenceOutsideDelta": str(OUT/"evidence_optional")}
    (OUT/"DELIVERY_INTEGRITY.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
