# Policy and opportunity map

One orchestrator, official UMP eligibility/generation gate, SDK-owned attribution/AdChoices/click handling, no production ad units. Opportunities are consumed even on skip, before destination/result interaction. No delayed queue.

|ID|Surface|Format|Expected|Guard / exclusion|
|---|---|---|---|---|
|AO-01|First-ever open|APP_OPEN|SKIP|First-ever launch; consent first|
|AO-02|Startup|APP_OPEN|CONDITIONAL|Third process entry + prior real work + genuine loading + cache ready; never delay Home|
|AO-03|Foreground|APP_OPEN|CONDITIONAL|Meaningful history, >=30min away, genuine loading; short switch skips|
|IN-01|Composer|NORMAL|CONDITIONAL|Saved composition, stable session ID; before destination|
|IN-02|Songs / Song|NORMAL|CONDITIONAL|Stable preview session; ordinary selection/back never counts|
|IN-03|Hand Music|NORMAL|CONDITIONAL|>=3 musical commands spanning >=5s; camera and audio stopped|
|IN-04|Face Music|NORMAL|CONDITIONAL|>=3 musical commands spanning >=5s; camera and audio stopped|
|IN-05|Hand recording|RECORDING|CONDITIONAL|Verified private MP4; independent recording clock; no ad on later Save/Back|
|IN-06|Face recording|RECORDING|CONDITIONAL|Verified private MP4; independent recording clock; share without Gallery; no retry after skip|
|IN-07|Composer export|EXPORT|CONDITIONAL|No separate export cooldown; shared gap/actions/cap still apply|
|NA-01|Home|NATIVE|CONDITIONAL|All viewport sizes; final app has no banner|
|BA-01|Home|BANNER|EXCLUDED|REMOVED_BY_OWNER: final app uses App Open, Native and Interstitial only|
|NA-02|Songs|NATIVE|CONDITIONAL|No slot for 1-3 results, one segment slot, SDK AdChoices/clicks|
|NA-03|Face catalog|NATIVE|CONDITIONAL|Not in active performance|
|NA-04|Hand recordings|NATIVE|CONDITIONAL|No synthetic media or empty placeholders; no player/dialog ad|
|NA-05|Face recordings|NATIVE|CONDITIONAL|Camera off; short lists skip|
|NA-06|Templates / Creations|NATIVE|CONDITIONAL|One separated slot, outside clickable content panel|
|NA-07|Export result|NATIVE|EXCLUDED|Current results use constrained dialogs/player controls; no safe standalone passive area|
|BA-02|Additional pages|BANNER|EXCLUDED|REMOVED_BY_OWNER: no banner unit, request, renderer or placement remains|
|NO-01|Editor / Camera / Record|NONE|SKIP|No new embedded/fullscreen request while actively creating; pending network callbacks may finish|
|NO-02|Privacy / Permission / Error|NONE|SKIP|UMP gate and overlay invalidation protect these flows|
|NO-03|Ordinary Back / cancel / fail|NONE|SKIP|No general ad-on-navigation rule; cancel/error consumes performance|

Latest timing authority is 09_OWNER_RECORDING_BOUNDARY_ADR.md; earlier global-90s results are historical and labeled by rule_revision. Full measured results: 08B_R1_AD_PLACEMENT_MATRIX.csv and 08B_R1_AD_EVENT_TRACE.csv. Shared cache loads cannot honestly be assigned to a future completed-work placement. Render/load alone never count as an impression. Foreground=false in an SDK show callback can describe the host pausing for the official fullscreen AdActivity; eligibility was checked before presentation.

Primary references reviewed: [interstitial placement](https://support.google.com/admob/answer/6201362), [recommended transitions](https://support.google.com/admob/answer/6201350), [App Open](https://developers.google.com/admob/android/next-gen/app-open), [banner cautions](https://support.google.com/admob/answer/6275345), [native attribution](https://developers.google.com/admob/android/next-gen/native/advanced). Numeric frequency defaults are the owner's product choices.
