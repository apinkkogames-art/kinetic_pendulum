# ADR 08A-04/05 — real project and physical-device continuation

Authority: latest direct owner instructions during this ongoing 08A task. Completed foundation/emulator work was retained; no restart or successor phase.

The production project/registration/JSON became available after the initial missing-config implementation. Its exact production package cannot be used as if it matched `.debug`. Chosen solution: a dedicated testOnly `firebaseQa` build with the unchanged production applicationId and existing debug signing; regular `.debug` and release signing/identity remain intact. Real plugins/config are activated only by explicit QA build property. One project, no additional Firebase app registration or dummy JSON. Config stays local and outside ZIP.

Before each first installation, verify explicit device identity, package absence, candidate package/testOnly/certificate and test-package identity. Existing unknown production installs are never overwritten; repeat QA install is allowed only for a session-owned matching testOnly installation/certificate. On physical POCO both QA packages were absent, so one new app install and one instrumentation APK were performed. Existing `.debug` owner app was never reinstalled.

The latest owner requested physical POCO after USB reconnection. No further emulator call followed. Model24069PC21G/API36 was verified. The narrow app-specific DebugView property was temporarily set as necessary for explicitly requested real DebugView validation, then restored exactly; no OS volume/network/display/developer-option change. Analytics/diagnostics choices belonged only to fresh QA and were restored off. Owner independently confirmed both QA events in Console. This is specific Analytics evidence, not owner acceptance of 08A or proof of Crashlytics/Performance receipt.

No uninstall/data clear/database migration, user recording deletion, incompatible installed-app update, new keystore, production ads, 08B/08C or Play operation. Original authority/history are preserved. STOP — AWAIT OWNER REVIEW.
