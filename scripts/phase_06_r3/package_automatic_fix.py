"""Incremental continuous-gesture fix over the owner's exact selected 06-R3 DELTA.

Run from the project root after build/native checks. Raw/private evidence is excluded.
"""
from pathlib import Path, PurePosixPath
import csv
import hashlib
import json
import shutil
import xml.etree.ElementTree as ET
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "docs/reports/phase_06_r3"
EVIDENCE = ROOT / "handover/phase_06_r3/evidence_optional/automatic_trigger_fix"
OUT = ROOT / "handover/phase_06_r3/automatic_trigger_fix"
MODIFIED = [
    "music/src/main/kotlin/com/kineticmusic/pendulum/hand/HandMusic.kt",
    "music/src/test/kotlin/com/kineticmusic/pendulum/hand/HandStrumR3Test.kt",
    "music/src/test/kotlin/com/kineticmusic/pendulum/hand/HandMusicTest.kt",
    "music/src/test/kotlin/com/kineticmusic/pendulum/hand/HandR2Test.kt",
    "app/src/main/java/com/kineticmusic/pendulum/hand/HandStudioController.kt",
    "app/src/main/java/com/kineticmusic/pendulum/hand/HandRecordingMux.kt",
    "app/src/main/java/com/kineticmusic/pendulum/ui/HandMusicScreen.kt",
    "app/src/androidTest/java/com/kineticmusic/pendulum/HandR3Verification.kt",
    "app/src/androidTest/java/com/kineticmusic/pendulum/HandMusicVerification.kt",
] + [f"app/src/main/res/{locale}/strings_hand_strum.xml" for locale in [
    "values", "values-es", "values-de", "values-fr", "values-pt-rBR",
    "values-ja", "values-ko", "values-b+zh+Hant",
]]
ADDED = [
    "docs/reports/phase_06_r3/07_AUTOMATIC_GESTURE_FIX_REPORT.md",
    "docs/reports/phase_06_r3/08_AUTOMATIC_GESTURE_FIX_UAT_ID.md",
    "docs/reports/phase_06_r3/09_OWNER_CONTINUOUS_FINGER_CHORD_ADR.md",
    "scripts/phase_06_r3/package_automatic_fix.py",
]


