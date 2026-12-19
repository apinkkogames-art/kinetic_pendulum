# Before/after GL and audio — measured limits

POCO_F5_PRO, verified emulator-5554, API36 x86_64, 1440×3200/density480,
60.000004 Hz reported display. GPU: Android Emulator OpenGL ES Translator,
NVIDIA RTX3060; not a software-GPU or physical-POCO test. MEDIA 15/15 unchanged.
Primary stress: 12 balls, BPM180, delta4, intensity100, Sitar, Master50/100.
Two-second warmup and eight-second sample window per configuration, one run each.
The last two controls use the configurations recorded in BASELINE/POST_METRICS.json.

## GL callback intervals

The debug instrumentation wraps the actual Composer GLSurfaceView renderer on its
GL thread via test-only reflection. Start-to-start intervals include scheduling and
swap backpressure; callback wall cost excludes the subsequent swap. Fixed arrays
avoid per-frame measurement allocation. Nearest-rank p50/p95/p99 are reported.
This measures GL callbacks, not Compose-only gfxinfo and not presentation/photon
times. Over budget means interval > display period +0.5 ms. The rate deficit versus
60 Hz is roughly 84–85%, derived from callback rate; a hardware dropped-frame
counter and actual SurfaceFlinger presentation timestamps are NOT MEASURED.

Proposed 60 Hz gate: p95≤18 ms and <1% intervals >33.33 ms after warmup. **FAIL**
on this route. Three draw calls do not constitute 60 fps evidence.

|Pattern|Master|R1 fps|R2 fps|R2 p50 ms|p95|p99|Over budget %|>33.33 ms %|Underrun Δ|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|pendulum|50|9.32|8.76|121.46|169.63|180.44|100.0|100.0|0|
|pendulum|100|9.23|9.61|92.28|129.00|181.29|100.0|98.7|0|
|flower|50|9.20|8.91|112.95|143.49|171.41|100.0|100.0|0|
|flower|100|9.17|9.24|116.11|131.76|153.63|100.0|100.0|0|
|wave|50|9.20|9.36|98.88|130.28|131.22|100.0|100.0|0|
|wave|100|9.31|9.34|94.65|131.60|212.42|100.0|100.0|0|
|orbit|50|9.31|9.35|89.53|130.48|162.47|100.0|100.0|0|
|orbit|100|9.32|9.28|114.87|131.79|213.99|97.3|97.3|0|
|spiral|50|9.35|9.30|88.79|132.80|215.44|97.3|97.3|0|
|spiral|100|9.35|9.32|98.19|132.21|214.18|98.6|98.6|0|
|lissajous_loom|50|INVALID ID|9.38|96.28|130.94|132.92|100.0|100.0|0|
|lissajous_loom|100|INVALID ID|9.26|96.17|133.37|135.59|100.0|100.0|0|
|pendulum|0|8.44|9.25|98.73|143.46|214.78|100.0|100.0|0|
|orbit (Song)|100|9.35|9.42|100.23|129.22|130.58|100.0|100.0|0|

Baseline “lissajous” was a harness typo resolving to Pendulum: exclude both rows
from matched Lissajous claims. Final uses lissajous_loom and native catalog readback
covers it. The baseline muted control overlapped atrace and recorded nine underruns;
exclude that confounded window from clean baseline audio comparison. Profiling runs
are separate from the final acceptance sample. Original complete numbers, allocation
and GC deltas are retained in BASELINE_METRICS.json and POST_METRICS.json.

Idle callbacks (2s): 19→0. Slider ACTION_SET_PROGRESS→completed GL callback:
71.95→18.75 ms, one observation each. Expanded/player/background assertions pass.
The first smoke attempts failed because the automation addressed a nonclickable
semantic child; final automation addresses its clickable ancestor. No product fix
or disabled assertion was used to hide that harness failure.

## Actual final worker and isolated synth timing

Actual worker ring metrics cover the track after priming, including warmup plus
the GL sample. Baseline actual-worker render/write timing is NOT MEASURED; its
separate isolated synth measurements below must not be relabelled as worker data.
All tracks are float mono48k, blocks512, budget10.6667ms; initial buffer9600 frames
(200ms), capacity12000 (250ms), measured minimum4360. Final growths/underruns/partial
writes/write errors are zero. Blocking-write time is expected backpressure, not
render CPU and not by itself a missed audio deadline. Render CPU is thread CPU
time summed in ms, not total process or host load.

