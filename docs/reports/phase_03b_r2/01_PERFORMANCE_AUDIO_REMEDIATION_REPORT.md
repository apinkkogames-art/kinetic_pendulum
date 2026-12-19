# PHASE 03B-R2 — PARTIAL · OWNER UAT PENDING

Kinetic Music: Pendulum · 13 November 2026 · Asia/Jakarta.

Audio render headroom improves materially; the 60 Hz animation gate remains unmet.
Do not describe the owner’s audible crackle or smooth-animation complaint as fully
resolved. No physical-device/Windows-speaker listening acceptance is available.

## Authorization and protected baseline

Owner explicitly confirmed **“Ya, otorisasi PHASE 03B-R2 saja”** after the conflict
with the old 00C-only AGENTS/README/authority was identified. The attachment supplies
the scope; its embedded BEGIN directive was not treated as independent permission.
See PHASE_AUTHORIZATION.json. Historical authority files remain unchanged.
Baseline: NO_GIT_REPO, 2,632 hashed non-generated files, three saved owner records.
Installed R1 SHA-256 matched the delivered R1 APK exactly. No Git mutation,
uninstall, clear-data, wipe, snapshot rollback, global volume change or owner-row
edit was performed. Final preservation proofs cover original files and full rows.

## Delivered source changes

- `InstrumentPrograms.kt`: remove Math.floor from bounded per-sample table lookups;
  cache the age-dependent pitch excursion; skip expired/fully gated voices and
  silent mixing. Scheduling, phase, note ages, 48 voices and 16 steal slots remain.
  The integer-lookup change retains identical PCM hashes for all 20 program probes
  against the preceding R2 candidate. All 20 patch recipes match delivered 03A.
- Shared output stage: linear gain 0.80 below output magnitude 0.80; a smooth guard
  approaches 0.92 above that. The previous always-active 0.92*tanh stage adds
  4.1188% harmonics in the documented 1 kHz normal-level probe; the new float stage
  stays below the test’s 0.0001% threshold. Fundamental peak is approximately
  0.600 versus 0.608 previously. This is not a transparent lookahead limiter;
  overload distortion remains possible and intentional sonic changes need A/B UAT.
- `AudioEngine.kt`: bounded render/write/CPU/peak statistics, no per-edit debug log,
  checked writes and safer disconnected-track teardown. A measured ~91 ms buffer
  candidate produced 78 stress underruns and was rejected. The 200 ms candidate
  before the lookup fix still produced seven. Final startup reserve is 200 ms,
  capacity 250 ms; it grows only after an observed underrun. No growth was needed
  in the final 14-case run. JSON/sorting occurs only after pause, outside PCM work.
- `KineticGlScene.kt`: cached guide/circle geometry and interleaved colored batches
  reduce typical 132–156 draws to three. All 19 formulas and palette definitions
  remain unchanged. Native GLES readback validates all 19 patterns and eight palettes.
- `PendulumSurface.kt`: display Choreographer requests, no fixed 60 Hz cap or busy
  loop, no repeated paused-scene draws, explicit callback pause/resume/detach handling.
  Poses still derive from the consumed audio timeline. No accumulated frame clock.
- Build version is 03B-R2; focused JVM and debug-only native verification are added.

## Measured result and limits

Final GL+Sitar stress render p95: 3.16–3.54 ms versus the 10.67 ms
512/48k budget. All 14 final eight-second windows and whole-track diagnostics show
zero underruns, partial writes and write errors. This is bounded evidence, not a
ten-minute or physical-device audio-quality certification.

Four primary patterns: R1 9.17–9.32 GL callbacks/s;
final 8.76–9.61. **No sustained FPS improvement is demonstrated.**
A separate four-second trace contains long GL swap/dequeue and system-compositor
present waits (roughly 90–100 ms medians). It includes transitions/profiling overhead;
it supports an emulator presentation-path limitation, not a proven Windows/NVIDIA
root cause or permission to change the owner’s emulator/driver settings.

Idle GL callbacks over two seconds: 19 → 0.
One accessible slider action to completed GL callback: 71.95
→ 18.75 ms. N=1 per build; no percentile or photon claim.
Expanded player, surface pause/resume, preview/editor return and actual background
pause/no-autoresume pass the final native smoke assertions.

Media volume was already 15/15 and remained so. Raw PCM and output-only emulator
captures have zero full-scale samples; physical speaker/headphone and Windows
endpoint distortion remain NOT MEASURED. Packet-alignment comparisons are explicitly
INCONCLUSIVE; they do not certify dropout absence or live drift.

## Compatibility and gate

42 JVM tests pass, lint has zero errors/69 unchanged warnings. Edited 30s WAV/15s
MP4 and procedural export regressions execute through production controllers.
Same PcmSynth/output stage feeds live, Song Preview, WAV and MP4; musical content,
event timing and exact same-build WAV parity are retained. Historical PCM hashes
intentionally change with the common output stage. Score/editor/codec/Room schema,
12 arrangements, 19 Templates, 20 recipes, eight palettes, languages and assets are
preserved. Two test-created Room UUIDs are cleaned by the reused editor runner;
the three original owner rows retain their exact full-row digests.

Current mode is **Single Instrument with polyphonic note layers**. Independent
instruments per layer are a future design proposal only; see report 03.

PASS: executed build/JVM/native/catalog/storage assertions and lean-package checks.
PARTIAL: 60 Hz pacing gate, audible output acceptance, physical route/thermal/long
soak, comfortable-MEDIA/headphone comparisons and owner UAT. See reports 02/04/05/06.
No 03C, camera, monetization or release work is authorized. STOP at owner gate.
