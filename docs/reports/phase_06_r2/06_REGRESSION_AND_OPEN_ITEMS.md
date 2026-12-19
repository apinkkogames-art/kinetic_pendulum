# PHASE 06-R2 — preservation and open gates

Overall PARTIAL; owner UAT pending. Changes are confined to Hand Music integration, its session-safe boundary in the shared AudioEngine, same-version CameraX effects dependency, strings, license notice and relevant tests/reports. No Room, composition, score or template schema change. The old records are read, not migrated or rewritten.

Three original creations retain the full-row digest `8febe3e8fe591216e96120a73c31b88a3ac16a4a5331cfed9b47ada2493bf2d3`, including IDs, titles, schema, timestamps and JSON. Native assertion runners compare before/after rows. Mixer QA deletes only IDs created by that runner. Recording QA tracks its exact new URIs for cleanup; no broad media deletion or arbitrary private-database modification occurs. Some early failed recording assertions predated complete URI bookkeeping; unidentified app-owned QA media were deliberately left untouched rather than deleting uncertain owner files.

Baseline file hashes are checked against the pre-edit inventory in external evidence. Protected authorities, archived docs, approved export art, model and all 20 baseline native `.so` files remain exact. All four ABIs remain: arm64-v8a, armeabi-v7a, x86, x86_64. Original debug signing certificate is retained. Exact file and ZIP integrity results are in DELIVERY_INTEGRITY.json.

The native legacy 20-program Single PCM hashes compare exactly to R1. JVM catalogs, score editing/undo-redo, arrangements, deterministic WAV/MP4 timelines, layered synth and visual pacing tests remain. Native mixer core, Save/Reopen/Save as New/SavedStateHandle, Song note/layer changes, WAV 30 s, Composer MP4 15 s, export snapshot/gate/cancel/retry, and Composer/FPS smoke are reported as actually executed in report 03. Auto/30/60 settings, background/no-auto-resume and rotation persistence remain independent of the Hand camera profile. Source and catalogs for 19 geometries/templates, 20 instruments, 8 palettes and 12 original Songs are preserved; an exhaustive new physical walkthrough of every item is not claimed.

Open objective gates:

- Required POCO physical left/right labels, 0–5 fingers including thumb, one-hand both sides, stable two-hand expression/crossing/occlusion and loss/re-entry.
- Physical crash reproduction/stack traces for the reported buttons, repeated controls, permission revocation, camera lifecycle and rotation. Emulator regressions cannot replace this proof.
- Measured physical acoustic latency, high-volume listening/headphones/routes and thermals. Digital peak, zero application underruns and exact offline synthesis do not prove clean speaker output. Emulator audio HAL I/O warnings were observed separately from app write counters.
- AVD compositing cadence/frame-age misses the live performance objective. Per-frame gaps/stale-overlay suppression are disclosed in independent media analysis. No locked 30/60 delivery or display-Hz control is claimed. CameraX/vendor negotiation may crop camera output away from fixed 720×1280.
- First encoded-frame origin versus sensor/AudioTrack clock is still estimated from frame time and recording duration. Its uncertainty has no validated bound; `HandMediaProof` leaves that bound null. Digital AAC/reference correlation does not certify optical/acoustic synchronization.
- External players/share targets, provider-specific SAF failures/low storage, full TalkBack/keyboard and seven draft translations require owner review where not explicitly exercised in report 03. App-specific density/font tests do not change global emulator settings.
- Other Android APIs/vendor camera/codec combinations and 16 KB-kernel runtime remain untested. ZIP alignment is a packaging check, not kernel execution.
- Earlier 03C 138.317 ms callback-gap gate and Composer MP4 long 60/120 s owner gate remain open. This phase does not close or relabel them.

Five physical screenshots and the owner's 34-second POCO video were not identified as accessible workspace evidence; supplied written findings were used. No /mnt/data assumption or external upload was made. Only the named AVD was attached. No global GPU/display/Windows/device settings were mutated, and no uninstall/data clear/AVD wipe/snapshot rollback was performed. A scoped force-stop ended obsolete QA of this app on the verified emulator; it did not clear data.

No successor phase. STOP — AWAIT OWNER REVIEW.
