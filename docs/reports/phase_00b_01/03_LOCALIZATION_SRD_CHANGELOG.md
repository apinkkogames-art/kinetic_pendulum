# Localization and complete-draft changelog

Status: DRAFT_OWNER_REVIEW. No archived SRD/UX/QA, authority or earlier reports edited. Existing DECISION_RECONCILIATION_PROPOSAL.md retained. No prior Europe-only localization file existed; the new global file is canonical proposal, not an in-place replacement.

| Area | Before | Proposed revision |
|---|---|---|
| Naming | Placeholder name and open naming | Kinetic Music: Pendulum selected; logo/layout still pending |
| Visual tokens | Navy/teal legacy | #000000 global shell; selected Hyper Magenta with local art/CTA glow |
| FR-001 P1 | English-first, persisted choice | Follow system + synchronized in-app picker, persisted override, safe dirty-state restoration and fallback |
| NFR-16 | English-first and long German P2 | Full resource externalization, plurals/format/IME/accessibility/glyph coverage and no translatable illustration copy from day one |
| FR-104 P2 | Twelve locale coverage when approved | Twelve human-reviewed locales for full parity; final four beyond eight selected separately |
| UX-01 | Generic language list | Native names, reviewed available list, Follow system, apply/recovery/state contracts |
| UX-12 | Generic language preference | Active/system-follow summary and synchronization across picker/system/recreation |
| Alpha | General MVP acceptance | Conditional 25 November 2026 alpha, reviewed attainable subset; no promise of eight validated catalogs |

Complete SRD retains 46 FR + 16 NFR. Complete UX retains UX-00..18 (19). Expected added/removed/renamed ID sets all empty. Only table rows FR-001/FR-104/NFR-16 and UX-01/UX-12 changed; unrelated table rows preserved exactly after newline normalization. All original section content retained except bounded naming/design passages and added locale/alpha contracts. Exact verification: REQUIREMENT_ID_COMPARISON.json and validator, not manual count claims alone.

Proposed P1 families: en (en-US default base; UK overrides only if needed), de-DE, fr-FR, es-ES, ja-JP, ko-KR, pt-BR, zh-Hant Taiwan/Hong Kong. Target is worldwide priority markets, not Europe only. English supports US/UK/Canada/Australia/NZ/Singapore with region-specific formatting. French/Spanish family fallback needs native regional expectation checks. P1 Brazilian Portuguese replaces European Portuguese; no assertion that markets have equal eCPM.

All eight full-resource catalogs: MISSING; no reviewer assigned, no native reviews or primary-flow UAT completed, no fully supported language advertised. English copy in mock UI is not a complete resource inventory. DRAFT/NATIVE_REVIEWED/UAT_PASS progression requires catalog evidence, human review and actual native tests. Do not promote generated text on linguistic confidence alone. Proposed alpha: English first, conditional Japanese/Brazilian Portuguese next with reviewers, rest by capacity and owner decision; eight remains target.

P2 candidates: it-IT, pt-PT, nl-NL, pl-PL, zh-Hans for reachable markets, ar requiring RTL, tr; es-419 regional refinement as needed. They are candidates, not committed final four or low-value labels. Mainland China is outside normal P1 Google Play distribution; Taiwan/Hong Kong are zh-Hant targets. [Source verification and limitations](OFFICIAL_REFERENCE_CHECK.md).

Future architecture recommendations are documented only: complete values/strings.xml English fallback, correct language/region/script qualifiers, one locale authority/storage, Android 13+ system sync and pre-13 host compatibility, safe dirty/playback/export restoration, offline catalogs, system font/glyph fallback, long-string/pseudolocale/RTL-future tests. No XML resource, manifest, Gradle or application code created. Open technical bounds/audio/render/export assumptions remain DRAFT_OWNER_REVIEW.
