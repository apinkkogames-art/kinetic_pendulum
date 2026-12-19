# ADR 03B-R3 — Scoped authorization and visual frame pacing

13 November 2026 · Asia/Jakarta · OWNER UAT PENDING.

The owner's direct request to execute
`CODEX_PHASE_03B_R3_ADAPTIVE_VISUAL_FRAME_RATE_FINAL.md` adopts that attachment as
the bounded implementation specification for **03B-R3 only**. The document's own
BEGIN/authorization language is not an independent grant. The subsequent owner
request to continue after disconnect preserves this task. The owner's updated
root AGENTS contract explicitly confirms this execution rule. Historical 00C
snapshots and earlier deliveries are retained; Codex does not rewrite them or the
owner's independently updated AGENTS.md.

Measured candidate correction: Android may override `Display.getRefreshRate()`
with an application-specific rate after a30 FPS Surface hint. Feeding that value
back into capability detection trapped a candidate's60 setting at30. Use public
`Display.getMode().getRefreshRate()` for current mode capability, retain supported
modes and measured callbacks independently, and observe mode changes. This fixes
the candidate's feedback problem; it is not a claimed explanation for R2's
historical9 FPS session. Separate final compositor traces verify the correction.

Keep GLSurfaceView WHEN_DIRTY, display Choreographer opportunities and the R2
consumed-audio clock. A pure Kotlin policy in the existing JVM module governs
render requests only. A DataStore device preference defaults to Auto; Composition,
Room version/schema, synth, music timestamps and 720×1280/30 FPS video export do
not change. A valid Surface may receive an API30 DEFAULT compatibility advisory
hint on effective-policy/lifecycle changes; API29 skips this hint. No OS refresh,
mode ID, AVD resolution/density/power or Windows settings are changed.

Policy uses two-second measured callback windows. It starts at up to60 FPS only
when current display conditions permit. Auto prefers30 at90Hz (and other poorly
matching60Hz multiples); explicit60 uses accumulated monotonic deadlines at90Hz.
All targets are capped by current valid display rate and60. Unknown capability
uses a conservative30 target pending display discovery. Requests skip missed
deadlines rather than burst; pose always comes from AudioEngine position.

Unhealthy delivery: <85% of effective target, p95 above target period plus1.25
display periods, or >10% intervals exceeding1.5 target periods; fewer than two
callbacks is unhealthy. Two consecutive unhealthy windows and at least6 seconds
at the high target cause a30 fallback. Healthy windows require ≥92% delivery,
p95 within target period plus0.75 display periods and ≤5% long gaps. After30
seconds at the reduced target and two healthy low windows, a bounded6-second
high-target probe may recover. Poor9 FPS delivery stays visibly poor and does
not trigger repeated probes. User selection remains Auto/60 when effective target
is reduced. Thresholds are engineering policy, not proof of human smoothness.

The six-second dwell applies to automatic quality transitions. Explicit user
choices, display changes and resume invalidate stale measurement windows. Render
delivery is reported as **GL callback FPS**, separate from display Hz and target;
actual surface presentation requires separate compositor evidence. Copy/sort of
bounded measurement arrays occurs off the UI/GL/audio realtime path. Paused,
hidden and detached states stop recurring vsync and measurement work. A paused
document update can use up to500ms of vsync mailbox settling, then stops.

No layering, camera, ads, dependency upgrade, asset generation, Git operation or
next phase. Smoothness, physical audio route and long-export acceptance remain
owner gates. See phase reports for measured results and limitations.