|Case/master|Blocks|Render p50 ms|p95|p99|Render >budget %|Write p95 ms|p99|Render CPU ms|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|pendulum/50|923|2.580|3.538|4.907|0.11|77.851|84.921|2398.8|
|pendulum/100|936|2.586|3.466|4.242|0.00|80.110|83.974|2423.7|
|flower/50|939|2.505|3.229|3.714|0.00|81.083|85.815|2360.1|
|flower/100|938|2.538|3.336|3.848|0.00|80.079|84.804|2388.9|
|wave/50|933|2.503|3.200|3.556|0.00|80.840|85.595|2327.0|
|wave/100|937|2.586|3.370|4.378|0.00|80.223|85.456|2418.2|
|orbit/50|927|2.489|3.209|3.792|0.00|81.360|86.183|2295.0|
|orbit/100|936|2.625|3.385|3.940|0.11|79.202|84.043|2453.3|
|spiral/50|923|2.503|3.196|3.638|0.00|80.662|85.620|2305.8|
|spiral/100|936|2.596|3.339|3.925|0.00|80.331|84.763|2432.6|
|lissajous_loom/50|933|2.509|3.158|3.755|0.00|80.961|85.309|2337.2|
|lissajous_loom/100|921|2.616|3.438|4.574|0.22|77.761|84.113|2394.8|
|pendulum/0|927|0.034|0.120|0.316|0.00|89.523|93.228|49.6|
|orbit Song/100|936|0.163|0.351|0.647|0.00|88.840|92.596|168.5|

Isolated Android-ART synth probes: 15s /720,000 samples, 512-frame blocks except
the final remainder. R1 still renders its paused canvas; R2 suppresses idle GL.
These are foreground instrumentation measurements, not physical latency results.

|Program|Master|R1 render p95 ms|R2 p95|R2 p99|R2 peak|R2 RMS|Full-scale samples|
|---|---:|---:|---:|---:|---:|---:|---:|
|PIANO|0|9.909|0.241|0.553|0.000000|0.000000|0|
|PIANO|50|10.092|2.724|3.009|0.909917|0.233859|0|
|PIANO|100|11.290|2.723|2.982|0.920000|0.445521|0|
|SITAR|0|14.966|0.228|0.461|0.000000|0.000000|0|
|SITAR|50|16.749|2.632|2.835|0.892034|0.219510|0|
|SITAR|100|10.099|2.820|3.123|0.920000|0.423979|0|
|FLUTE|0|9.768|0.205|0.369|0.000000|0.000000|0|
|FLUTE|50|10.813|2.698|2.978|0.757959|0.150486|0|
|FLUTE|100|10.212|2.620|2.830|0.919998|0.299647|0|
|TABLA|0|9.652|0.197|0.433|0.000000|0.000000|0|
|TABLA|50|10.195|2.461|2.763|0.770579|0.173320|0|
|TABLA|100|9.883|2.546|2.833|0.919999|0.343716|0|

Zero master is digitally silent. Four full-master program p95 values improve from
9.88–11.29 ms to 2.55–2.82 ms. In the preceding 200ms candidate, actual stress-worker
p95 was often 11–17ms with seven underruns. Replacing hot Math.floor calls reduces
actual final stress-worker p95 to 3.16–3.54ms; all 20 program PCM probes remain exact.
The rejected ~91ms candidate had 78 underruns and is labelled as optional trial
evidence. Neither rejected candidate is the delivered APK.

## Signal and output route

DSP_TRANSFER_DIAGNOSTICS.json documents the 1kHz stage-only THD comparison and its
limited meaning. Patch noise/FM character is retained; the overload guard can
still add distortion. Peaks below full scale do not prove clean perceived audio.

Eight output-only gRPC captures compare Piano/Sitar, app50/100, MEDIA15/15 on R1/R2.
LOOPBACK_LEVELS.json has actual levels and zero full-scale counts. The historical
capture helper does not retain packet timestamps, and automated PCM alignment is
inconsistent; OUTPUT_PCM_COMPARISON.json is INCONCLUSIVE_TIME_ALIGNMENT. It cannot
establish live drift, sample-contiguous output or absence of route artifacts.
Windows speaker/headphone output, speaker overload, comfortable MEDIA volume and
human listening are NOT MEASURED. Test them manually using checklist05.

TRACE_SUMMARY.json contains a bounded separate trace: long swap/dequeue waits and
system-compositor presentation waits remain. It includes transitions and trace
overhead. Exact Windows/driver causation, physical-device 60Hz, 90/120Hz behavior,
long thermal/GC soak and sustained audible quality remain unverified.
