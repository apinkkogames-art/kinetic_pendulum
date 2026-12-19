# FINAL R3 — PARTIAL · OWNER UAT PENDING

Delivery18 November2026 Asia/Jakarta; execution began17 November. Workspace `D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP`. Technical identity, Firebase input, four AdMob release IDs, policy/developer contact, local core build/tests and bounded physical QA pass. Overall stays PARTIAL: remaining regional/offline/permission/optical/listening/16KB/live interstitial gaps. Owner-controlled final signing: PASS owner-controlled key created interactively and signed local artifacts independently validated. LOCAL_QA_PASS=false is the strict full-matrix gate, not a denial of individual passing checks.

```
SOURCE_PRESERVED=true
NEW_APPLICATION_ID_VALID=true
NEW_FIREBASE_JSON_VALID=true
PRIVACY_POLICY_NEW_URL_CONFIGURED=true
OLD_POLICY_URL_ACTIVE=false
ARKH_DEV_CONTACT_AUDIT_PASS=true
URL_PUBLIC_REACHABILITY=VERIFIED
LOCAL_QA_PASS=false
ADMOB_NEW_APP_IDS_CONFIGURED=true
OLD_ADMOB_IDS_ACTIVE=false
ADMOB_4_ID_RELEASE_AUDIT_PASS=true
ADMOB_STORE_LINK_VERIFIED=false
ADMOB_SERVING_APPROVED=UNVERIFIED
TECHNICAL_AAB_VALID=true
SIGNING_KEY_OWNER_CONTROLLED=true
OWNER_CREDENTIALS_CONFIRMED=true
PLAY_UPLOAD_AUTHORIZED=false
OWNER_UAT=PENDING
OVERALL=PARTIAL
```

- debug: `D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP\handover\identity_migration_final\Kinetic_ARKHDEV_R3_LOCAL_QA_NOT_FOR_PLAY_UPLOAD.apk` | 147846149 bytes | SHA-256 `ffbdd08e31872e97ca6abb5564f1c1bec1375b4f205187432332dc3f537ba34b`
- release_apk: `D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP\handover\identity_migration_final\Kinetic_ARKHDEV_R3_RELEASE_STATIC_ONLY_NOT_FOR_PLAY_UPLOAD.apk` | 93951952 bytes | SHA-256 `5810289912b0fc994d5ca03199e5d8a32e28ae04f063be13609b0ee6b85cc3a0`
- aab: `D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP\handover\identity_migration_final\Kinetic_ARKHDEV_R3_LOCAL_QA_NOT_FOR_PLAY_UPLOAD.aab` | 56039082 bytes | SHA-256 `6b684ceb538c92f912c3843833c1b70b482e1604dfcfd92b52a349c2b2e5f491`

Debug APK is official-DEMO QA only and installed on POCO. The final local release APK/AAB now use the owner-controlled key with independently verified signature and matching public certificate. TECHNICAL_AAB_VALID=true is technical only, never Play/account/serving approval. Earlier automatic-key artifacts stay quarantined as superseded evidence. Do not upload any artifact. App code/resource production-ID inspection passed independently of external readiness.

Earlier automatically generated key: `D:\PROJECT\identity_migration_r3_tools\signing_local_only\kinetic_arkhdev_new_upload.jks`, alias `arkhdev_kinetic_upload`, RSA4096/JKS/10000days, CN/O Arkh Dev, certificate SHA-256 `0C:3C:37:49:43:6B:8A:BE:94:CB:06:32:1C:44:08:45:14:75:A9:B0:C5:F2:81:5E:22:03:C8:D8:60:84:9B:EE`. Credential storage is DPAPI-encrypted for this Windows user; OWNER KNOWLEDGE/AVAILABILITY NOT CONFIRMED. It was created before the later credential-control instruction, never registered in Play, and is no longer allowed by the final Gradle signing guard. It is not deleted or silently reused.

Required final owner path `D:\PROJECT\KEYSTORES\kinetic_arkhdev_upload.jks`; alias kinetic_arkhdev_upload; CN/O Arkh Dev; RSA4096; validity10000days; JKS. `scripts/identity_migration_final/Owner-Create-New-Upload-Key.ps1` is prepared and PowerShell syntax checked. It checks an existing target, requests BUAT ULANG approval only when creating a new key, validates an existing key without recreating it, uses hidden owner-entered store/key passwords twice, exports only the public certificate, validates metadata and builds locally with transient process env vars. It never sends passwords through chat/log/source/Gradle properties and never uploads. No custom16-character minimum remains. Current owner receipt: BUILD_SUCCESSFUL and validated; owner confirmed passwords saved under their control. Final certificate SHA-256: 03:29:A5:C2:3B:A8:28:FB:EB:92:1F:54:64:FC:74:03:91:CB:EF:52:AE:00:56:5F:2F:AB:FA:3B:43:EE:91:F9.

Backup action: owner should store two encrypted offline copies of the final JKS on separate media, record its public fingerprint/alias and keep both passwords separately in an owner-controlled password manager. The earlier DPAPI blob is tied to the current Windows user/machine and is not a portable owner backup. No private key/password/JSON is included in DELTA or copied to backup media automatically. No assumption that creation equals owner credential access.

Lean source-only DELTA plus per-file sizes/SHA-256: DELTA_MANIFEST.csv. Full source/config changes including excluded local.properties: ALL_CHANGES.csv. No deletions. APK/AAB, private Firebase JSON, keystores/password blobs, baseline source tree, caches/build output, raw logs/screenshots/media/device dumps are excluded. ZIP size/hash/CRC/duplicate/traversal/membership/per-file verification and manifest hash are in external handover/identity_migration_final/DELIVERY_INTEGRITY.json to avoid a circular self-hash. Optional evidence index lists local artifacts outside DELTA.

Original source protection is verified against3086 captured files. NO_GIT_REPO; no git init/commit/push/reset/clean or any Git command. No old-app data operations, Console changes, publication, account workaround or next phase. STOP — AWAIT OWNER REVIEW.
