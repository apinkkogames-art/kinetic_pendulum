# 02 — Competitor Parity & Better-Than-Competitor Matrix

**Aturan:** 'Setara' = job-to-be-done dan kualitas diterima oleh owner UAT; tidak berarti visual, teks, kode, sound, atau flow harus identik. `CONF` = static resource, `LISTING` = deskripsi developer, `PROPOSED` = produk kita.

| ID | Kapabilitas kompetitor | Bukti | Target kita | Fase | Acceptance yang membedakan |
|---|---|---|---|---|---|
| PAR-01 | first launch language/onboarding | CONF | onboarding 3 step, skip & reopen | P1 | first edit ≤45 detik tanpa account/ads |
| PAR-02 | create from scratch | CONF/LISTING | composer dari kosong, default demo | P1 | play terdengar dalam ≤2 tap dari Home |
| PAR-03 | balls count | CONF | direct slider + number input | P1 | state valid, no crash at bounds |
| PAR-04 | BPM, tempo delta | CONF | fine/coarse controls + presets | P1 | pengaruh pada beat terdengar dan terlihat |
| PAR-05 | root key & scales | CONF | 7+ scales + chromatic | P1 | mapping MIDI deterministic |
| PAR-06 | multiple instruments | CONF; 19 folder | 6 legal sounds MVP, 19+ P2 | P1/P2 | switch tanpa glitched audio |
| PAR-07 | multiple visual types | CONF; 15 resource labels | 5 high-quality core, ≥15 or equivalent P2 | P1/P2 | 60fps target, accessible palette |
| PAR-08 | color / animation option | CONF | preset palette + advanced custom | P1 | undo/reset, dark/high contrast |
| PAR-09 | template gallery categorized | CONF | fast searchable/offline library | P1 | preview & start template; no forced ad |
| PAR-10 | save/rename/delete/thumbnail | CONF | offline collection + safe deletion | P1 | restore exact beat/visual state |
| PAR-11 | full-screen player | CONF | immersive play with unobtrusive controls | P1 | no pop-up ads during playback |
| PAR-12 | audio export | CONF/LISTING | offline WAV first, AAC/M4A optional after spike | P1 | file valid duration/channel/sample rate |
| PAR-13 | video export | CONF/LISTING | H264/AAC MP4 9:16 priority + 1:1 & 16:9 later | P1/P2 | AV sync and playback in external app |
| PAR-14 | share output | CONF | Sharesheet after verified file | P1 | no broken URI, no private path leak |
| PAR-15 | song library / replay | CONF | small fully original/public-domain song demos | P2 | no unlicensed recordings or copyrighted melodies |
| PAR-16 | advanced scales/PRO | CONF | unlock via optional Remove Ads/Pro (owner decision) | P2 | restore purchase, no broken offline play |
| PAR-17 | 12 locales resource | CONF | English P1; de/fr/es/pt later via reviewed translation | P2 | no clipped layout, quality checks |
| PAR-18 | hand tracking via camera | CONF | optional camera gesture composer | P2 | permission denied fallback; tracking QA |
| PAR-19 | one/two hand music | CONF | accessible single/dual hand modes | P2 | chord and control validation |
| PAR-20 | hand music templates/tutorial | CONF | original guide and tutorial cues | P2 | usable on first run under good light |
| PAR-21 | hand music recording/gallery | CONF | explicit record and local video | P2 | verified output; camera off after stop |
| PAR-22 | settings / privacy | CONF | language, sound, quality, consent, policy | P1/P2 | accessible privacy preferences |
| PAR-23 | AdMob/native ads | CONF | restrained non-intrusive AdMob | P2 | no first-open or in-play ad |
| PAR-24 | paid PRO integration | CONF | optional after business experiment | P2 | entitlement persists and restore works |

## Strategic improvements (BEYOND), *not* untested feature claims
- **BTR-01 Flow:** Home → one-tap sample → edit → export; avoid forcing account or upsell.
- **BTR-02 Reliability:** export in background with retry/recovery (bounded), verified MediaStore output and rollback on failure.
- **BTR-03 Creativity:** output presets designed for TikTok/Reels/Shorts, safe overlay guidance, no unwanted branding.
- **BTR-04 Control:** per-instrument preview and animation seek/speed, fine-tune delta with explicit value.
- **BTR-05 Musical predictability:** same preset produces bit-identical logical note events and consistent exports, barring codec rounding.
- **BTR-06 Audio-first:** no ad, billing, analytics, or rendering stall on realtime audio thread.
- **BTR-07 Privacy:** camera module fully opt-in, optional, local; offline renderer works without internet and without camera permission.
- **BTR-08 Accessibility:** reduce motion, pause animations, high-contrast, haptic option, talkback-friendly editor.

## Parity constraints / release truthfulness
- **P1 MVP != full parity.** Store wording should not claim '19 instruments, camera hand music' until delivered.
- **P2 parity is conditional** on owner-approved QA: lack of Hand Music in release must be explicitly documented as a scope limitation.
- Don't use screenshots of competitor in our App Store listing or recreate brand exactness. Feature abstraction okay; copyrighted assets/code not.
- Any functionality found only in XML layouts needs an `E` runtime test before labelled 'works as competitor' in release docs.

## Competitor threshold warning
PenduGalSon (`com.tonetxo.pendugalson`) is a reported Android product that creates music using pendulum physics (incl. double pendulum); status of an **active Google Play listing** and exact job-to-be-done weren't verified. If it qualifies as a fourth active direct listing, Golden Keyword v2 says SKIP **Blue Ocean opportunity**. Product design may still be used as owner-approved experiment, but cannot continue claiming 'max 3 verified' without that audit.
