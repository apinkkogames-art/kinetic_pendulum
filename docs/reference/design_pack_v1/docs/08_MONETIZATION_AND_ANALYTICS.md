# 08 — AdMob Strategy, Tier-1 Monetization & Growth Measurement

## Objectives
Maximise **retained active creative users** and sustainable AdMob impressions, not interruption rate. Core must run offline. No assumptions about US/UK share or eCPM from competitor's global download estimates.

## Suggested tier-based ads (pending owner approval)
| Placement | MVP status | Proposed operation | Restrictions |
|---|---|---|---|
| Home / Template catalog native | P2 | One clearly labelled placement after meaningful content | No UI imitation of presets |
| My Creations native | P2 | One ad in scroll list at naturally separated section | Never cover saved files or play buttons |
| Rewarded export quality/extra presets | P2 experiment | Opt-in only; disclose reward clearly | Never make core 720p export unavailable offline because ad couldn't load |
| Interstitial | P2 restricted | Consider only at a natural non-music transition, with frequency caps | **Never** opening app, entering editor, inside live playback, recording, while exporting, immediately after Save |
| App-open | **Not recommended** | Omit | Stronger onboarding without intrusive ad |
| Banner in live canvas | **Prohibited by UX requirement** | Omit | Avoid obscuring music visualization |

## User consent
- Integrate Google UMP where SDK enabled; call `requestConsentInfoUpdate` at each launch; `loadAndShowConsentFormIfRequired` as instructed by latest SDK docs, then only request ads if appropriate.
- Provide privacy options link when required. Test US and EEA/UK scenarios, denied consent, no internet, age-appropriate settings, IAB/GDPR requirements.
- Development uses official test ad unit IDs only; never live ads during automated tests.
- In P1, keep Monetization as disabled interface/stub to avoid 3rd-party deps until core stable; if owner wants AdMob in release v1.0, require separate gate.

## Optional Remove Ads business model
- User's desired monetization primarily AdMob, not mandatory subscription. Optional **one-time Remove Ads** may be considered; no price/SKU decided.
- If owner chooses IAP, use current Play Billing and test purchase/restore/refund/offline entitlement handling. Do not claim parity with competitor's pricing tiers without data.
- Rewarded ads should be optional and have accessible fallback for offline users; do not lock essential creative functions behind forced online ad.

## Proposed instrumentation (privacy reviewed)
- `first_open`, `onboarding_completed`, `first_composition_played`, `template_selected`, `composition_saved`, `composition_reopened`, `export_started`, `export_succeeded`, `export_failed`, `export_cancelled`, `share_clicked`, `handmusic_started` (P2), `gesture_recording_succeeded` (P2), `ad_request`, `ad_impression`, `ad_dismissal`, `ad_reward_earned`.
- No user-created song titles, sample waveforms, gallery media, file paths, hand landmark coordinates, audio, camera frames in analytics payload.
- Event schema: timestamps coarse, app version, platform tier, geo as privacy-permitted, feature kind, failure category; no raw identifiers unless truly needed and consented.

## Experiment design and KPIs (hypotheses, not targets measured)
| KPI | Why | Initial exploratory gate (owner may revise) |
|---|---|---|
| Time to first melody | onboarding friction | median ≤45s |
| First-save rate | user understands value | ≥20% of first-run cohort (hypothesis) |
| Export completion | core creator value | ≥90% of started exports on supported profiles |
| Export-to-share rate | organic video loop | observe > baseline; no threshold without cohort data |
| D1 / D7 | true retention | measure cohort; don't estimate from installs |
| Sessions/user/week | repeat use / AdMob | cohort by organic source, creative segment |
| Average active minutes | ads opportunity | measure; exclude background audio when not engaged |
| Ads/user/day | intrusion | initially cap conservatively; optimize retention before ARPDAU |
| eCPM/geo, fill rate | monetization | use AdMob real reports after test rollout |

## Growth / ASO
- Google Play listing and short video showcases actual app-made visuals; no competitor screenshot, no fake claims, no trademark confusion.
- Positioning tests: `Pendulum Music Maker`, `Visual Music Creator`, `Polyrhythm Art Studio`; keyword demand as hypothesis only.
- Viral loop: share a clean 9:16 music clip (not forced watermark) → recipient curiosity → organic install; test actual attribution before forecasting.
- Germany language and app-store descriptions require translation QA and keyword validation; don't assume volume from global search CSV.

## Financial model guardrail
Monthly gross ads = `DAU * adsImpressionsPerActiveUserPerDay * days * eCPM / 1000` subject to actual fill, geographic mix, policy and seasonality. **Inputs unknown** until real cohort test; no guaranteed income statement. Also consider SDK revenue-share terms, operating costs, taxation and refund/chargeback if IAP enabled.

## Reference
Google UMP Android documentation: https://developers.google.com/admob/android/privacy . Google Mobile Ads policies / interstitial best practices must be rechecked at implementation date.
