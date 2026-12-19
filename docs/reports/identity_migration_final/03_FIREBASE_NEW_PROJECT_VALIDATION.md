# New Firebase project — PASS client validation / backend not verified

Owner input: app/google-services.json, SHA-256 `3858551981877da23461d072f1f9ed6244245d7394da728523839eb4052c6a0e`; exact client `com.arkhdev.kineticpendulum`, project_id `arkh-128d0`, mobilesdk_app_id `1:249852664412:android:0edde96c97446374232499`. Identifiers only; no API key/token exposed. Original and copy are byte-identical. Gradle mismatch guard fails instead of inventing/substituting client config.

Plugin com.google.gms.google-services4.6.0 applied in :app; processDebugGoogleServices and processReleaseGoogleServices executed successfully. Generated and compiled resources match the new owner's client/project. Crashlytics plugin3.0.8 and Performance plugin2.0.2 retained; mapping/symbol upload tasks remain disabled.

Resolved release dependencies: Firebase BOM35.2.0; Analytics24.0.0, Crashlytics21.1.0, Performance23.0.1. GMA Next-Gen1.6.0 and UMP4.0.0 are separate systems. Full dependency report is outside DELTA. No Auth/OAuth, FCM app messaging, App Check, Dynamic Links, Remote Config, database/storage connection or hardcoded legacy callback is implemented in the active source; no new identifier or endpoint was invented.

Runtime physical identity assertions: FirebaseApp options equal the new identifiers, privacy status CONFIGURED, usage analytics OFF and diagnostics OFF. Debug now initializes the valid owner config using the existing opt-in gateway rather than falsely reporting unavailable; no optional analytics/diagnostics opt-in, forced crash, backend delivery or Console receipt is claimed. Settings displayed two enabled, unchecked switches. UMP ad consent is separate and tested with both official EEA choices.

FirebaseInitProvider remains removed to avoid a startup race; explicit init occurs after first UI frame/preferences, Firebase collection flags default false, no login/network prerequisite for core save/play/export. No old package Room/DataStore/preferences/analytics identity was copied. New DB location /data/user/0/com.arkhdev.kineticpendulum/databases/creations.db was verified.

Full physical network-off/reconnect was SKIP: no device-wide network setting was changed; offline guards and bundled on-device models were inspected and pure deterministic tests passed. This is not proof of an actual offline runtime run. Backend product activation/collection receipt remains NOT_VERIFIED.

No current OAuth/App Check feature requires a fingerprint. Once the owner-controlled upload key is valid, its public SHA-1/SHA-256 may be registered in the correct Firebase Android app if a future enabled service needs it; registration has NOT been performed. Upload certificate and a future Play app-signing certificate are distinct.

Final owner-controlled upload certificate SHA-256: `03:29:A5:C2:3B:A8:28:FB:EB:92:1F:54:64:FC:74:03:91:CB:EF:52:AE:00:56:5F:2F:AB:FA:3B:43:EE:91:F9`; public certificate at D:\PROJECT\KEYSTORES\kinetic_arkhdev_upload_cert.pem. This was not registered in Firebase/Play by Codex.
