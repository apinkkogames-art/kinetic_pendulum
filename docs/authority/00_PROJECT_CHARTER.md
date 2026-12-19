# Project Charter — Kinetic Music: Pendulum

**Phase:** 00C-00 / Docs bootstrap  
**Status:** `OWNER_APPROVED_WORKFLOW`, `SRD_DRAFT`, `SCREEN_UAT_PENDING`  
**Target:** Android native alpha milestone 25 Nov 2026 (aggressive goal, **not** full parity or Play Store launch).

## Intent
Build an **original** offline-first pendulum music creator with premium Hyper Magenta glowing visuals, synchronized sound and motion, configurable scales/instruments/patterns, locally saved compositions, template browsing, and eventual WAV/MP4 portrait exports. Future parity includes Songs and Hand Music with camera/MediaPipe.

## Roles
- Owner: selects priorities/design, runs emulator/device UAT, approves each phase and any local commits/pushes.
- ChatGPT: architecture/review, detailed Codex execution prompts and acceptance rules.
- Codex in VS Code: implementation, reproducible tests, Markdown reports, DELTA ZIP, no autonomous expansion of scope.

## Stack direction (locked by owner)
Kotlin first-party application code, Jetpack Compose for UI, OpenGL ES for the real-time visual renderer (technical spike still required), precise audio scheduler or native engine as benchmarked, Room for compositions/presets, MediaPipe for Hand Music P2. XML for resources/manifest is allowed and does not violate Kotlin-first implementation.

## Delivery policy
Never assume a demo HTML equals native implementation, never describe sample-based UI as licensed sound bank, never copy competitor assets, and never claim feature parity before measurable runtime acceptance. Current authorized task is **documentation structure only**.
