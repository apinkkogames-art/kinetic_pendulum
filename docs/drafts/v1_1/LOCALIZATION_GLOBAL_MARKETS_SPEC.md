# Global priority-market localization specification

Kinetic Music: Pendulum · 12 November 2026 (Asia/Jakarta) · DRAFT_OWNER_REVIEW.
Canonical new localization proposal. No LOCALIZATION_EUROPE_SPEC.md existed at preflight; nothing deleted or superseded in place. Original v1 SRD/UX and R4 remain preserved. This proposal accompanies the complete v1.1 drafts, not Android resources.

## Distribution versus language

A country selection controls distribution; a language catalog controls UI. Country does not force a language or imply revenue. Proposed English resources serve US, UK, Canada, Australia, New Zealand and Singapore; apply regional formatting independently when appropriate. French-speaking Canada/Belgium/Switzerland can initially use reviewed French, with regional terminology only after evidence. LATAM can initially fall back to reviewed Spanish; es-419 is a later candidate, not a separate P1 family. Do not change app language using IP, SIM or store country.

| Country / audience | Product locale target | Initial catalog / formatting plan |
|---|---|---|
| United States | en / en-US | English catalog; US base formatting |
| United Kingdom | en / en-GB | Shared English; regional formatting/overrides only if needed |
| Canada English | en / en-CA | Shared English; local formatting |
| Australia | en / en-AU | Shared English; local formatting |
| New Zealand | en / en-NZ | Shared English; local formatting |
| Singapore English | en / en-SG | Shared English; local formatting |
| Germany | de-DE | Reviewed German |
| Austria / German-speaking Switzerland | de-AT / de-CH | German family fallback; regional checks |
| France | fr-FR | Reviewed French |
| French-speaking Belgium / Switzerland / Canada | fr-BE / fr-CH / fr-CA | French family fallback; native regional review before specific claims |
| Spain | es-ES | Reviewed Spanish |
| LATAM Spanish audience | regional es-* | Spanish family fallback; es-419 candidate later |
| Japan | ja-JP | Japanese, new high priority |
| South Korea | ko-KR | Korean, new high priority |
| Brazil | pt-BR | Brazilian Portuguese replaces pt-PT in P1 |
| Taiwan | zh-Hant / zh-Hant-TW | Traditional Chinese, Taiwan-focused QA |
| Hong Kong | zh-Hant / zh-Hant-HK | Shared Traditional Chinese; Hong Kong wording/format checks before regional claims |

Brazil is a strategically important Android scale target; this is an owner priority, not measured category-specific eCPM. No country, tier or language is labeled unprofitable. Select future work using actual retention/revenue/reviewer capacity, not unsupported AdMob estimates.

