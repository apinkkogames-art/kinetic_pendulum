# PHASE 06-R3 — audio timing and glitch diagnostics

14 November 2026, Asia/Jakarta. Primary hardware: POCO/Xiaomi 24069PC21G, serial df286ab3, Android 16/API 36, SM8635/qcom/pineapple. Emulator results are not substituted for this device. No system volume, GPU, refresh-rate, developer-security, AVD or Windows setting was changed by Codex.

## Proven facts and changes

R2 attacked on stable finger count and re-attacked after key/bank/program changes. Those source paths caused unsolicited CHORD commands; they are removed. R3 separates silent selection, normalized strum, actual held sound and release. A later direct owner override reserves five OPEN fingers for STOP and open-to-fist closure for chord index 5. Short 1–4 classification disagreements no longer immediately erase a valid same-hand stroke; mismatching/uncertain frames cannot attack. Derived gate counters are bounded, with no raw landmarks/images in logs.

Empty `ArrayBlockingQueue` polling previously occurred at each audio sample. It now occurs once per block and when consuming a command. Hand-only attack uses a precomputed eased 8 ms ramp; release uses a precomputed eased 45 ms ramp, without changing canonical Composer instrument recipes. Normal Hand teardown drains a bounded release tail. Focus loss immediately ends ownership safely.

The first physical UI test reproduced an audio-ownership race on camera switching: a draining old track's playing flag established the new controller's interruption guard. The guard now requires matching producer/worker session tokens. Subsequent four-size/font UI matrices completed 20 camera/help/settings cycles. A later fullscreen test initially sampled track-start count before first output initialization; its assertion now waits for actual output before measuring restarts. The product fix and the test-start fence are distinct.

## Physical measurements actually collected

All measurements below use 48 kHz mono float, 512-frame render blocks. A blocking AudioTrack write can intentionally take longer than the 10.67 ms render-block budget; write wait is not DSP CPU time or proof of underrun.

| Executed condition | DSP render p95 | enqueue→PCM render p95 | active buffer / counters |
|---|---:|---:|---|
| Installed R2, 40 rapid synthetic chord commands, 2.4 s | 4.567 ms | not instrumented in R2 | 3,844 frames; underruns 0, errors 0; peak 0.69776 |
| First R3, matching 40-command legacy runner | 5.203 ms | 42.771 ms | 3,844 frames; underruns 0, errors 0; peak 0.69524 |
| R3 low-latency request before clock-origin correction, 180 strikes / 20 programs / volume 60,70,100, ~41.25 s | 2.597 ms | **130.080 ms — failed latency objective** | 1,200 frames; underruns 0, errors 0 |
| Same 180-strike matrix after clock mapping, ~41.20 s | see raw JSON | **21.437 ms** | 1,200 frames; underruns 0, errors 0; peak 0.71639; no growth |
| Actual owner open/fist/strum/touch session, ~3 minutes | 0.329 ms in retained final 4,096-block window | 20.914 ms across 85 commands | underruns 0, errors 0; peak 0.50577; no growth |

The 40-command and 180-command matrices differ in duration/programs/volume, so their CPU values are not claimed as a matched DSP speedup. Native canonical 20-program PCM hashes matched R2 exactly in the executed R3 legacy run. The canonical `PcmSynth`/`InstrumentPrograms` source is unchanged by accompaniment.

Hand AudioTrack requests LOW_LATENCY; physical mode 1 was observed. Platform burst was 144 frames; actual accepted active buffer was 1,200 frames (25 ms), with 12,000-frame capacity. Hand initial target is 45 ms, with bounded growth only after an observed underrun. Composer keeps its previous starting reserve and synthesis clock. The older legacy minimum-buffer recommendation (3,844 frames) is reported separately from the accepted low-latency active size.

Low-latency buffering alone exposed a cold-start/sample-clock origin offset. Monotonic Hand command/ledger timestamps are now mapped to AudioTrack's consumed playback-head time for live scheduling. This fixes measured enqueue→render delay without rewriting event timestamps or changing recorded musical rhythm. `handClockOffsetFrames`, target lateness and a 512-command primitive ring expose the mapping; this is not an acoustic timestamp.

Nine actual camera-trigger events matched controller log timestamps to the engine command ring: analyzer-frame→result p50/p95 47.776/53.228 ms, validated-trigger→PCM-render 16.758/19.860 ms, analyzer-frame→PCM-render 61.553/70.356 ms. These include camera gesture/closure events, not nine certified downstrokes. The analyzer stamp derives from monotonic frame arrival, not a calibrated optical exposure time. Sample size is small. Speaker/headphone, optical→speaker latency and the fixed camera-recording-origin uncertainty remain uncalibrated.

## Owner feedback and unresolved acoustic gate

Owner initially reported static five fingers silent but gestures not sounding; touch Play Chord was audible. After the owner-authorized open-palm/fist semantics and input-stability changes, owner reported that downstroke sounded and open five fingers were silent. This confirms those limited interactions; it does not certify all programs, two-hand anatomy, speaker/headphone distortion or the complete owner UAT.

New optional accompaniment uses the same deterministic synth/ledger/AudioTrack, reserved voice groups, exact chord tones and rational sample rhythm. It defaults off, level 30% relative to main. Its final physical stress metrics are recorded separately in report 05 and raw evidence when executed. Build/JVM success alone is not physical accompaniment quality acceptance.

Evidence is local under `handover/phase_06_r3/evidence_optional/physical/`: R2/R3 PCM reports, low-latency and corrected-clock matrices, owner PID-filtered logs, owner timing correlation and native runner results. JSON allocation/sorting happens after pause; audio rendering uses bounded primitive arrays. Debug logs cap gate samples at 512 and emit no raw landmarks, images, user IDs or per-sample audio trace.
