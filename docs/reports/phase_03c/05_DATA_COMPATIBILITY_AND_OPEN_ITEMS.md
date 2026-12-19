# PHASE 03C — data compatibility and open items

PARTIAL · OWNER UAT PENDING. No schema migration or owner-row write on read.

Three preexisting complete Room rows remain byte-for-byte equal in canonical full-row comparison. Before/after SHA-256: `fbf98d9aa70f6c7468a4a42036ff3b383f662f47526aa1aab6fdd447cbe3e837`. OWNER_DATA_PRESERVATION.json contains per-row hashes, no user titles/JSON or database. Both modes preserve the optional mixer, global legacy timbre and score through Save/Reopen/Save as New and SavedStateHandle. Four mixer QA UUIDs and two editor QA UUIDs are removed by their owning test. No arbitrary creation deletion, uninstall, clear-data, AVD wipe or snapshot rollback.

Composition.schemaVersion 1, Room version 1, SongArrangement.revision 1 and SongScoreCodec bytes stay unchanged. Missing mixer selects exact legacy Single; new creations remain Single. New JSON field is bounded/versioned optional ASCII; malformed structure rejects opening safely while original stored bytes survive. Unknown program uses canonical global fallback; unknown version/mode uses Single. Reading alone never rewrites a row. Explicit dormant Single settings can remain serialized so Layered configuration survives reopening.

Protected baseline: 873 preexisting non-generated files, 863 unchanged, 10 explicitly modified, no missing/deleted files. The new scoped ADR was written just before the 874-entry inventory and is classified ADD, so it is excluded from the preexisting-file count. All affected preexisting source hashes matched prior phase manifests before this task. Authorities, historical reports, first-party premium assets, catalogs, score editor implementation, export controllers/renderers, deterministic output guard, GL renderer and FPS controller are preserved. Private database snapshots are local under `.local/phase_03c_private/`, outside all handover deliverables and ZIPs; only non-reversible digests are delivered.

## Remaining gates

- Owner listening/visual acceptance: PENDING; emulator PCM statistics do not close audible full-volume distortion or physical-device smoothness.
- Performance gate remains OPEN: one dense Layered short window measures 58.187 FPS with a 138.317 ms callback gap; no cause or complete smoothness fix is claimed. Original and longer focused follow-up evidence are retained. Overall PARTIAL despite passing functional/audio-buffer/media/data checks.
- Live preference is a render target. Observed callback and compositor pacing differ; no guaranteed 30/60 FPS or forced Android Hz.
- Seven non-English additions: UNVERIFIED_TRANSLATION. Manual TalkBack speech, hardware keyboard, API29/vendor devices, thermals and long physical playback remain unverified.
- WAV 60 s shared PCM is executed on JVM. Actual Layered MP4 15 s is executed/decoded. Full MP4 60/120 s and physical-device long exports remain NOT RUN, retaining the earlier open item.
- Layer program/mode changes affect new strikes; existing tails can retain the old patch for up to their original lifetime. Interactive mixer edits are not recorded as exported automation; exports render the frozen selected configuration.
- No camera, AdMob, release/publishing, new phase or Git mutation. Future modules remain out of scope.

Git: NO_GIT_REPO. No init/commit/push/reset/clean. STOP — AWAIT OWNER REVIEW.
