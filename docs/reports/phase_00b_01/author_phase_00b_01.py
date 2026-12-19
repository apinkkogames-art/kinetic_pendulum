"""Create bounded draft revisions from preserved originals; fail on unexpected text.
Design sources are authored separately. Never overwrite a pre-existing draft.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DRAFT = ROOT / 'docs/drafts/v1_1'

def create(relative, text):
    target = ROOT / relative
    if target.exists():
        raise FileExistsError(f'Preserve existing owner file: {target}')
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text.strip() + '\n', encoding='utf-8', newline='\n')

def replace(text, old, new):
    assert text.count(old) == 1, repr(old)
    return text.replace(old, new)

srd = (ROOT/'docs/reference/design_pack_v1/docs/03_SRD_PRODUCT_REQUIREMENTS.md').read_text(encoding='utf-8')
srd = replace(srd, '# 03 — System Requirements Document (SRD) v1.0', '# 03 — System Requirements Document (SRD) v1.1')
srd = replace(srd, srd.splitlines()[2], '**Product:** Kinetic Music: Pendulum. **Baseline:** v1.0 preserved; revision 12 November 2026 (Asia/Jakarta). **Status:** DRAFT_OWNER_REVIEW. Android native Kotlin/Compose; global priority-market localization target; offline core; AdMob optional staged. Selected visual direction: true-black #000000 shell, Hyper Magenta #FF2BB5 / #19F1FF / #8854FF, sparing #FFCF58. This is a requirements draft, not authorization to code. Entire document is not LOCKED.')
srd = replace(srd, '**Creator casual (US/UK, mobile first):**', '**Creator casual (global priority markets, mobile first):**')
srd = replace(srd, '| FR-001 | English as first locale, optional skip onboarding; language choice persisted | First-run and restart tests |', '| FR-001 | P1 system-default app language plus in-app picker; persist explicit selection, synchronize with system per-app settings, allow Follow system, English fallback; optional skippable onboarding. Safely preserve dirty editor, navigation and playback state when locale changes/recreation occur | First-run, restart, system/picker synchronization, unsupported locale, Follow system, dirty editor/process recreation tests; see localization spec |')
srd = replace(srd, '| FR-104 | 12 locale coverage when owner approves languages; QA required for each | Layout and translation QA |', '| FR-104 | P2 full parity requires 12 human-reviewed localizations; expand from proposed eight P1 language families with final four chosen by evidence and owner approval, not by automatic promotion of all P2 candidates | Native proofreading and primary-flow layout/formatting UAT for every advertised locale; no full-parity claim before acceptance |')
srd = replace(srd, '| NFR-16 | Localization | English core first, no hardcoded text; UX works with long DE text in P2 |', '| NFR-16 | Localization | Externalize all UI text from day one, including semantics/errors/plurals and parameterized messages; locale-aware date/time/decimal/number formatting; Latin/Japanese/Hangul/Traditional Han font and glyph coverage, IME/user text, 360/393dp and 1.3x text accessibility; no translatable words in illustrations; unsupported/unreviewed locales use complete English fallback. Human proofreading and clipping/formatting UAT gate each advertised locale |')
srd = replace(srd, '1. Brand name / icon / style sign-off.', '1. Name Kinetic Music: Pendulum and true-black/Hyper Magenta direction selected; final mark, artwork and screen details still need owner sign-off.')
srd += '''

## 10. Global localization and conditional alpha gate — DRAFT_OWNER_REVIEW

Target: **25 November 2026 alpha MVP**, not full parity or store launch. Localizable architecture and complete English fallback start with future authorized native foundation. Eight reviewed translations are a target, not an implemented fact or a reason to displace core composer/save/export. No Android resources are created in phase 00B-01.

Proposed P1 eight language families: English `en` (default, `en-US` base formatting, `en-GB` overrides only when evidenced); German `de-DE`; French `fr-FR`; Spanish `es-ES`; Japanese `ja-JP`; Korean `ko-KR`; Brazilian Portuguese `pt-BR`; Traditional Chinese `zh-Hant` with Taiwan-focused QA and Hong Kong review. Full mapping, resource plan and acceptance: [global markets spec](LOCALIZATION_GLOBAL_MARKETS_SPEC.md).

Current full-resource translation status for **each of all eight**: `MISSING`. No locale is NATIVE_REVIEWED or UAT_PASS. Status progression: `MISSING / DRAFT / NATIVE_REVIEWED / UAT_PASS`. English prose in this document is not an implemented/reviewed strings catalog. Never advertise a language as fully supported without translation, human proofreading and primary-flow clipping/formatting UAT. Exclude incomplete languages from the advertised picker/system supported-language list and ship English fallback until ready.

Recommended achievable alpha subset: fully reviewed English first; conditional next candidates Japanese and Brazilian Portuguese if reviewers are available, then German/French/Spanish/Korean/Traditional Chinese according to reviewer readiness. This is a capacity proposal, not a market-value ranking; owner decides final subset at alpha. No number of locales is promised before evidence.

P2 candidates: Italian `it-IT`, European Portuguese `pt-PT`, Dutch `nl-NL`, Polish `pl-PL`, Simplified Chinese `zh-Hans` for Google Play-reachable markets such as Singapore/Malaysia, Arabic `ar` with future RTL work, Turkish `tr`. Select final four for FR-104 separately; P2 is not a claim of low market value.

Country distribution differs from language coverage. One English catalog initially serves US/UK/Canada/Australia/New Zealand/Singapore with local formatting. Brazil is strategically important for Android scale; neither any tier nor country guarantees app-specific AdMob eCPM. Mainland China is not a normal Google Play P1 market; Taiwan/Hong Kong are the intended Traditional Chinese audience. Mainland distribution needs a separate marketplace/regulatory strategy. Developer registration eligibility is not consumer app availability. Sources and verification limitations are recorded in the global spec.

Technical assumptions (bounds, scale/pattern catalog, minSdk, audio/GL/export feasibility) remain DRAFT_OWNER_REVIEW and unchanged by this localization revision. Active phase IDs come from docs/authority/04_PHASE_GATES.md, not older roadmap numbering. No hidden requirement reductions or automatic phase progression.
'''
create('docs/drafts/v1_1/03_SRD_PRODUCT_REQUIREMENTS_v1.1.md', srd)

ux = (ROOT/'docs/reference/design_pack_v1/docs/06_UI_UX_DESIGN_SYSTEM_AND_SCREENS.md').read_text(encoding='utf-8')
ux = replace(ux, '# 06 — UI/UX Design System & Screen Specification v1.0', '# 06 — UI/UX Design System & Screen Specification v1.1')
ux = replace(ux, ux.splitlines()[2], '**Status: DRAFT_OWNER_REVIEW; screen details are NOT APPROVED / NOT LOCKED.** Kinetic Music: Pendulum, revision 12 November 2026 (Asia/Jakarta). Selected owner direction is true black / Hyper Magenta; full layouts, typefaces and all states require review. Native Kotlin/Compose; browser composites are illustration-placement simulations only.')
ux = replace(ux, 'Working name **Pendulum Music Studio**; naming not locked. Design original, not copy of competitor glow palette or screenshots.', 'Selected title **Kinetic Music: Pendulum**. Original design; final symbol and screen layouts await owner review. Global screen/status/navigation/empty-space background is exactly #000000. Gradients and bloom are local to art and selected CTA; no starfield or full-page navy wash.')
for old,new in [
('| Background dark | `#0B101B` | main screens |','| Background dark | `#000000` | all application shell / status / navigation / empty areas |'),
('| Surface dark | `#141D2D` | panels/cards |','| Surface dark | `#151329` | local panels/cards |'),
('| Elevated surface | `#1E2B3D` | modal/sheet |','| Elevated surface | `#201839` | local modal/sheet |'),
('| Text primary | `#F3F6FF` | main body |','| Text primary | `#FCFAFF` | main body |'),
('| Text secondary | `#A7B5C8` | guidance |','| Text secondary | `#ADABD1` | guidance |'),
('| Accent aqua | `#39DAD4` | primary action |','| Neon magenta | `#FF2BB5` | primary art / selected CTA |\n| Neon cyan | `#19F1FF` | complementary luminous accent |'),
('| Accent indigo | `#8585FA` | secondary / selected |','| Neon violet | `#8854FF` | local depth / gradient bridge |'),
('| Warning | `#F5C56C` | unsaved / low storage |','| Warning / event gold | `#FFCF58` | sparing warning / transient note flash |'),
('| Error | `#FF777E` | export fail |','| Error | `#FF647E` | export fail |'),
('| Canvas | near-black gradient custom | large animation |','| Canvas | `#000000` underlay; local focused glow | large animation, no wallpaper |'),
('| Dynamic Color | optional alternative, not allowed to degrade canvas contrast | owner review |','| Dynamic Color | excluded from alpha proposal unless separately approved | must not override selected owner identity |'),
('| UX-01 | Language | languages, selected indicator, Continue/Skip if optional | loaded | 1st run / settings |','| UX-01 | Language | Follow system, available reviewed language names in native script, selected indicator, Continue/Skip if optional; English fallback | loaded / applying / preserved dirty state / failure recovery | 1st run / settings / system sync |'),
('| UX-12 | Settings | audio, quality, language, privacy options, About/Help, legal | ready | → home |','| UX-12 | Settings | audio, quality, language summary and picker, Follow system, privacy options, About/Help, legal | ready / language applying / restored after recreation | → home / UX-01; system locale reflected |'),
('│ [mark] Pendulum Studio     [gear]  │','│ [mark] Kinetic Music      [gear]  │\n│        PENDULUM                    │')]:
    ux = replace(ux,old,new)
old='Dark theme first is a design proposal. If owner requires Light and Dark parity, create separate approved comps and QA both. Background of live canvas can remain dark in Light mode for artistic consistency while surrounding UI changes. No claim all states designed before walkthrough.'
ux = replace(ux,old,'True-black #000000 / Hyper Magenta is the selected owner direction. Alpha is proposed dark-only; light theme needs separate authorization and comps. Screen details still require walkthrough and UAT; selected colors do not approve every layout.')
ux += '''

## Global language UX contract — DRAFT_OWNER_REVIEW

The proposed P1 roster and statuses are owned by [LOCALIZATION_GLOBAL_MARKETS_SPEC.md](LOCALIZATION_GLOBAL_MARKETS_SPEC.md). It supersedes English-only/P2-only locale assumptions in older R4 prose without changing immutable references. All 19 original screen IDs above are preserved. P2 routes remain unavailable in P1 until functional; Home keeps a separate Create CTA plus available Templates / My Creations / Settings. No fourth art sample is created here.

UX-01: Follow system is the initial choice; resolve only ready/advertised languages, else complete English fallback. Target native-script names (not translated UI resources): English; Deutsch; Français; Español; 日本語; 한국어; Português (Brasil); 繁體中文（台灣／香港）. Review names and regional expectations with native speakers. Do not use flags as language identifiers. Target languages without passed reviews are excluded from the released picker and system list. A scrollable list, wrapping rows, selected semantics and >=48dp targets must remain usable at 360/393dp and text 1.3x. List order and wording await owner review.

UX-12: display active app language and whether it follows system; reopen UX-01 without losing settings scroll/focus. Android 13+ system selection and picker share a single locale authority; pre-13 integration must be selected after the actual activity superclass is known. Return from system settings refreshes the summary without stale custom persistence. Do not mutate music pitch, seed, tempo, user-created names or canonical preset identifiers on language change.

Safe switching: snapshot unsaved editor fields/config, dirty flag, route, selected tabs, scroll and playback intent before recreation. In-app changes while playing offer a deliberate safe pause boundary; export uses an immutable snapshot and is never restarted by locale changes. System-triggered recreation cannot be gated by a dialog, so restoration must work independently. Preserve pending save/export status through lifecycle recreation; save/discard prompts use the current locale. Process-death restore and crash recovery need future native tests, not browser simulation.

Layout/glyph gate: test every primary UX-00..13 flow, errors, dialogs, accessibility semantics and keyboard at 360/393dp and text 1.0x/1.3x. Japanese kana/kanji, Hangul, Traditional Han, Latin accents and combining marks must render without tofu, clipped ascent/descent or unexpected line-height. Use installed Android font fallback first; no unlicensed bundled fonts. Candidate families only: system sans or separately license-verified Noto Sans variants. Do not download fonts here. Multiline labels and increased row height take priority over ellipsis on critical actions. Avoid fixed heights that clip long German or non-Latin strings.

No translatable copy in SVG/WebP/Lottie; titles and controls are native text outside illustrations. Resource-backed plurals, complete messages with positional arguments, locale-aware numbers/date/time and TalkBack descriptions share translation QA. User-created names remain unchanged; invariant serialized numeric values never depend on locale decimal separators. RTL Arabic is future P2 candidate work: start/end placement, bidi user content, mirrored directional icons and unchanged music/time-axis semantics need a separately reviewed design.

25 November 2026 alpha gate: English-ready subset first, additional languages only after human proofreading and clipping/formatting UAT. Current full-resource status for all eight targets is MISSING. Browser 360/393dp contact sheet and 1.3x English simulations are design evidence only; no translation accuracy, Android glyph coverage, native UI or device UAT PASS is claimed.
'''
create('docs/drafts/v1_1/06_UI_UX_DESIGN_SYSTEM_AND_SCREENS_v1.1.md', ux)

create('docs/drafts/v1_1/ADR_00B_01_BOUNDED_SAMPLE_AND_GLOBAL_L10N.md', '''
# ADR-00B-01 — Bounded samples and global localization proposal

Date: 12 November 2026 (Asia/Jakarta). Status: PROPOSED / DRAFT_OWNER_REVIEW for product changes.

Execution evidence: owner supplied CODEX_PHASE_00B_01_HYPER_MAGENTA_ASSETS_GLOBAL_MARKETS_R2.md and asked “jalnkan dengan presisi”. This later request authorizes precisely phase 00B-01. The file is a task specification adopted by that request, not an independent authority to perform unrelated work. Prompt hash and verbatim project copy are recorded in BASELINE_INVENTORY.json and codex/prompts. No silent promotion of authority documents or retroactive owner approval of 00C UAT.

Older AGENTS/README/charter phase wording still says 00C-00 only. Latest explicit owner request resolves execution scope for this task only, under the existing document-authority priority. Preserve those files and the prior reports. The 00C owner checklist is not marked PASS on the owner's behalf. Execution authorization is separate from acceptance of drafts and art.

Produce exactly original mark + Templates card + Hear motion artwork, derivations and review evidence. Do not produce Create hero, other cards/pages/icons/audio/Lottie/Store media. No app, Kotlin, Gradle, APK, native build, Git initialization/commit/push. Stop at owner review; 00B-02 and all native phases are NOT AUTHORIZED.

Proposal: move localization architecture to P1 with eight target language families; retain FR-104 twelve human-reviewed full-parity locales; publish only reviewed and tested languages. Scope does not change music/export assumptions. Mainland China needs a separate distribution strategy; Traditional Chinese targets Taiwan/Hong Kong. Owner must accept roster, reviewed alpha subset, visual samples and all screen details before those drafts become a baseline.
''')

create('docs/drafts/v1_1/LOCALIZATION_GLOBAL_MARKETS_SPEC.md', '''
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
''')

matrix = '''
# Competitor visual reference matrix

Status: DRAFT_OWNER_REVIEW. Phase 00B-01, 12 November 2026 (Asia/Jakarta).

## Evidence boundaries

Optional KINET DEISNG COMPOTITOR.zip: NOT AVAILABLE in project root or design/reference/competitor. No competitor screenshot binaries were available for direct inspection, extraction or hashing. The owner's phase prompt describes 17 portrait 610x1356 screenshots; observations below are PROMPT_REPORTED, not direct visual inspection or runtime verification. Actual file order and names are unknown; the index reserves slots without inventing associations. Existing R4_Home_393.png and R4_Composer_393.png were visually inspected as OUR R4 references, not competitor screenshots.

| Reserved screenshot index | Actual filename/order | Dimensions | Inspection status / UX assignment |
|---|---|---|---|
'''
for i in range(1,18):
    matrix += f'| S{i:02} | NOT AVAILABLE / UNASSIGNED | 610x1356, prompt-reported only | NOT INSPECTED; no invented per-file mapping |\n'
matrix += '''

## Grounded groups, mapping and gaps

| Group | Observed according to prompt | Unverified / missing | Our UX / phase | Asset response |
|---|---|---|---|---|
| Home | Four cards: Templates, Songs, Hand Music, My Creations | Interaction, scroll/insets, quality at other widths | UX-03 P1; Songs/Hand Music P2 only | One original Templates card; separate Create CTA; unavailable P2 features hidden |
| Onboarding | Three pages | Actual copy, per-file order, transition/runtime behavior | UX-02 P1 | Only Hear motion original sample now; two pages deferred |
| Language | Twelve entries, including French/Spanish/Portuguese-Portugal, no German/Italian shown | Entire roster, native integration, translation correctness | UX-01 / UX-12 P1 target; FR-104 P2 | Proposed global eight includes German/Japanese/Korean/pt-BR/zh-Hant; never assume all exist |
| Templates | Categories and two-column thumbnails | Actual playable presets/filter behavior | UX-04 P1 | Source thumbnails must later reflect our engine; art sample not a playable template |
| Creations | Empty screen | Filled grid/actions/save durability | UX-07 P1 | Empty/filled states need later comps; no extra asset here |
| Settings | Settings screen | Actual preferences/persistence/privacy | UX-12 P1 | Native settings copy/state contract later |
| Hand Music | Camera, tone, key, tutorial, record screens | Tracking accuracy, record media integrity, permissions/privacy | UX-15/16/17, help mapping UX-13, all camera work P2 | No Hand Music art/model/audio copied or created |
| Composer | NO complete journey shown in provided description | All composer controls, timing, playback, dirty state | UX-05/06/08 P1 | Our R4 reference is concept only; separate music/render/state gates |
| Export | NO complete journey shown | Setup/progress/cancel/retry/result/media validation | UX-09/10/11 P1 | No competitor export evidence asserted; future native spike |

Use artwork prominence, legible typography, compact premium cards and luminous focus as a quality bar. Do not trace pixels, reuse artwork/color arrangements/text/audio/models or claim proven behavior. Original samples use newly authored vector geometry. No competitor screenshot under design/source or design/export; no competitor archive in handover. R4 concept star dots and whole-screen gradients are not carried into new shell/asset artwork.
'''
create('docs/drafts/v1_1/COMPETITOR_VISUAL_REFERENCE_MATRIX.md',matrix)
print('Created complete SRD/UX drafts, global localization spec, evidence matrix and proposed ADR.')
