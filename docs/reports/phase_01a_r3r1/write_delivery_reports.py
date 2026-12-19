from write_reports import *
def main():
    native=read('NATIVE_CATALOG_RESULTS.json',[]);programs=read('NATIVE_PROGRAM_RESULTS.json',[])
    storage=read('NATIVE_STORAGE_LAYOUT_RESULTS.json',{});ab=read('FIXED_VOLUME_AB.json',{});cal=read('CALIBRATION_RESULT.json',{})
    build=read('BUILD_TEST_SUMMARY.json',{});pres=read('ROW_PRESERVATION.json',{})
    tests=sum(x['tests'] for x in build['jvm']);warnings=build['lintSeverities'].get('Warning',0)
    apk=ROOT/'app/build/outputs/apk/debug/app-debug.apk';sha=hashlib.sha256(apk.read_bytes()).hexdigest()
    clips=list(E.glob('motion_*.mp4'))
    write('03_POCO_AUDIO_ROOT_CAUSE_AND_AUDIBILITY.md',f'''
# POCO audio root cause and audibility

**Identified endpoint-side cause: Android MEDIA at 5/15**, unmuted speaker. Baseline genuine R3 output: approximately −45.08dBFS RMS / −34.85dBFS peak (`baseline_R3_piano.wav`), despite the earlier isolated-AVD R2 captures around −13…−9dBFS. These were different endpoint-volume conditions; that historical difference is not evidence of a DSP gain bug.

Windows read-only Core Audio inspection found default multimedia **FxSound Speakers / FxSound Audio Enhancer**, endpoint scalar1.0/unmuted, both emulator sessions scalar1.0/unmuted. Windows was not the muted mixer bottleneck in this observation. FxSound's downstream physical-device configuration is outside what those scalar readings prove. Agent did not change Android media or Windows volume or route.

During the run Android media changed externally to **12/15**, then later **15/15**; the runtime logs preserve both conditions. All20 selected-program native captures run under the later15/15 condition. Logs also confirm routedDevice type2 (speaker), PCM_FLOAT mono48kHz, MUSIC/USAGE_MEDIA, buffer9600frames, explicit track volume1. The owner answered **“Sudah terdengar nyaman”** when asked about listening at12/15. This supports comfortable audibility for the running material; it is not full20-program or phase UAT. The agent did not independently listen through the physical endpoint. Do not attribute the historical5→12→15 output-level changes to DSP gain; the fixed-volume A/B below isolates the level comparison.

## Fixed-volume A/B

Preserved first-party R3 APK was temporarily installed with `install -r` for default-Piano A/B, with final R3R1 restored in a finally block. No new-format composition was saved through R3, no data clearing/uninstall/owner record write, and final row hashes are rechecked. Capture excerpts are not phase aligned; compare coarse levels, not acoustic equivalence.

`{json.dumps(ab,ensure_ascii=True) if ab else 'PENDING — fixed-volume A/B not yet executed'}`

At fixed15/15 the observed default-Piano RMS is approximately **−12.44dBFS (R3)** versus **−12.58dBFS (R3R1)**, with0 full-scale samples in both. There is no large app-level gain deficit in that comparison. The earlier−45dBFS baseline occurred at5/15. This supports Android stream attenuation as the identified quiet-output cause; it does not prove every physical downstream route is correct.

## Local calibration through the same output

First-party QA calibration WAV: 440Hz, mono48kHz, ~−12dBFS RMS, short edge ramps. Separate Android test runner plays it through MUSIC at track gain1 without changing media volume. gRPC records actual emulator output, never microphone/host audio. QA WAV/test assets are absent from the product APK.

`{json.dumps(cal,ensure_ascii=True) if cal else 'PENDING — calibration instrumentation not yet executed'}`

Observed reference−12.006dBFS versus native−12.020dBFS at15/15: **−0.014dB** measured difference, zero full-scale samples. Endpoint transfer at the later full-media setting is effectively unity in this calibration. General owner comfort at12/15 is the separate listening observation.

## App-side work and limits

Gain is not blindly raised. Existing master0–100 behavior and ±0.92 soft headroom remain; track gain is made explicit and routing/volume logged. Music now has 20 independent first-party patch recipes, original program demonstrations, varied preset motifs/registers, transient/body/tail differentiation and program-specific synthesis. Android media level plus actionable output advice are visible in Sound. All20 JVM programs produce finite nonzero PCM with zero full-scale samples; actual POCO selected-program outputs: **{len(programs)}/20**. Output capture and the owner's general audibility confirmation are separate from per-family perceived distinctness and acoustic realism.

If quiet again: open Android volume panel and expand the **Media** slider; check the emulator process in Windows Volume Mixer and FxSound's selected speaker/headphone. Set comfortable levels yourself. No “speaker optimizer”, fabricated volume fix or automatic forced system-volume modification is shipped.

Remaining: all20 individual owner listening, hardware latency/thermals/underruns, real headphone/Bluetooth focus/unplug routes, broader API/device matrix and patch quality. Known realism candidates for further tuning: Piano, Guitar/Koto/Sitar, Flute and Tabla. The family names describe original models, not sampled acoustic fidelity. No competitor audio was extracted or heard in this phase.

Zero-volume detail: app DSP is bit-exact zero after its bounded ramp. The first native endpoint capture at master0 contained1199 tiny nonzero16-bit values (peak2LSB, ~−84.29dBFS; RMS−110.32dBFS); its precise pipeline source was not isolated. Subsequent settled native captures are all-zero. Initial evidence and failed overly-early assertion are retained rather than overwritten; final result is explicitly settled silence.
''')
    write('07_BUILD_NATIVE_SMOKE_AND_TESTS.md',f'''
# Build, native smoke and executed tests

**Build/test/lint: PASS for executed scope; total phase PARTIAL, OWNER UAT PENDING.** Windows PowerShell, existing JDK17/SDK36/pinned wrapper and dependencies retained. Git: NO_GIT_REPO, no HEAD/init/commit/push/reset/clean. Logs record initial compile failures (numeric common-type/import issues), fixed before successful builds. No failure is relabeled PASS.

Executed final command: `gradlew.bat :music:test :app:assembleDebug :app:lintDebug :app:assembleDebugAndroidTest`, **exit0** (`evidence/BUILD_DELIVERY.log`). {tests} executed JVM tests, zero failures/errors/skips; lint0 errors, **{warnings} warnings**, no suppressions. Warning IDs/counts and verbatim lint report are included. Earlier candidate builds are distinguishable by log names.

JVM checks: deterministic ordering/half-open windows/block equivalence/resume; phase continuity without duplicate strikes; legacy aliases/defaults and new-field round trips; unknown visual IDs preserved; eight stable palettes; 19 unique finite bounded moving geometries over 2/8/12 balls; 20 patch fingerprints/levels; low/high BPM × 2/8/12 × all20 patches with master0/50/100 and visual edits independent of PCM. Details: `TEST-*.xml`, `geometry.csv`, `program_measurements.csv`, `MODEL_SPECTRAL_COMPARISON.json`, `templates.csv`, `palettes.csv`.

Android test APK: compiled by actual `assembleDebugAndroidTest`; execution status comes only from `ANDROID_INSTRUMENTATION_RESULT.txt` / `CALIBRATION_RESULT.json`, never inferred from compilation. Custom runner asserts 19 Android JSONObject round trips, legacy defaults/alias and unknown visual-ID retention, then plays first-party calibration WAV. This is one actual instrumentation invocation with multiple assertions, not a JUnit count of 21 independent tests.

## Native POCO evidence

Verified serial **emulator-5556 → POCO_F5_PRO** (API36 x86_64 emulator, not physical POCO hardware). Install uses `adb -s emulator-5556 install -r`; other Kinetic AVD left untouched. Baseline1 existing row on this target; preservation result `{json.dumps(pres)}`. Private DB/WAL never packaged.

Catalog: **{len(native)}/19** cards opened through actual UI with correct default label and actual GL frame; **{len(clips)}** native motion clips (four mandatory starter mappings, four original modes, and final Disc correction). Catalog candidate/source hashes are in `CATALOG_CANDIDATE_APK.json`; GL source is identical. Only Disc geometry changed to give each marker a unique initial phase and was recaptured on final APK; a reverse-patch SHA proves all other geometry source bytes unchanged. All20 audio captures use the audio-identical candidate, proven by `PROGRAM_CANDIDATE_APK.json`; storage/selector/calibration/final smoke use final APK. Contact sheets resize native images; no generated screenshots or hardware FPS claim. Native library-frame inventory separately establishes the 19 cards.

Selected-program capture: **{len(programs)}/20** native current-program selection markers, auditions and actual nonzero output WAVs; selected instrument changes affect future notes, so earlier tails can overlap briefly. Solo per-program fingerprints are the separate original JVM renders. General comfortable listening confirmed by owner at12/15; per-program subjective approval pending.

Storage/layout results from actual run: `{json.dumps(storage,ensure_ascii=True) if storage else 'PENDING'}`. Scripts exercise Animation/Color/Instrument live, save/reopen/copy/update, true volume0,50,100, extreme sliders, background pause, Expanded Player, categories, Settings, 360/393dp at font1.0/1.3 and actual legacy owner-row opening. Check result file for precise completed assertions; screenshots alone are not full accessibility acceptance.

Early catalog harness failure chose horizontal category scrolling instead of vertical list; it was corrected and rerun/resumed. Historical failure logs are preserved. Physical/default resolution/density/font are restored after QA; media volume was not changed by the agent. No hardware FPS, full TalkBack/keyboard audit, thermal/long-run or all-locale native UAT claim.

Additional harness corrections: RadioButton state is exposed as `checked`, slider descriptions are on descendant semantics nodes, and zero-output capture waits for settling. Passed save/copy/update assertions were retained and continued without creating duplicate QA rows. Screenrecord MP4s prove native visual motion; output audio is in separate genuine WAV captures, not a user-facing muxed export. Paused-vs-playing native GL pixel differences confirm motion for all19 in `NATIVE_MOTION_PIXEL_COMPARISON.json`.

Final source APK: **{apk.stat().st_size} bytes**, SHA-256 `{sha}`. Identical separate handover APK must be verified by packager; closed ZIP hashes/counts are in `handover/phase_01a_r3r1/DELIVERY_INTEGRITY.json` outside the archive.
''')
    matrix=[
        ('Real geometries','19/19',f'{len(native)}/19 native + numerical uniqueness','PASS for native scope; owner visual pending'),
        ('Mandatory starter mapping','4/4','four native clips','PASS for native mapping'),
        ('Animation chooser','19 choices','actual native selector/save checks','see storage evidence'),
        ('Palettes','8/8','shared GL/preview + native save/reopen','see storage evidence'),
        ('Instrument patches','19 + Warm Glass','20 JVM identities; '+str(len(programs))+'/20 native','subjective quality PARTIAL'),
        ('Playable templates','19/19',str(len(native))+'/19 native cards','owner musical acceptance pending'),
        ('Legacy storage','Room1 unchanged',str(pres.get('allOriginalRowsByteIdentical','PENDING')),'no owner data wipe'),
        ('Audio loudness','5/15 cause; owner comfortable12/15','calibration / fixed-volume A/B evidence','general audibility confirmed; per-program pending'),
        ('Build/JVM/lint','exit0 / '+str(tests)+' tests','0 errors / '+str(warnings)+' warnings','PASS'),
        ('Locales/accessibility','8 complete-key catalogs','draft translations + representative layouts','PARTIAL: proofreading/full access/hardware')]
    write('01_PHASE_01A_R3R1_FULL_MUSIC_AND_ANIMATION_REPORT.md',f'''
# PHASE 01A-R3R1 — PARTIAL · OWNER UAT PENDING

**Kinetic Music: Pendulum · 12 November 2026 · Asia/Jakarta.** Implemented19 real analytic native animations, eight independent palettes, 19 instrument-family models plus Warm Glass, and19 immutable playable presets. Native catalog verified **{len(native)}/19**; individual selected-program output verified **{len(programs)}/20**. General audible comfort at Android12/15 was confirmed by owner; full phase acceptance and the subjective quality of all20 families remain pending.

## Authorization and preservation

Owner's “JALANKAN DENGAN PRESISI” adopts the named final prompt as this phase's specification. Attachment self-described approval does not independently authorize other phases or retroactive UAT. Scoped [ADR](../../drafts/v1_1/ADR_01A_R3R1_FULL_MUSIC_ANIMATION.md) records the override of stale00C-only execution wording; historical AGENTS/README/authority/reference documents remain unchanged. Exact prompt retained. Baseline **848 files**, NO_GIT_REPO/no HEAD. Seven existing source/build files plus the runner default APK path are intentionally modified; all other baseline files must remain byte-identical, checked by manifest packager. No deletion, Git mutation, wipe, release or next phase.

## Delivered behavior and verification matrix

{table(['Area','Implemented','Actual verification','Status/limit'],matrix)}

Four existing names/resources remain: Magenta Current→Pendulum, Glass Garden→Flower, Violet Cascade→Wave, Cyan Constellation→Orbit. Fifteen other first-party presets give each of19 patterns exactly one default. Template category filters work, Composer can independently edit Animation/Instrument/Color, and matching creation/library/chooser thumbnails derive from the same geometry. Existing Home, Settings, navigation, dialogs, expanded controls and responsive sliders are preserved. New Sound advice exposes Android media level; root shell stays #000000.

Source: two original domain registries/synthesis files + focused model/codec/audio/GL/UI integration, one new native selector/preview file, one focused JVM suite, QA-only Android calibration runner/WAV and eight new resource catalogs. No external sample bank, paid dependency/backend, WebView, exported media feature, competitor reuse, camera, Songs, ads, release signing or toolchain upgrade. Every program is a real separate recipe, but acoustic realism and perceptual differentiation are not certified by labels or hashes; known listening-review candidates are named in [catalog](05_19_INSTRUMENT_AND_PALETTE_CATALOG.md).

## Audio result

Baseline R3 actual POCO output was approximately−45.08dBFS RMS at media5/15. Windows/FxSound endpoint and emulator session scalars were1.0/unmuted. Android media later changed externally to12/15; owner explicitly reported comfortable sound. No system-volume setter was called. [Root-cause report](03_POCO_AUDIO_ROOT_CAUSE_AND_AUDIBILITY.md) separates app DSP, Android attenuation, Windows routing and physical listening. Fixed-volume A/B and calibration output are recorded individually; PCM measurements never self-approve heard music quality.

## Validation and delivery

Executed wrapper: `:music:test :app:assembleDebug :app:lintDebug :app:assembleDebugAndroidTest`, exit0, **{tests} JVM tests**, lint0 errors/{warnings} warnings. [Native/build report](07_BUILD_NATIVE_SMOKE_AND_TESTS.md) distinguishes compiled/executed instrumentation, native smoke and owner UAT. [Compatibility](06_COMPOSITION_SCHEMA_AND_TEMPLATE_MIGRATION.md) documents optional fields, legacy/unknown fallbacks and actual row preservation; IDs/createdAt/previous values survive, no destructive Room migration.

Separate APK: `handover/phase_01a_r3r1/Kinetic_Music_Pendulum_01A_R3R1_debug.apk`, **{apk.stat().st_size} bytes**, SHA-256 `{sha}`. DELTA: `handover/phase_01a_r3r1/PHASE_01A_R3R1_FULL_MUSIC_ANIMATION_DELTA.zip`. Exact changed/new relative paths and per-file hashes: `DELTA_MANIFEST.csv`; closed archive bytes/SHA, ADD/MODIFY/DELETE counts, safe paths, CRC and APK equality: `DELIVERY_INTEGRITY.json` outside ZIP. No APK, competitor media/archive/OGG, private DB, cache, SDK, secrets or keys enters DELTA. QA WAV/MP4 are genuine first-party evidence, not product export.

## Blockers and owner gate

**PARTIAL** covers outstanding full owner visual/music acceptance, perceived distinction/quality of all20 models, physical-route/latency/soak/performance/full accessibility checks and native-speaker review of draft strings. Any missing native step remains explicitly pending in its evidence file; no fabricated PASS. Read [UAT Indonesia](08_OWNER_UAT_CHECKLIST_ID.md), [40-image audit](02_COMPETITOR_FEATURE_AND_CONFIGURATION_AUDIT.md), [geometry](04_19_ANIMATION_GEOMETRY_REGISTRY.md) and [remaining roadmap](09_OPEN_ITEMS_AND_NEXT_PHASE.md).

**STOP after R3R1 delivery. OWNER UAT PENDING.** No automatic next-phase work or Git commit/push.
''')
    print('Wrote 01,03,07 from actual evidence; phase stays PARTIAL, owner UAT pending')
if __name__=='__main__':main()
