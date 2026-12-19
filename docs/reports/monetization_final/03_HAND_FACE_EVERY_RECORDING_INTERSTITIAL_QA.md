# Every successful recording — no 90-second recording cooldown

Source and fixture pipeline gate: PASS. Optical gesture / complete owner recording journey gate: NOT_TESTED. Overall physical QA remains PARTIAL.

Recording QA APK (before the separately approved4s startup follow-up) runs in `.monetizationqa`, with official demo units and real UMP eligibility. On POCO 24069PC21G / API36, final fixture pipeline PID6147 produced five new actual CameraX MP4s, native synth/mux verification and five official show/impression/dismiss callbacks. All five have separate SHA-256-pseudonymized completion IDs. These are real SDK callbacks, not fabricated notifications or `show()` return values.

| Previous → next recording | Monotonic time from last fullscreen impression at evaluation | Result |
|---|---:|---|
| Hand → Hand | 33,472ms | NONE / official show + impression |
| Hand → Face | 35,990ms | NONE / official show + impression |
| Face → Face | 34,700ms | NONE / official show + impression |
| Face → Hand | 33,253ms | NONE / official show + impression |

Hand durations approximately4.27s, Face5.27s; real video/audio sample counts are127–158 /200–247, nonzero authored PCM peak0.1249–0.4736. Controller logs retain actual bytes/duration. Output was verified and camera/audio stopped before the immediate boundary; destination state appeared after dismissal. Only the inspected official SDK X was tapped; no ad creative/CTA was clicked. Screenshots contain the official DEMO creative, not camera images. Private fixture camera files were not exported into DELTA.

The test injects musical commands/Face measurements using instrumentation into actual controllers; it does NOT demonstrate real optical hand gestures or facial expressions. It controls the safe harness surface and checks controller DESTINATION, not the entire Compose Save/Share layout. Those owner scenarios remain pending. Initial harness runs exposed a preset-refresh race that restored stale HUB after real Face camera readiness; the fix reads presets before copying the latest state. Final immediate-start Face recordings passed after that fix. Preliminary failed runs remain outside DELTA and are not relabeled PASS.

There is no recordingEnded, App Open→recording or shared Hand/Face90s gate. Existing90s clocks are limited to ordinary session/export. Universal15s floor and persisted8interstitial impressions/hour remain; official SDK impression alone advances them. No fill, failed load/show, unsafe state, consent, duplicate and expired events skip without late replay or output loss. Same-file Save/Share/Back cannot earn another event. A failed attempt has a distinct1s retry safety floor, never a fake impression or90s penalty.

Deterministic tests cover <15s, exact15s,16/89s for all format/module combinations, cap persistence, no-ready/no-fill recovery, failed show vs impression, valid automatic finalization, dedup and protected states. Physical forced no-fill, show failure, auto-limit, revoke and cap/floor scenarios are not inferred from successful fixtures; inspect CSV for exact execution statuses. App Open→recording16/89s is logical evidence only because no cold App Open impression was available.

External proof: `recordings_final.json`, `recording_callback_ledger.json`, `recording_callbacks_final.txt`, `recording_official_close_actions.json`, `qa_isolation_audit.json`. Exact APK identity is in that audit. Zero production ad QA requests/displays/clicks. OWNER UAT PENDING.

Owner follow-up: the completed POCO core/recording checks are retained as final for that scope, without repeated broad QA. Their exact APK is SHA256 `db7dbdbe0ed42f1c82fc5c06d1242a14fd3e4847190539265f0d320d77bd1ce3`. The later startup-only APK is identified independently in `app_open_bounded/results.json`; no recording/UI result is silently relabeled with its hash. A further valid Hand fixture at global8/hour produced CAP, zero show/impression, and a retained valid output; see `recording_cap_result.json` and `recording_cap_callback_ledger.json`.
