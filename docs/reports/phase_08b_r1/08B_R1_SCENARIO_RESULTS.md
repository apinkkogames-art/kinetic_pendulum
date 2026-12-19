# Executed physical scenarios and missing gates

Device: POCO 24069PC21G, API 36, USB df286ab3, physical (not an AVD). Application com.kineticmusic.pendulum, testOnly. All source/build changes are bounded to 08B-R1.

|Evidence file|Actual runner outcome|Detail|
|---|---|---|
|physical_browse_final.txt|PASS_EXECUTED_ASSERTIONS_OWNER_PENDING||
|physical_exports_final.txt|PASS_EXECUTED_ASSERTIONS_OWNER_PENDING||
|physical_final_catalog.txt|PASS_EXECUTED_ASSERTIONS_OWNER_PENDING||
|physical_final_navigation.txt|PASS_EXECUTED_ASSERTIONS_OWNER_PENDING||
|physical_final_session_exports.txt|PASS_EXECUTED_ASSERTIONS_OWNER_PENDING||
|physical_flows.txt|PASS_EXECUTED_ASSERTIONS_OWNER_PENDING||
|physical_layouts.txt|PASS_EXECUTED_ASSERTIONS_OWNER_PENDING||
|physical_locales.txt|PASS_EXECUTED_ASSERTIONS_OWNER_PENDING||
|physical_navigation.txt|PASS_EXECUTED_ASSERTIONS_OWNER_PENDING||
|physical_owner_appopen.txt|PASS_EXECUTED_ASSERTIONS_OWNER_PENDING||
|physical_owner_record_hand.txt|PASS_EXECUTED_ASSERTIONS_OWNER_PENDING||
|physical_owner_record_share_face.txt|PASS_EXECUTED_ASSERTIONS_OWNER_PENDING||
|physical_performance_face.txt|PASS_EXECUTED_ASSERTIONS_OWNER_PENDING||
|physical_performance_hand.txt|FAIL|Check failed.|
|physical_performance_hand_owner_repeat.txt|PASS_EXECUTED_ASSERTIONS_OWNER_PENDING||
|physical_performance_hand_retry.txt|PASS_EXECUTED_ASSERTIONS_OWNER_PENDING||
|physical_record_face.txt|PASS_EXECUTED_ASSERTIONS_OWNER_PENDING||
|physical_three_formats_browse.txt|PASS_EXECUTED_ASSERTIONS_OWNER_PENDING||
|ump_eea_initial_refuse.txt|PASS_EXECUTED_ASSERTIONS||
|ump_eea_options_accept.txt|PASS_EXECUTED_ASSERTIONS||
|ump_eea_options_manage.txt|PASS_EXECUTED_ASSERTIONS||
|ump_us_us_optout.txt|PASS_EXECUTED_ASSERTIONS||
|ump_us_us_reopen.txt|PASS_EXECUTED_ASSERTIONS||

Runner PASS means only its executed assertions; inspect each JSON field for whether fullscreen was actually observed. A failed first system-Back automation attempt is retained; app-button retry is separately identified. An early browse runner interrupted by starting another instrumentation process is retained and superseded by the complete sequential rerun. Neither is concealed as a product PASS. The phone accepts in-app accessibility actions; official ad X dismissal is distinct from a system Back that SDK/OEM may ignore.

Placement-by-placement counts, including every missing/conditional placement, are in the matrix and event trace. First-ever app installation was not recreated by clearing data. The registered QA device used the official UMP reset API in instrumentation only for the first-required-form test; music data/favorites were preserved. App Open positive proof, if present in the appopen scenario, is a real retained-process task relaunch. Process-death cold-start positive remains NOT_OBSERVED; expired/missing caches skip. Collapsible/banner format is removed by owner, not an outstanding fill gate. No-fill/failure paths are deterministically tested; a real Google no-fill is not asserted unless logged. Rolling cap is tested deterministically, not by farming eight live impressions. NORMAL/shared 89s/90s, one/two distinct actions, idempotency, cold/warm/startup, persistence and privacy-gate cases ran in JVM tests.

Physical camera/recording/UMP coverage is exactly the rows above. Unexecuted refusal/manage/offline/restart variants remain NOT_TESTED, even if prior 08B reports covered related happy paths. Owner listening and UX observations are scoped to their specific samples; phase-wide owner acceptance stays pending.