Mainland China is **not a normal P1 Google Play consumer distribution market**. Official paid-app availability lists Hong Kong and Taiwan and does not list mainland China. The supplied general availability page currently links paid Android apps to that list; its Google TV or ebook lists are not evidence of general Android app distribution. The paid-app list alone does not prove every free app or this app is available. Mainland strategy requires separate marketplace/regulatory review; developer-account registration eligibility is not consumer Play availability. `zh-Hans` may later serve Singapore/Malaysia audiences reached by Google Play; it is not a mainland launch commitment. [General content availability](https://support.google.com/googleplay/answer/2843119?hl=en), [linked paid-app availability](https://support.google.com/googleplay/answer/143779), checked 12 November 2026. Recheck actual Play Console reach at future release authorization.

## P1 roster, translation state and owners

Allowed resource statuses: MISSING (no complete catalog), DRAFT (catalog exists, not human approved), NATIVE_REVIEWED (native speaker has approved catalog and glossary), UAT_PASS (reviewed catalog passed primary-flow clipping/formatting/device tests). English draft prose is not a complete strings catalog. NON-REVIEWED strings are identified in reports; never insert developer warnings into release UI. Current implementation has no Android resources or runtime translations.

| Family | Product tag / native name | Resource status | Native reviewer | Primary flow UAT | Advertised now |
|---|---|---|---|---|---|
| English | en / English | MISSING | UNASSIGNED | NOT RUN | NO |
| German | de-DE / Deutsch | MISSING | UNASSIGNED | NOT RUN | NO |
| French | fr-FR / Français | MISSING | UNASSIGNED | NOT RUN | NO |
| Spanish | es-ES / Español | MISSING | UNASSIGNED | NOT RUN | NO |
| Japanese | ja-JP / 日本語 | MISSING | UNASSIGNED | NOT RUN | NO |
| Korean | ko-KR / 한국어 | MISSING | UNASSIGNED | NOT RUN | NO |
| Brazilian Portuguese | pt-BR / Português (Brasil) | MISSING | UNASSIGNED | NOT RUN | NO |
| Traditional Chinese | zh-Hant / 繁體中文（台灣／香港） | MISSING | UNASSIGNED | NOT RUN | NO |

Owner appoints reviewer per language and accepts release claims. Codex implements future extraction/consistency tests and reports missing/draft strings. Native reviewers own linguistic accuracy and glossary; QA owns screenshots/format/device evidence; owner owns UAT and final subset. Automated/generated translation alone cannot produce NATIVE_REVIEWED.

25 November 2026 remains an alpha target. Prioritize complete reviewed English and core composer/save/export. Conditional expansion proposal: Japanese and Brazilian Portuguese next if reviewers exist; remaining German/French/Spanish/Korean/Traditional Chinese follow readiness, with no claim of lower market value. Owner selects achievable subset at alpha, even if only English is ready. Architecture externalization is mandatory from the first authorized UI work; eight validated translations are not a deadline promise. FR-104 stays P2 expansion to twelve human-reviewed locales, with final four selected separately by evidence and owner acceptance.

P2 candidates (not committed): it-IT, pt-PT, nl-NL, pl-PL, zh-Hans for reachable markets, ar (RTL effort), tr; es-419 regional refinement as needed. No automatic selection of all candidates as the final four.

## Planned resources — documentation only

| Catalog | Future folder / file | Selection rationale |
|---|---|---|
| Complete English fallback | res/values/strings.xml | Every referenced key, plural and accessibility string exists; en-US base wording |
| UK overrides only when justified | res/values-en-rGB/strings.xml | Only genuinely different strings; no cloned English catalog |
| German family | res/values-de/strings.xml | de-DE base, useful for de-AT/de-CH family fallback |
| French family | res/values-fr/strings.xml | fr-FR base, regional variants only after review |
| Spanish family | res/values-es/strings.xml | es-ES base, future values-b+es+419 if justified |
| Japanese | res/values-ja/strings.xml | ja-JP product tag |
| Korean | res/values-ko/strings.xml | ko-KR product tag |
| Brazilian Portuguese | res/values-pt-rBR/strings.xml | pt-BR, do not represent it as pt-PT |
| Traditional Chinese | res/values-b+zh+Hant/strings.xml | Script-aware target; optional TW/HK overrides only after review |

Folder names above intentionally differ from product BCP-47 tags. Use lowercase resource keys (e.g. language_follow_system, export_stage_encoding), stable namespaced keys, translation context/comments and positional placeholders. Keep plurals in strings.xml by convention, with each locale's required categories; never concatenate fragments or hardcode plural rules. No Android XML files are created in this phase. Validate exact qualifiers with the chosen native toolchain and target devices when foundation is authorized. [Official qualifier rules](https://developer.android.com/guide/topics/resources/providing-resources).

Every key has complete default English, even if a locale omits a key. Production packages and supported-language lists exclude DRAFT/incomplete catalogs to prevent mixed-language primary flows. Explicit unsupported picker choices are not offered; system unsupported languages resolve to a supported match or English. A persisted locale removed in an update resets safely to Follow system and supported/English fallback. Traditional versus Simplified Chinese must be tested explicitly; do not assume cross-script fallback. Portuguese Portugal is not labeled fully localized by Brazilian resources. Reviewed English remains reachable offline. [Default-resource fallback](https://developer.android.com/guide/topics/resources/localization).

## App-language switching and lifecycle proposal

Android 13+ provides per-app language settings; the picker and system must share one authority. Before Android 13, evaluate AndroidX app locales with the actual activity superclass: the backward-compatible context requirement matters for a Compose host. Prefer a verified AppCompatActivity integration with Compose content if selecting AppCompatDelegate; do not assume plain ComponentActivity provides equivalent pre-13 behavior. This is a proposal, not an architecture switch or version lock. Choose exact supported library/host combination at foundation. [Official app-language integration](https://developer.android.com/guide/topics/resources/app-languages).

If AppCompat automatic locale storage is chosen on older versions, do not add independent DataStore locale persistence. If custom storage is necessary, define one writer plus one-time migration/system handoff instead. Decide generated versus manual LocaleConfig exactly once; audit dependency locales so automatic generation does not advertise unreviewed translations. Supported-language picker/config contains only release-ready catalogs, including fallback. No locale library versions, manifest or Gradle configuration is authored now.

First launch follows system unless explicit app preference exists. Follow system clears app override. On foreground resume/recreation reflect system selection and update summary. Apply in-app switch at safe playback boundary after serializing dirty composition/config and UI route/tab/scroll/focus; use save/discard only for an actual data-loss risk. System-triggered recreation must restore without relying on the picker dialog. One immutable export snapshot survives recreation; do not restart export or overwrite user names. Persist canonical musical numeric data independently of display formatting. Verify restart/process-death, deep links and system-to-picker round trips on both API bands later.

## Typography, formatting, offline and QA

Use platform font fallback initially; verify Latin accents, Japanese kana/kanji, Hangul, Traditional Han, punctuation, mixed script and user-name emoji/combining sequences on target Android devices. Candidate font families are system sans and Noto Sans variants, not acquired or license-certified here. No font download or redistribution. Font fallback is not proof of equal layout on all OEMs.

Formatting uses effective user regional locale where available: language does not force a country. Tests include US/UK dates and 12/24-hour preferences, comma/dot decimals, grouping, negative values, zero/one/many counts and locale-aware plurals. Parse display input with locale rules but serialize canonical numbers; preserve entered composition names and normalize only per the future approved validation contract. Offline catalog selection requires no network/API/backend/runtime translation service.

Future test matrix: all eight target catalogs plus en-GB/en-CA/en-AU/en-NZ/en-SG regional formats; de-AT/de-CH; fr-CA/fr-BE/fr-CH; es-MX fallback; pt-PT fallback boundaries; zh-Hant-TW/HK, zh-Hans-SG, unsupported id-ID and ar. Test missing key, removed locale and empty locale list. Run first launch/onboarding/Home/Templates/Composer/save/creations/export/errors/settings/help, dirty switching, restart and system app-language sync at 360/393dp, font 1.0x/1.3x, keyboard and TalkBack. Capture glyph and overflow evidence per locale. en-XA long/accented and ar-XB RTL pseudolocales are debug-only future checks; no release claim. [Android pseudolocale checks](https://developer.android.com/guide/topics/resources/pseudolocales).

Arabic remains future candidate: start/end layout, directional icons, mixed bidi user text, focus/read order and meaningful non-mirroring of music controls/timeline must be designed and reviewed separately. No RTL implementation is claimed. Every test above is NOT RUN in Android during 00B-01; only separately reported static English browser placement simulations run here.
