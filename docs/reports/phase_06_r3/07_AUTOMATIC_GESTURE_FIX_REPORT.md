# PHASE 06-R3 â€” continuous automatic finger chords

14 November 2026, Asia/Jakarta. PARTIAL Â· OWNER UAT PENDING.

## Current owner decision and behavior

The owner clarified: only fist was sounding while 1â€“4 fingers stopped music, and requested continuous harmony as finger poses change. This latest direct decision supersedes the earlier mandatory-downstroke/silent-selection contract for 1â€“4, for 06-R3 only. See scoped ADR 09. Accompaniment remains OFF and its cancelled development is not reopened.

- Stable 1â€“4 fingers automatically play the selected triad, without Play Chord or mandatory downstroke. Changing between these poses retains the prior chord during debounce, then sends one CHORD to crossfade to the new chord. There is no intermediate RELEASE/quiet selection interval.
- Holding the same pose sustains, with no repeated attacks per inference frame. Changing musical settings while a chord is held revoices through the same eased synth transition.
- Five OPEN fingers immediately stop. Fresh open-to-fist closure plays chord five once. Already-closed fist entry stays safe until fresh closure. Tracking timeout, lifecycle stop and Home release safely.
- One Hand accepts either anatomical hand; Two Hands uses LEFT for chords and RIGHT for bounded expression. RIGHT alone remains silent.
- Play Chord remains an optional audition. Explicit Release stays stopped until a new stable pose or Play Chord, so automatic input cannot immediately undo the button.

The same deterministic MusicCommand/ledger/HandPcmSynth path drives live audio and recording. No accompaniment loop, new instrument, dependency, Room schema, ledger schema, export profile or Composer synth recipe was added. Fullscreen and burned-in watermark remain.

## Diagnosis and discarded candidates

Touch playback and fist closure established that the output/synth path was functional. The earlier state machine deliberately selected 1â€“4 silently and released the prior chord on a committed count change; this directly explains the owner's complaint about other fingers stopping music under the old behavior. The current owner decision replaces that contract instead of disguising a button-only flow as automatic playback.

Two intermediate mandatory-strum candidates were installed and failed owner optical UAT. An arming-latch regression after motion invalidation and single-frame five-finger trajectory erasure were separately diagnosed; two old-source gap/stale tests reproduced the former. Actual logs still showed no validated optical downstroke. Their synthetic native PASS results were not optical acceptance. Those candidates and failed results remain in external evidence, and the final flow no longer requires their motion gate.

Stable input uses frame timestamps, at least two valid observations across 120 ms for 1â€“4, 40 ms for a validated closure, maximum result age 180 ms, and loss grace 320 ms. Thus enqueue-to-PCM timing excludes pose confirmation and camera inference; it is not total optical-to-speaker latency. Brief 1â€“4 disagreement keeps the prior voice; a new count must settle before revoicing. Invalid, stale, duplicate-role and wrong-session frames cannot trigger a chord.

Help, HUD and the first-party static gesture diagram explain automatic finger poses. Updated non-English strings are UNVERIFIED_TRANSLATION; no screen layout or system font/display setting was changed.

## Validation and limits

Physical primary: POCO/Xiaomi 24069PC21G, df286ab3, Android 16/API 36, SM8635. Installs use adb install -r. No emulator started or substituted.

The current native automatic runner initializes the real camera, then closes optical input before injecting explicitly synthetic static poses through the real controller. It verifies 1/2-hand LEFT/RIGHT roles, continuous count changes without RELEASE, static hold without repeated attacks, open STOP, fist chord five, and real PCM output with no Play Chord invocations. This is repeatable controller/audio validation, not real-human tracking certification. Before the final recording/library UI additions: 114 JVM tests, zero failures; lint 0 errors / 88 warnings. Pure music source has not changed since that JVM run. These checks were not repeated after the owner explicitly requested only the focused record/save test followed immediately by delivery. Native automation passed 20 cases, 15 CHORD commands rendered, no Play Chord calls, one AudioTrack start, 0 underruns/write errors/rejections and 0 accompaniment attacks. Enqueue-to-PCM p95 was 19.729531 ms over 52 commands; this excludes the 120 ms pose-confirmation requirement and camera inference. Four native UI cases (360/393 dp, font 1.0/1.3) passed Help/settings/camera switching and Fullscreen hide/unhide with unchanged viewport and no audio restart. Screenshots at 1.3× were visually inspected. An initial UI attempt retained the preceding case scroll position; the test now resets composition identity per size/font and the repeat passed. No phone display/font setting was changed. The controller also keeps LOADING until its own audio generation can render, preventing cold synth initialization from queuing a late first musical gesture. Exact hashes and evidence are in delivery integrity/status.

The last intermediate strum candidate's native result was 16 synthetic cases, 12 PCM attacks, enqueue-to-PCM p95 21.337187 ms, zero underruns/write errors, and zero accompaniment attacks. These remain historical; they must not be reported as final continuous-candidate measurements.

No broad rerun of full export/player/size/font/performance UAT is claimed after the final recording/library UI additions. The final physical owner sequence checks actual automatic poses, sustained transitions, silence, and listening; full original UAT/acceptance remains PENDING unless explicitly supplied.

Read-only owner-data snapshots and each native runner compare original creation rows. Temporary test preferences are restored; changes made by the owner during UAT are retained. Baseline/resource/native-model hashes are verified by the fix delivery script. No Git repository or Git mutation, uninstall, data clear, factory reset, system-setting change or owner-content deletion.

Delivery is an incremental source DELTA over the exact previously selected 06-R3 package, plus a separately installable full debug APK. Original selected APK/ZIP are retained unchanged. Raw logs, native JSON, snapshots and intermediate failures stay outside DELTA under handover/phase_06_r3/evidence_optional/automatic_trigger_fix/.

STOP â€” AWAIT OWNER REVIEW. No Phase 07/08 or owner-acceptance claim.
