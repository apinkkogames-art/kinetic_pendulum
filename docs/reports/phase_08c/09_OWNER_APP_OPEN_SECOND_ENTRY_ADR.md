# 08C owner App Open follow-up — second entry and every safe background return

15 November 2026, Asia/Jakarta. During the authorized 08C execution the owner reported that App Open was too rare and explicitly requested: consent/onboarding on the first opening; App Open from the second opening and on subsequent re-entry after background/standby. This later direct instruction supersedes the earlier third-entry plus musical-engagement threshold, Home-only return and three-second debounce from 08B-R2. It does not authorize live ads or a new phase.

Observed source causes: `AdPolicy` required `entries >= 3` and `history.engaged`; `AppEntryBoundary` required an explicit user-leave hint and three seconds away; `AdsOrchestrator.pause/show` recognized only Home for warm return. Cold startup immediately evaluates before fresh consent/SDK loading and has no persisted SDK creative after process death. These were real reasons, not guarantees of server fill.

Implementation: App Open eligibility begins at entry two without requiring musical work; an actual safe onStop/onResume boundary counts even below three seconds and for screen standby without onUserLeaveHint. Passive Home/Songs/Templates/My creations can evaluate before resumed interaction. Rotation, pause without stop, mandatory consent, settings, editor, active audio, camera, recording, export, overlays and existing fullscreen protection remain. App Open-to-App Open has no cooldown; cross-format safety remains.

App Open manual loading is prioritized before interstitial loading. Callback success only caches, so no late ad is introduced over interactive content. No artificial startup delay, fake loading, injected consent, persisted ad creative, live unit or synthetic engagement is added. No-fill, offline, unready/expired creative, process death and protected work can still produce an explicit skip. Every actual opportunity and SDK impression must be reported independently; 'every re-entry evaluated' is not a promise of a guaranteed impression.

Signed artifacts and evidence created before this follow-up are baseline evidence, not final proof of this policy revision. New tests and exact-APK physical callback evidence are required before final delivery. Owner UAT remains pending.

Official format/lifecycle context: [Google Next-Gen App Open documentation](https://developers.google.com/admob/android/next-gen/app-open). The owner instruction sets this project's entry-two policy; the documentation is not used to claim guaranteed fill or approval.
