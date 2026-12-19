# PHASE 03B-R3 — PARTIAL · OWNER UAT PENDING

Kinetic Music: Pendulum ·13 November2026 ·Asia/Jakarta.

**Functional FPS preference: PASS in executed bounded tests. Historical9FPS root
cause and owner smoothness/audio acceptance: OPEN.** No overall owner acceptance
is inferred from compilation, synthetic stalls or these emulator measurements.

The owner explicitly requested execution of the named03B-R3 prompt and twice
requested continuation after disconnect. The prompt supplies the scope; its BEGIN
line is not independent permission. See scoped ADR. Owner replaced root AGENTS.md
during this task; that owner change is preserved and excluded from the Codex DELTA.
Historical authority/README/R2 deliveries remain intact. Baseline is NO_GIT_REPO,
814 hashed non-generated files; installed APK exactly matched delivered R2.

Composer → Visual now has a compact Animation Frame Rate (FPS) row: Auto /30 /60,
48dp radio choices with accessible checked state and localized descriptions. Auto
is the absent/unknown-key default. DataStore stores a device preference; navigation,
rotation and actual process restart retain it. No composition dirty/save/identity
or Room schema changes are made. Animation, Palette and Glow remain scrollable.
All8 existing locale directories include strings; non-English translations are
explicit drafts pending native-language review. No asset/style overhaul.

A single pure Kotlin controller uses monotonic Choreographer deadlines, skips
redundant requests and caps target by current mode capability/60. Auto favors30
at90Hz; explicit60 permits fractional cadence. Two-second measured GL windows,
six-second dwell and30-second recovery cooldown avoid rapid oscillation. A bounded
probe recovers only after healthy low-target windows. See ADR for exact thresholds.
WHEN_DIRTY and consumed AudioEngine position are retained; no music clock is added.

API30+ Surface hints are advisory DEFAULT compatibility only on effective policy
or lifecycle changes and cleared on idle/detach; API29 skips hints. Current display
mode and supported modes are queried/listened to. A measured candidate correction
prevents app-specific getRefreshRate() overrides from trapping60/probes at30.
No system mode, refresh, resolution/density, power, volume or host settings change.

Bounded arrays record GL callback timing cheaply; copy/sort runs on Default.
The quiet UI separates target, physical mode Hz and approximate GL callback FPS;
unavailable samples say Measuring. Paused/hidden/detached recurring work is stopped.
Native idle check:0 draws and no scheduled Choreographer callback in2 seconds.

Current baseline R2 already delivers 59.33–60.02 callback FPS,
so no R3 fix of historical9FPS or measured speedup is claimed. Final mode30 gives
29.99–30.00 GL FPS; Auto/60 gives 59.99–60.02. Separate SF evidence
is in report02. Synthetic100ms GL stalls report ~8.99 FPS
honestly while Auto targets30, then bounded recovery reaches
59.95 after stall removal. This is an injected test,
not reproduction of the owner's historical bottleneck.

R2 AudioTrack/synth/buffer200–250ms/clock/export/geometry code remains unchanged.
All20 native PCM probes match R2 byte-for-byte; existing owner rows match exactly.
The previous full-volume crackle and long-export UAT remain pending. No camera,
layered instruments, ads, new phase or Git operations. Delivery paths and complete
APK/ZIP sizes/SHA-256, member CRCs and hashes are certified in external
handover/phase_03b_r3/DELIVERY_INTEGRITY.json. STOP for owner review.
