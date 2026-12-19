# Lokasi iklan yang benar-benar terukur di POCO

Hanya callback SDK_IMPRESSION dihitung sebagai impression. LOADED/RENDERED saja tidak berarti pengguna melihat iklan. Angka merupakan callback sampel QA, bukan fill-rate atau pendapatan. NA-06 menggabungkan Templates dan Creations; bedakan lewat kolom route pada trace.

- **AO-01 · First-ever open**: NOT_TESTED; impression SDK=0; alasan skip=lihat catatan matrix.
- **AO-02 · Startup**: SDK_IMPRESSION; impression SDK=1; alasan skip=CONSENT;EVALUATE_LOADING_ONLY.
- **AO-03 · Foreground**: EXPECTED_SKIP; impression SDK=0; alasan skip=EVALUATE_LOADING_ONLY;NO_GENUINE_LOADING_SURFACE.
- **IN-01 · Composer**: SDK_IMPRESSION; impression SDK=1; alasan skip=ACTIONS;CLOCK.
- **IN-02 · Songs / Song**: EXPECTED_SKIP; impression SDK=0; alasan skip=ACTIONS.
- **IN-03 · Hand Music**: SDK_IMPRESSION; impression SDK=2; alasan skip=lihat catatan matrix.
- **IN-04 · Face Music**: EXPECTED_SKIP; impression SDK=0; alasan skip=SHARED_GAP.
- **IN-05 · Hand recording**: SDK_IMPRESSION; impression SDK=1; alasan skip=lihat catatan matrix.
- **IN-06 · Face recording**: SDK_IMPRESSION; impression SDK=1; alasan skip=lihat catatan matrix.
- **IN-07 · Composer export**: SDK_IMPRESSION; impression SDK=1; alasan skip=CLOCK;SHARED_GAP.
- **NA-01 · Home**: SDK_IMPRESSION; impression SDK=16; alasan skip=lihat catatan matrix.
- **BA-01 · Home**: EXCLUDED; impression SDK=0; alasan skip=lihat catatan matrix.
- **NA-02 · Songs**: SDK_IMPRESSION; impression SDK=6; alasan skip=lihat catatan matrix.
- **NA-03 · Face catalog**: SDK_IMPRESSION; impression SDK=14; alasan skip=lihat catatan matrix.
- **NA-04 · Hand recordings**: EXPECTED_SKIP; impression SDK=0; alasan skip=SHORT_ORGANIC_LIBRARY.
- **NA-05 · Face recordings**: EXPECTED_SKIP; impression SDK=0; alasan skip=SHORT_ORGANIC_LIBRARY.
- **NA-06 · Templates / Creations**: SDK_IMPRESSION; impression SDK=8; alasan skip=lihat catatan matrix.
- **NA-07 · Export result**: EXCLUDED; impression SDK=0; alasan skip=lihat catatan matrix.
- **BA-02 · Additional pages**: EXCLUDED; impression SDK=0; alasan skip=lihat catatan matrix.
- **NO-01 · Editor / Camera / Record**: EXPECTED_SKIP; impression SDK=0; alasan skip=ACTUAL_PLAYBACK_ZERO_NEW_REQUESTS.
- **NO-02 · Privacy / Permission / Error**: EXPECTED_SKIP; impression SDK=0; alasan skip=REAL_OFFICIAL_PRIVACY_FORM_CACHE_INVALIDATION.
- **NO-03 · Ordinary Back / cancel / fail**: EXPECTED_SKIP; impression SDK=0; alasan skip=NO_COMPLETED_PERFORMANCE.

Banner kemudian DIHAPUS atas instruksi owner terbaru. Format final hanya App Open, Native dan Interstitial. Audio sampel Hand dinyatakan bersih. Programmatic limited ads ON dikonfirmasi owner; PA/NPA/LTD tetap belum terverifikasi dari DEMO. Screenshot/log asli ada di evidence_optional, di luar DELTA. Tidak ada screenshot iklan buatan, klik advertiser, atau jaminan setiap peluang mendapat fill.
