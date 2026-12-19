# 12 — Golden Keyword Tier-1 Evidence Snapshot — AR-01

**Data**: two user-supplied Google Ads Keyword Planner exports collected 2026-11-11; the underlying period is **2025-10-01 through 2026-09-30**. Export files are **not packaged here**; attach originals separately in the new ChatGPT project to preserve provenance.

| Source file | Data rows | Notes |
|---|---:|---|
| `Keyword Stats 2026-11-11 at 21_03_37.csv` | 181 | English and related terms |
| `Keyword Stats 2026-11-11 at 21_04_17.csv` | 5 | German terms |

## Relevant observed Google Search data
| Keyword | Monthly average shown | 3-month change | YoY change | Ads competition |
|---|---:|---:|---:|---|
| pendulum music | 390 | +50% | 0% | Low |
| pendulum wave | 720 | +51% | 0% | Low |
| polyrhythm visualizer | 320 | +247% | +127% | Low |
| visual music maker | 10 | 0% | 0% | Low |
| kinetic music | 480 | −99% | −40% | Low |
| pendel musik | 30 | +200% | 0% | Low |
| musik visualisierung | 170 | −21% | −48% | Medium |
| pendulum music maker | unavailable | unavailable | unavailable | Unknown |

**Non-negotiable interpretation:** These are **Google Search keyword estimates** from the exports, not Google Play search volume, not evidence for country-level installs, and Ads competition does **not** count direct Android competitors. Export metadata does not conclusively specify selected location, so these numbers **must not be labelled US, UK or DE country volumes**. Data period ends September 2026, before Kinetic Melody's late-October release.

## Search intent filters
- `pendulum music`, `pendulum wave`, `polyrhythm visualizer`: app-adjacent intent to test; some searches may be for physical demonstrations/theory rather than apps.
- `kinetic music`: broad/non-specific; large −99% recent change makes it unsafe as primary demand evidence.
- The proper noun `Pendulum` also refers to a music group; exclude `pendulum band`, artist, album, concert queries.
- `AI music maker`, `AI song maker` are different core product intent and **should not inflate demand** for our offline visual music editor.
- Low or unknown exact term volume is not proof of zero Play demand; users may browse directly in Play Store or arrive from video links.

## Remaining evidence-gathering tasks
- Obtain real Google Play autocomplete for US en-US, UK en-GB, Germany de-DE; save raw queries, timestamp, locale, and ranking, not screenshots alone.
- Confirm active competitor listings with function-core audit per country, especially PenduGalSon.
- Google Trends separate country + interest over time with relative index, not monthly search count.
- Source split organic versus paid is unknown. No APK/third-party metric can prove it.
- D1/D7, session duration, revenue per user, Tier-1 revenue remain **unobserved** until our own test.

## Decision implication
Numbers warrant a **technical and UX prototype** if owner accepts cost/time, **not an unqualified market GO**. Competitor count and US/UK organic demand must be revalidated before full production investment.
