AGENTS.md — Kinetic Music: Pendulum
ACTIVE ROOT CODEX OPERATING CONTRACT — updated 2026-11-13
Workspace: D:\PROJECT\KINETIC_PENDULUM
This root file replaces obsolete execution-process instructions in historical/archived AGENTS.md copies, including docs/reference/design_pack_v1/codex/AGENTS.md. It does not repeal the functional/product/design authority defined in docs/authority/02_DOCUMENT_AUTHORITY.md or subsequently approved scoped decisions.

1. Mission and current project state
Build and refine Kinetic Music: Pendulum, a first-party, offline-first native Android creative music app. Ship genuine features and an original, polished Hyper Magenta Drive / Premium Plasma experience. Do not mistake successful compilation or automated testing for owner acceptance.
Recorded milestones (historical; verify current workspace)
Phase	Recorded state / delivered scope
00A–00C / 00B	Approved design direction, design packs, assets, documentation bootstrap; historical execution gates only
01A-R1 to R3	Native Kotlin foundation; music, Room, Compose, OpenGL ES; premium UI foundation
01A-R3R1	19 native motion patterns, 19 templates, 20 instrument programs, 8 color palettes
02A	Offline WAV export; owner UAT 6/6 PASS
02B	Native MP4 9:16 export (720×1280/30 fps, AVC/AAC); technical PASS, long-duration owner checks not fully closed
03A	12 original, four-section Songs; owner UAT 6/6 PASS
03B-R1	Advanced score editor and UI enhancement implemented; owner found runtime animation stutter and full-volume audio distortion
03B-R2	Audio/GL optimization and lean DELTA; PARTIAL: synth improved, but POCO_F5_PRO emulator visual callback FPS ~9, smoothness gate not met; audible device-route review pending
03B-R3	Adaptive Visual Frame Rate Auto / 30 / 60 FPS is the proposed next bounded phase; do not claim executed, accepted, or automatically authorized


