# Owner gate and remaining work — STOP at03B-R1

Final UI returns to Hyper Magenta/RGB Cyberpunk by explicit owner rollback. The
warm palette/background ADR is superseded; rejected warm project assets are removed.
The functional score editor and compact control work remain. Owner must decide
visual/musical acceptance using the delivered native APK, not generated artwork.

Open coverage:manual TalkBack speech, explore-by-touch and double-tap navigation,
and complete accessibility; hardware
Ctrl shortcuts; unsaved-draft process-kill restoration beyond SavedStateHandle/configuration;
long-session memory/thermal/FPS/device compatibility; physical POCO/API29/vendor
codec/provider coverage; full02B15/30/60/120 owner UAT. Native30s WAV/15s MP4 and
deterministic/JVM proof do not close those broader gates. New English editor text
uses fallback; seven historical translations remain UNVERIFIED_TRANSLATION.
Limited TalkBack service-on input confirmed Audition and Save but did not confirm
Pause activation. Verify that action with actual TalkBack gestures; injected adb
taps and service binding do not certify screen-reader navigation.

Intentional editor boundaries:four fixed contiguous sections, no section resize/
reorder, bar/section phrase ranges, explicit ± editing instead of drag handles,
three polyphonic layers and pre-existing48-voice deterministic stealing. History
is session-scoped; Save keeps it, Reopen/process recreation resets history while
retaining the complete persisted score. Clipboard is session UI state. Further
free-range selection, per-layer patches or articulation tools need separate scope.

Mandatory future backlog retained:Hand Music Camera/on-device MediaPipe; Face Music
Camera/expression control (not emotion diagnosis); AdMob/consent and owner-reviewed
placement;8-language native proofreading; legal/privacy/Play Store release and
signing;1080p MP4; accessibility/device compatibility and complete long-duration MP4
QA. Future ads can use natural Home/library feed breaks. No ads SDK, fake ad slot,
camera, backend, release signing or next phase is implemented/authorized here.

Use05_OWNER_POCO_UAT_CHECKLIST_ID.md. No Git init/commit/push/reset/clean. Owner UAT
remains PENDING; any next implementation phase requires a separate owner request.
