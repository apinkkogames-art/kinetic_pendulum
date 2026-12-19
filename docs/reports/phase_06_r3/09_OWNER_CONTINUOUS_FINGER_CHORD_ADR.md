# Scoped ADR — 06-R3 automatic continuous finger chords

14 November 2026, Asia/Jakarta. Authority: latest direct owner feedback during physical POCO debugging.

The owner said: “ini hanay kepal yang berbunyi selain itu malah mematikan music harusnya kan continously gar tercipta harmony music bukan memberhentikan musicnya”. The assistant stated the resulting interpretation in conversation: stable 1–4 finger poses automatically play/change chords continuously, fist plays chord five, open five stops; no Play Chord or downstroke is required.

Decision: replace mandatory intentional downstroke and silent 1–4 selection in the invoked prompt/earlier phase ADR for this bounded fix. Preserve original files and delivered ZIP as historical evidence; do not silently rewrite their previously locked requirements. Automatic activation occurs once per stable pose, not every frame. Keep valid prior harmony during 1–4 debounce, then emit one CHORD without a separate RELEASE. The existing synth provides eased release/attack overlap. Five open fingers, tracking timeout, lifecycle/background and explicit Release retain stop semantics. Explicit Release is latched until pose change or touch audition. Fist entry still needs fresh open-to-close evidence.

This is gesture triad continuation, not an accompaniment loop, multi-instrument arrangement, new phase or removal of the separate owner review gate. Two-hand anatomy, data schemas, export profile, native/model assets, Composer and existing creation records are protected. Existing original reports remain historical; follow-up report 07 and checklist 08 describe this current decision.

Tradeoff: stable 1–4 input can now sound without arm movement, including after reacquisition. Debounce (120 ms) and confidence/identity/result-age checks bound accidental count jitter. This is deliberate owner-authorized behavior; do not count prior static-pose silence tests as current acceptance requirements. Physical optical reliability/listening remain owner UAT, not inferred from synthetic tests.


Later scoped owner additions: add Start Record in Fullscreen; verify Fullscreen recording → save, then finish delivery without unnecessary retests. Add a separate compact My recordings library for many videos and owner-confirmed per-recording deletion. Existing recordings must remain intact during QA; only the uniquely identified new QA recording may be removed. The UI uses existing first-party surfaces and the native MediaStore/remembered-document index, with no new Room schema or global permission. The final focused native test covers Save, library display, Cancel deletion and confirmed deletion of that QA URI only.