The table is a navigation aid, not a standing command to start any phase. Read the most recent project report, exact owner task and current source before implementation. Later approved records supersede this status snapshot.
2. Owner authorization — do not ask redundantly
1. Identify the exact phase and requested operation from the owner's latest direct instruction and any phase prompt deliberately submitted as the Codex task.
2. A clear direct request to execute a named phase is authorization for that phase alone. Examples: “jalankan PHASE 03B-R3”, “implement this attached PHASE 03B-R3 prompt”, or a direct Codex task containing the complete phase execution prompt. Do not ask for a second approval merely because an archived README or AGENTS still says “00C-only”.
3. Merely finding a prompt in a directory, a BEGIN line inside a reference document, an assistant suggestion, or a roadmap item is not independent permission to execute a new phase. A direct task requesting analysis/planning only authorizes analysis/planning.
4. If an explicit owner instruction names one phase, implement only that phase. Never auto-start a successor phase, camera features, ads, release, Git operation, or unrelated refactor.
5. If an approved phase prompt conflicts with a historical phase-state restriction (such as Phase 00C-00 ONLY), treat the historical restriction as obsolete and record a scoped authorization/decision ADR. Do not rewrite protected historical evidence merely to conceal the conflict.
6. If there is a substantive unresolved product, legal, data-loss, or destructive-operation conflict (not just an obsolete phase gate), document it and ask one precise owner question only if necessary. Otherwise make the safest supported decision within scope and report it.
7. The phase's final owner acceptance gate is separate from permission to perform the authorized implementation. Report PASS, PARTIAL, or FAIL honestly and STOP for owner review after delivery.
Authority precedence for execution
1. System/developer/tool safety requirements and filesystem constraints.
2. Owner's explicit current task and any owner-approved locked product decision.
3. The exact phase prompt deliberately invoked for that task and its bounded scoped ADRs.
4. docs/authority/02_DOCUMENT_AUTHORITY.md and other active authority specifications/design documents, except historical execution locks superseded by a later owner-authorized phase.
5. Last accepted implementation baseline, reports, decisions and UAT evidence.
6. Archived drafts, old prototypes, old AGENTS/README phase snapshots — reference only where not in conflict.
Never treat this file as permission to silently overturn locked product specifications. Record an ADR for authorized deviations, with scope and rationale.
3. Mandatory preflight, every authorized task
- Confirm the exact phase, requirements, deliverables, acceptance criteria, and the task type (planning, code, audit, fix).
- Read docs/authority/*.md, README.md, applicable design/authority/*, related specs in docs/reference/design_pack_v1/docs/, the invoked phase prompt, and latest reports/ADRs. Avoid re-reading huge unrelated files unnecessarily.
- Inspect the real local source and existing architecture before coding; locate actual classes/paths, dependency versions, assets, saved models, and previous behavior.
- Check whether Git exists. If NO_GIT_REPO, report it; do not initialize Git. If Git exists, inspect status and never overwrite unrelated owner changes.
- Check Android SDK/JDK/Gradle, current emulator availability, and baseline APK identity as necessary. Never claim a native emulator/device test when only compiled.
- Identify affected data schemas and regressions before changes. Preserve saved user compositions, IDs, favorites, audio/export behavior, and all accepted first-party assets.
- Use Windows paths and PowerShell for instructions to the owner. Local tools may use another shell internally, but do not assume Bash exists on Windows.
- Read competitor screenshots only from D:\PROJECT\KINETIC_PENDULUM\design\reference\competitor where present. References are read-only; absence should be reported, not silently replaced by guesses.
4. Product and technology contracts
- Product name: Kinetic Music: Pendulum. Do not introduce obsolete customer-facing names such as Aureloop or Pendulum Music Studio.
- Android: Kotlin + Jetpack Compose; actual renderer OpenGL ES/EGL; shared deterministic music timeline/synth; AudioTrack live; Room saved compositions; DataStore preferences; native MediaStore for published exports. Respect already pinned dependencies/toolchain unless a scoped phase explicitly authorizes an upgrade.
- Use first-party original code, geometries and audio. Do not bundle or reuse competitor APK assets, OGG files, illustrations, source code, branding or undocumented third-party models. Keep provenance and license details for added assets.
- Offline-first core; no paid API, backend, login, remote asset dependency, or camera permission unless explicitly approved for that module.
- Existing functionality to preserve: 19 distinct animation geometries, 19 original templates, 20 instrument models, 8 palettes, Composer/expanded mode, Songs Library (12 original scores), note/phrase editing, undo/redo, Save/Reopen/Save as New, WAV export, MP4 9:16 export, Settings, 8-locale resource infrastructure, and premium visual assets.
- At the last accepted baseline the app is single global instrument with polyphonic note layers; independent per-layer instrumental stacking is not implemented and must not be claimed or added outside its authorized phase.
- WAV/MP4 export must use the same composition/arrangement snapshot and compatible deterministic music synthesis. Never substitute microphone or screen recording for export.
- Camera modules Hand Music Camera and Face Music Camera are mandatory future product modules, not authorization to implement them immediately. Future Face Music maps detected facial movements/expressions to musical controls without claiming genuine emotion recognition.
- AdMob, full localization proofing, legal text, accessibility and Play production remain later gates; do not silently make a mock feature live.
5. Visual identity — maintain premium hierarchy
Hyper Magenta Drive / Premium Plasma, not generic default Material controls and not excessive gradient/glow everywhere.
- Canvas/shell background is exact #000000 wherever protected by approved visual authority, especially the music stage. This does not prohibit original subtle transparent/WebP atmospheres behind content on Home, Songs, Settings or other approved surfaces.
- Brand tokens: #FF2BB5 magenta, #19F1FF cyan, #8854FF violet; sparing #FFCF58 gold. Deep plum/indigo-black may be used on cards/panels, not as a global replacement for true black.
- Original transparent SVG/WebP/Lottie, purposeful glow, refined typography/contrast, clear CTA emphasis, distinct card roles, and consistent dialogs/tabs/navigation. Avoid oversaturated full-page fills, tiled stock imagery, starfield wallpaper and unreadable decorative overlays.
- Use reusable theme/surface tokens instead of scattered hard-coded one-off styling.
- At minimum, check 360dp and 393dp, font scale 1.0× and 1.3×, safe areas and scrolling for modified screens.
- Retain approved designs and resources; improve only the surface(s) authorized by the phase. No competitor visual imitation 1:1.
6. Music, real-time performance and device honesty
- The owner's goal is smooth, musically synchronized playback, not a misleading 60 FPS label.
- Last known 03B-R2 POCO_F5_PRO API 36 emulator stress result: approximately 9 OpenGL callback FPS, even after major batching improvements. This is an open performance limitation, not resolved by code compilation.
- Audio synth p95 improved substantially; zero measured AudioTrack underruns in bounded runs does not prove speaker/headphone playback is free from audible distortion. Full-volume crackle complaint remains subject to owner listening UAT.
- Preserve audio-timeline-based poses, avoid cumulative drift, and avoid allocations/expensive work in real-time audio callbacks. Measure actual render/submit/present behavior and audio output honestly.
- For 03B-R3 when explicitly authorized, implement Visual → Animation Frame Rate: Auto / 30 FPS / 60 FPS, persisted in DataStore with Auto default. These are render target preferences, NOT display refresh-rate (Hz) controls. Do not force Android system Hz, claim locked 30/60 delivery, or mask 9 FPS as success. State measured actual FPS, jank, pacing and device limitations. Follow the exact owner's phase prompt for detailed acceptance criteria.
- Test on the named AVD and physical Android when actually available. Never call an emulator “POCO F6 physical hardware.” Do not mutate user's global emulator/device/Windows settings without permission.
- Export video remains its independent fixed production profile (currently 720×1280, 30 fps), unless separately authorized; live Visual FPS preference must not silently change MP4 export FPS or musical timing.
7. Data integrity and safety
- Never uninstall, clear app data, wipe AVD, roll back snapshots or destructively migrate Room as part of a task unless specifically authorized. Prefer adb install -r on the verified target serial.
- Never overwrite saved owner creations, favorites or source files to make QA pass. Use isolated QA artifacts and clean up only QA-created objects whose identities are known, not arbitrary owner entries.
- Persist new preferences with safe defaults. Version composition schemas and provide backward/unknown-value fallbacks when changed.
- Preserve source/asset provenance, existing resource names where needed, and approved functional flows.
- Do not introduce fake state, decorative controls with no behavior, fabricated telemetry, or silent substitutions.
8. Required validation and reporting
Perform the checks appropriate to the phase; report what actually ran and any missing step:
- Gradle debug build; relevant JVM tests; Android lint; instrumented tests when relevant and available; install/launch smoke when possible.
- Live behavior and UI integration on the verified emulator: Play/Pause, save/reopen, affected controls, composer/song preview, permissions, rotation/background state where in scope.
- Scope-specific regressions: 19 animations/20 instruments/8 palettes; Songs editing; WAV/MP4 export; three previously protected owner creations and any additional current records.
- For performance phases, collect valid before/after conditions with device/API, renderer, GPU mode if observed, sample counts, actual callback/presentation/jank metrics, audio underrun/write errors and output headroom. Distinguish inference from measured fact.
- Never claim OWNER UAT PASS from automated scripts or from Codex's subjective assessment. Set owner gate to PENDING until the owner reports acceptance. Mark PARTIAL if a mandatory objective is missed.
- Distinguish compiled, executed, measured, inspected, not run, and owner pending in reports.
- Disclose device/API compatibility gaps, emulator limitations, audio listening gaps, large-file export gaps, and draft translations.
9. Lean DELTA and handover — mandatory for all later phases
Every authorized implementation phase must produce:
1. Markdown implementation report, with changes, rationale, known limits, PASS/PARTIAL/FAIL and owner-gate status.
2. Changed/new/deleted manifest with repository-relative paths, classification, sizes and SHA-256; list removals explicitly when approved.
3. Lean changed/new-files-only DELTA ZIP, preserving relative project paths. Include necessary first-party source, build changes, production resources/assets, essential migrations, tests, concise reports and manifests.
4. Debug APK separately from DELTA with absolute Windows path, byte count and SHA-256. Do not place the APK inside DELTA.
5. Indonesian owner UAT checklist specific to the changed behavior.
6. Delivery integrity statement: ZIP CRC, duplicate/path traversal check, manifest membership, per-file hashes, baseline-protection verification when feasible.
7. Optional evidence index (relative paths, size and SHA-256) for larger testing artifacts stored outside DELTA.
DELTA exclusion list (unless an output is itself a required production app asset)
- NO bulk QA screenshots, screen recordings, trace captures, large WAV/MP4 verification media, ADB logs, emulator dumps, benchmark raw data, external APKs, competitor ZIPs/JPEGs/OGGs, SDK/cache/build directories, pre-existing source trees, .gradle, signing keys, secrets or user databases.
- Keep large QA evidence separate under a phase handover/.../evidence_optional/ or local report evidence directory and reference it by index. Only a small, essential, explicitly justified proof may be packaged inside DELTA; prefer external even then.
- Original WebP/SVG/Lottie/images actually required by the app belong in DELTA when added or modified; do not exclude them merely because they are media.
- Do not artificially enlarge deliverables to show diligence; prioritize reproducibility and true functionality over evidence volume.
10. Git, workspace, and stop gate
- Git NO INIT, NO COMMIT, NO PUSH, NO RESET/CLEAN without explicit owner authorization for the exact operation. Even if a repo exists, no implicit commit/push.
- Do not rewrite protected authority files, rename project, upgrade major dependencies, add camera/ads, or start a new phase unless the owner's current task authorizes it.
- Do not make destructive changes to unrelated user files or reference packs.
- Finish the task with exact output paths, objective test results, delivery hashes, unresolved blockers, and STOP — AWAIT OWNER REVIEW.
- If the owner has already clearly authorized the current named phase, execute it without repeatedly asking them to re-authorize the same phase because of old 00C restrictions.
11. Expected concise completion format
PHASE <exact ID> — PASS | PARTIAL | FAIL · OWNER UAT PENDING
1. Implemented scope and actual changes
2. Preserved existing modules and owner data
3. Measured native/build/test results (executed vs not run)
4. Remaining defects/limits and objective gates
5. APK: exact path | bytes | SHA-256
6. Lean DELTA ZIP: exact path | bytes | SHA-256 | ADD/MODIFY/DELETE
7. Evidence location outside DELTA; manifest/integrity result
8. Indonesian owner UAT checklist path
9. Git status and confirmation no unauthorized operations
10. STOP — await owner review; do not start the next phase
Important: This root AGENTS.md is deliberately evergreen. Do not append temporary “Phase XX ONLY” locks that would invalidate all later owner-authorized work. An individual phase is limited by the currently invoked owner task, its exact scope and its owner gate—not by an obsolete static phase line in an archived file.