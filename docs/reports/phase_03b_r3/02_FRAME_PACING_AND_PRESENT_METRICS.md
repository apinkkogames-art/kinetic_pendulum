# Measured pacing, presentation and unresolved historical limit

POCO_F5_PRO verified by AVD name, emulator-5554, API36 x86_64;1440×3200/density480,
current physical display mode60Hz, NVIDIA RTX3060 Android Emulator GL Translator.
No native90/120/144Hz or physical device is available. High-refresh cadence tests
are synthetic JVM tests. Reconnects terminated emulator processes; sessions were
reopened normally, without wiping/config edits. This limits cross-session causation.

Pre-change R2: process-cold and immediate warm runs,2-second warmup plus6 seconds
per case, Pendulum/Flower/Wave,12 balls/BPM180/delta4/intensity100/Sitar/master50/100.
All12 windows give 59.33–60.02 GL callbacks/s and0 underruns.
Historical8.76–9.61FPS is retained from R2 reports; not naturally reproduced now.
Do not attribute the higher current R2 baseline to an R3 code change or proven
GPU/driver/Windows fault. Historical long swap/present waits support a session-
dependent presentation-path limit, not a confirmed vendor root cause.

Final R3 comparable mode windows:12 balls/BPM180/delta4/intensity100/Sitar/master100,
2.2-second warmup plus8 seconds each. Callback start-to-start intervals include
framework swap/scheduling; draw-work cost excludes swap. Long gap means >1.5 target
periods; jitter is p95 absolute difference from target interval, not a hardware
dropped-frame counter. Each configuration is one bounded run.

|Pattern|Selection|Target|Request/s|GL FPS|p50 ms|p95 ms|p99 ms|Long gaps|Underrun Δ|
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
|pendulum|AUTO|60|60.00|60.00|16.68|18.44|19.66|0|0|
|pendulum|FPS_30|30|30.12|29.99|33.41|36.16|38.15|0|0|
|pendulum|FPS_60|60|59.99|59.99|16.71|18.14|18.99|0|0|
|wave|AUTO|60|59.99|60.00|16.72|18.23|19.35|0|0|
|wave|FPS_30|30|29.99|30.00|33.40|36.25|38.89|0|0|
|wave|FPS_60|60|59.99|59.99|16.69|18.68|19.94|0|0|
|lissajous_loom|AUTO|60|59.99|60.01|16.72|18.86|19.41|0|0|
|lissajous_loom|FPS_30|30|30.00|30.00|33.41|35.84|38.48|0|0|
|lissajous_loom|FPS_60|60|59.99|60.02|16.68|18.76|20.46|0|0|


Requests/s are actual app requestRender calls, not proof of presentation. UI GL
samples use independent2-second windows and can differ at boundaries. Pose reads
the same consumed audio timeline; target changes never configure/reset AudioEngine.

Separate4-second atrace windows are deliberately excluded from clean acceptance
metrics. Final per-layer SurfaceFlinger second-column actualPresentTime evidence:

|Target|SF actual-present FPS|p50 ms|p95 ms|Valid timestamps|
|---|---:|---:|---:|---:|
|30|30.00|33.58|37.97|127|
|60|60.01|16.71|18.52|127|


These are compositor-provided presentation timestamps on an emulator, not photon
or physical-device timings. Idle latency dumps retain playback history; their old
intervals are not idle FPS. New idle-present count is recorded separately; the
idle trace contains no GL onDrawFrame/swap work. See PRESENTATION_SUMMARY.json for
GL-thread draw/swap/dequeue p50/p95/max and compositor-present wall-call waits.
GPU execution time is NOT separately measured. Duplicate nested dequeue slices
are API spans, not independently presented frames.

An initial R3 candidate fed getRefreshRate() back after a30 hint: the app-specific
rate became30 while physical mode stayed60, trapping requested60 at30. Corrected
to public current mode refresh; final profile records app30/mode60, then app60/
mode60 and actual60 output. The [AOSP display implementation](https://android.googlesource.com/platform/frameworks/base/+/master/core/java/android/view/DisplayInfo.java)
distinguishes application refresh override from current mode. API hint semantics:
[Android frame-rate guide](https://developer.android.com/media/optimize/performance/frame-rate).

Auto test: injected100ms GL-thread test-only delay gives
8.99FPS, target falls60→30 with Auto retained and honest
limited status; recovery after healthy low windows/cooldown/probe gives
59.95FPS. No sleeps exist in production pacing. The test
does not demonstrate a cure for a natural9FPS emulator path.

Second AVD: EMULATOR_APINK /WAIVED_BY_OWNER. The owner's latest direct instruction
waives further comparison; it is not an acceptance gate. A prior collected attempt
is retained outside DELTA only. See SECOND_AVD.json for the scoped waiver.
Audio worker metrics/underruns are
separate from render scheduling. Full-volume perceived quality remains owner UAT.