def info(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
            "crc32": f"{zlib.crc32(data) & 0xffffffff:08x}"}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    before = json.loads((EVIDENCE / "source_before.json").read_text())
    protected = []
    actual_changes = []
    for name, sha in before.items():
        path = ROOT / name
        assert path.is_file(), f"Unapproved removal: {name}"
        if info(path.read_bytes())["sha256"] != sha:
            actual_changes.append(name)
        else:
            protected.append({"path": name, "sha256": sha})
    assert set(actual_changes) == set(MODIFIED), actual_changes
    selected_apk = ROOT / "handover/phase_06_r3/Kinetic_Music_Pendulum_06R3_Intentional_Strum_debug.apk"
    selected_zip = ROOT / "handover/phase_06_r3/PHASE_06_R3_STRUM_AUDIO_WATERMARK_LEAN_DELTA.zip"
    assert info(selected_apk.read_bytes())["sha256"] == "4fa83345d671ab5856e1aecd248e12a5e5b61d19e06e3e643d1d8d4515619822"
    assert info(selected_zip.read_bytes())["sha256"] == "3aad50225554283eb20915e6483e114bf2cbc6870a02c7b4a60a9ce214566434"
    with zipfile.ZipFile(selected_zip) as baseline:
        for name in baseline.namelist():
            if name not in MODIFIED:
                assert (ROOT / name).read_bytes() == baseline.read(name), name

    rows = []
    for action, names in [("MODIFY", MODIFIED), ("ADD", ADDED)]:
        for name in names:
            kind = "REPORT" if name.startswith("docs/") else "PACKAGING_TOOL" if name.startswith("scripts/") else "TEST" if "/test/" in name or "/androidTest/" in name else "RESOURCE" if "/res/" in name else "SOURCE"
            rows.append({"path": name, "action": action, "classification": kind,
                         **info((ROOT / name).read_bytes()), "reason": "Owner-authorized continuous automatic finger chords, 06-R3 only"})
    rows.sort(key=lambda row: row["path"])
    manifest = REPORT / "AUTOMATIC_FIX_MANIFEST.csv"
    with manifest.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    integrity = REPORT / "AUTOMATIC_FIX_INTEGRITY.json"
    integrity.write_text(json.dumps({"phase": "06-R3", "baseline": "Owner selected exact prior 06-R3 DELTA; apply it first, then this incremental DELTA",
        "ownerGate": "PENDING", "counts": {"ADD": len(ADDED), "MODIFY": len(MODIFIED), "DELETE": 0},
        "manifest": info(manifest.read_bytes()), "payload": rows, "unchangedSourceAndSchemas": protected,
        "metadataRule": "CSV and integrity JSON are additional members; external delivery verifies their hashes; no recursive self-hash",
        "originalSelectedApkAndDeltaUnchanged": True, "approvedRemovals": []}, indent=2) + "\n", encoding="utf-8")
    names = [row["path"] for row in rows] + [manifest.relative_to(ROOT).as_posix(), integrity.relative_to(ROOT).as_posix()]
    archive = OUT / "PHASE_06_R3_CONTINUOUS_GESTURE_FIX_LEAN_DELTA.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name in sorted(names):
            z.write(ROOT / name, name)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert len(z.namelist()) == len(set(name.lower() for name in z.namelist()))
        assert set(z.namelist()) == set(names)
        for name in names:
            p = PurePosixPath(name)
            assert not p.is_absolute() and ".." not in p.parts and ":" not in name and "\\" not in name
            assert z.read(name) == (ROOT / name).read_bytes()
        for row in rows:
            assert info(z.read(row["path"]))["sha256"] == row["sha256"]

    apk = OUT / "Kinetic_Music_Pendulum_06R3_Continuous_Gesture_debug.apk"
    shutil.copyfile(ROOT / "app/build/outputs/apk/debug/app-debug.apk", apk)
    native_assets = []
    with zipfile.ZipFile(selected_apk) as old, zipfile.ZipFile(apk) as new:
        for name in old.namelist():
            if name.startswith("lib/") or name.endswith("hand_landmarker.task"):
                assert old.read(name) == new.read(name), name
                native_assets.append(name)
    suites = [ET.parse(path).getroot() for path in (ROOT / "music/build/test-results/test").glob("TEST-*.xml")]
    tests = {k: sum(int(s.attrib.get(k, 0)) for s in suites) for k in ["tests", "failures", "errors", "skipped"]}
    assert tests["tests"] > 100 and tests["failures"] == tests["errors"] == 0
    native = json.loads((EVIDENCE / "native_continuous_ready.json").read_text())
    assert native["status"].startswith("PASS") and native["activation"] == "STABLE_FINGER_POSE_OWNER_OVERRIDE"
    ui = json.loads((EVIDENCE / "native_continuous_ui.json").read_text())
    assert ui["status"].startswith("PASS") and len(ui["matrix"]) == 4
    audio = native["audio"]
    assert audio["underruns"] == audio["writeErrors"] == audio["handRejected"] == 0
    assert audio["handEnqueueToPcmRender"]["p95Ms"] < 100
    assert audio["handAccompanimentAttacks"] == 0
    installed = json.loads((EVIDENCE / "installed_final.json").read_text())
    assert installed["sha256"] == info(apk.read_bytes())["sha256"]
    focused = json.loads((EVIDENCE / "native_fullscreen_save.json").read_text())
    assert focused["status"].startswith("PASS") and focused["fullscreenStartStopSave"]
    assert focused["savedMediaDecoded"] and focused["deleteCancelPreservesRecording"]
    assert focused["confirmedDeleteRemovedOnlyQaRecording"] and focused["preexistingRecordingsExact"]
    delivery = {"phase": "06-R3", "status": "PARTIAL", "ownerGate": "PENDING", "activation": "STABLE_FINGER_POSE_OWNER_OVERRIDE",
        "apk": {"path": str(apk), **info(apk.read_bytes())}, "delta": {"path": str(archive), **info(archive.read_bytes())},
        "payloadCounts": {"ADD": len(ADDED), "MODIFY": len(MODIFIED), "DELETE": 0},
        "metadata": {p.relative_to(ROOT).as_posix(): info(p.read_bytes()) for p in [manifest, integrity]},
        "integrity": {"zipCrc": True, "duplicatePaths": False, "pathTraversal": False, "manifestMembership": True,
            "allPayloadHashes": True, "unchangedSourceAndSchemas": len(protected), "nativeAndModelEntriesExact": len(native_assets),
            "originalSelectedArtifactsUnchanged": True},
        "validation": {"JVM": tests, "nativeAutomaticCases": len(native["syntheticAutomaticChecks"]), "playChordInvocations": native["playChordInvocations"],
            "syntheticChordCommandsRendered": sum(e["kind"] == 1 for e in audio["handTimeline"]),
            "enqueueToPcm": audio["handEnqueueToPcmRender"], "poseConfirmationMs": 120, "acousticLatency": "NOT_MEASURED",
            "underruns": audio["underruns"], "writeErrors": audio["writeErrors"], "accompanimentAttacks": audio["handAccompanimentAttacks"],
            "nativeUiCases": ui["matrix"], "ownerRowsExact": native["ownerRowsExact"] and ui["ownerRowsExact"]},
        "evidenceOutsideDelta": str(EVIDENCE), "git": "NO_GIT_REPO", "prohibitedOperationsPerformed": []}
    delivery["physicalInstall"] = installed
    delivery["focusedFinalUiValidation"] = focused
    delivery["validationBoundaries"] = {
        "finalApk": "Build/install plus focused real Fullscreen Start/Stop/Save/media decode/gallery/cancel/confirm QA delete; 393 dp font 1.3",
        "coreGestureNativeAndUiMatrix": "Measured before the final Fullscreen record/library UI additions; gesture/audio source unchanged thereafter",
        "JVM": "114 pure music-module tests passed; music source unchanged after that run; not repeated per owner",
        "lint": "0 errors / 88 warnings before final Fullscreen/gallery additions; not repeated per owner request to finish after focused Save test",
        "opticalOwner": "Owner confirmed automatic chord changes before final recording/library UI additions; no overall acceptance claim",
    }
    (OUT / "DELIVERY_INTEGRITY.json").write_text(json.dumps(delivery, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: delivery[k] for k in ["apk", "delta", "payloadCounts", "integrity"]}, indent=2))


if __name__ == "__main__":
    main()
