# Phase 01A-R3 — UI audit before implementation

12 November 2026, Asia/Jakarta. Source baseline: 684 files, NO_GIT_REPO. Review: current Compose source, R1/R2 reports and actual R2 screenshots, active authority/design and draft contracts, legacy UX/QA/engine requirements, existing original art/contact sheets, and the forty owner-provided competitor JPEGs (read-only). Competitor evidence establishes appearance only, not behavior. No competitor pixels or media will enter the delivery.

| Item | Baseline finding: default/plain, consistency, hierarchy | Planned remediation |
|---|---|---|
| Home | Strong prior art, but separate floating title/art and flat action cards lack a cohesive hero hierarchy | Single bounded art-led hero, clear create action, matched card shells and section spacing |
| Templates | Generic Material Card, black preview rectangle, different 12dp radius and unstructured metadata | Shared 24dp surface, deterministic preview with editorial index, compact metadata and clear open affordance |
| My Creations | Text-only generic cards, no composition thumbnail/metadata, three equal-weight text actions | Branded library header, actual parameter-derived preview, date/tempo metadata, primary Open and secondary management actions |
| Composer/player | Good R2 custom sliders/sheets but plain header, disconnected transport, no named expanded mode | Grouped header metadata, styled save action, unified transport/control panel and labelled expanded-canvas toggle |
| Settings | Raw full language list fills the page; no section hierarchy or legal/about/support routes | Preferences, Audio, Support & Community, Legal & Information panels; language picker, draft legal routes, actual sharesheet and build version |
| Onboarding | Existing art, localized text, steps and CTA already coherent | Light review; retain flow/art, inherit refined shared CTA typography |
| Dialogs | Custom border exists, but equal text buttons and wrapped action ordering weaken hierarchy | Shared elevated surface, clear title/body and separated action area; primary save, destructive delete, quiet cancel |
| Dropdown/selectors | R2 bottom-sheet selectors already branded and accessible | Retain working selectors; align panel tokens and selected surface with common system |
| Sliders/tabs | R2 live sliders good; tab collapse is undiscoverable and lower controls lack container hierarchy | Preserve live binding/commit behavior; grouped panel, clearer selected tab underline, explicit expanded mode |
| Bottom navigation | Generic Material bar; glyphs always magenta, so inactive icons look active | Compact inset branded surface, selected indicator and checkable semantics, muted inactive glyphs, multiline labels |
| Empty/saved states | Empty image is borrowed from home card and saved cards lack visual identity | New original library art for header/empty composition, meaningful CTA and real saved-state previews |

Card contract: 24dp radius, 1dp quiet violet border, dark controlled surface, no ambient shadow over OLED black; 16–20dp inner spacing; 17–20sp title, 12–14sp supporting copy; 48dp minimum interactive actions. Compose ripple/pressed feedback; selected states have text/semantics plus visible stroke/indicator. Dialogs use 28dp radius, 24dp inner spacing, vertically ordered full-width primary and separated secondary actions. Root stays #000000. Implementation outcomes and remaining limits are recorded in the phase report and smoke results.
