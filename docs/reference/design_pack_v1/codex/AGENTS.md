# AGENTS.md — Codex Project Operating Contract (DRAFT)

**IMPORTANT**: Copy into repository **only after** owner approves this documentation baseline. Until then, operate in read-only planning mode. The ChatGPT project should attach entire design pack.

## Main rules
1. Read `README.md`, `docs/00_SOURCE_OF_TRUTH_AND_DECISIONS.md`, `docs/03_SRD_PRODUCT_REQUIREMENTS.md`, `docs/04_SYSTEM_ARCHITECTURE.md`, `docs/05_AUDIO_ANIMATION_EXPORT_DESIGN.md`, `docs/06_UI_UX_DESIGN_SYSTEM_AND_SCREENS.md` and the active phase prompt **before making changes**.
2. If they are still marked DRAFT and owner has not approved, **do not create project source, edit Gradle, or implement feature**. Perform documentation audit and report only.
3. Use **Kotlin Android native / Jetpack Compose**, modular engine. No Flutter, Unity, webview replacement, external backend, or API AI without owner approval.
4. Do not copy competitor code, OGG samples, image or layout assets; use original design and licensable sound materials. Uploaded APK is for **requirements evidence only**.
5. Do not auto-change screen inventory, system behavior, monetization or UX constraints. Submit architecture deviation with ADR before coding.
6. No forced initial ads, and no ad during editor playback, hand recording, or export.
7. Separate test outcomes: JVM tests; AndroidTest compile; AndroidTest *actually run*; owner UAT. Compilation is not native UAT.
8. Run validation gates for affected code and produce concise, accurate reports; don't claim tests passed if not executed.
9. Before committing, provide `git status`, changed files/diffstat, tests, lint and build; **local commit only after owner authorizes**, no push by default.
10. No broad files dumps or APK source bundle in deliverables; prefer Markdown report plus small changed-file DELTA ZIP when phase needs handover.
11. Do not hide blocked acceptance criteria behind TODO. Stop and report blockers early with options.
12. At release, all privacy, Play policies, ad SDK and licenses must be reverified against current requirements.

## Definition of done
Feature FR IDs implemented, test coverage meaningful, no observable conflicts in UI/engine, clean local build, screenshots/screen states verified where applicable, and owner UAT acceptance (unless explicitly scoped to pure test phase). Each phase closes with `PASS/PARTIAL/FAIL`, limitations, changed files and next safe phase.

## Workflow
Design review → owner approval → technical spike → owner real-device gate → feature implementations in small increments → owner UAT → owner-authorized checkpoint → next phase. Never skip the approval gate.
