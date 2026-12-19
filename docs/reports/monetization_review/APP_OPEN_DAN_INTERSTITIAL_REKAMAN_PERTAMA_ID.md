# Laporan dua prioritas monetisasi — Kinetic Music: Pendulum

Tanggal: **15 November 2026, Asia/Jakarta**. Jenis tugas: **audit dan laporan kebutuhan**, bukan implementasi. Dokumen selesai disusun; perubahan perilaku aplikasi **BELUM DIIMPLEMENTASIKAN / OWNER REVIEW PENDING**.

Laporan ini mencatat permintaan pemilik tentang App Open dan Interstitial setelah rekaman pertama Hand Music/Face Music, hasil inspeksi kode aktual, batas bukti, serta kriteria perbaikan dan pengujian. Tidak ada kode aplikasi, konfigurasi build, keystore, APK/AAB, data perangkat, akun, atau Git yang diubah. Laporan FINAL INTEGRATION sebelumnya tetap menjadi bukti teknis untuk biner lamanya, bukan bukti bahwa aturan baru di sini sudah berjalan.

## 1. Keputusan pemilik terbaru dan batas kewenangan

Pemilik meminta dua ujung tombak monetisasi:

1. **App Open:** pembukaan pertama untuk onboarding/consent; mulai pembukaan kedua, ketika consent Google eligible, App Open dipersiapkan untuk loading pembukaan ulang aplikasi.
2. **Interstitial rekaman:** rekaman pertama yang berhasil pada Hand Music maupun Face Music harus mendapat peluang tampil sesudah finalisasi, sebelum Simpan/Bagikan. Jeda 90 detik untuk kesempatan berikutnya diperbolehkan; tidak boleh ada syarat membuat rekaman kedua untuk membuka kesempatan pertama.

Pemilik kemudian memilih klarifikasi berikut secara eksplisit:

> Hanya saat membuka ulang proses aplikasi; kembali dari background tidak menampilkan App Open

**Keputusan App Open yang berlaku: proses baru saja; tidak ada App Open pada warm background/foreground.** Tidak diperlukan pilihan ambang background 30/60 detik maupun cooldown App Open pada warm return, karena kesempatan warm return dinonaktifkan seluruhnya. Kebijakan ini juga mencakup minimize berulang, standby/wake, dan kembali dari aplikasi lain selama proses tetap hidup.

Keputusan tersebut menggantikan bagian ADR `docs/reports/phase_08c/09_OWNER_APP_OPEN_SECOND_ENTRY_ADR.md` yang sebelumnya mengizinkan App Open pada setiap safe re-entry tanpa self-cooldown. ADR historis tidak ditulis ulang. Untuk rekaman, sasaran pertama menjadi prioritas baru untuk mengevaluasi konflik guard yang ada pada ADR `docs/reports/phase_08b_r1/09_OWNER_RECORDING_BOUNDARY_ADR.md`; tidak berarti seluruh proteksi global otomatis dicabut.

Tugas saat ini hanya membuat laporan. Usulan mekanisme implementasi dan detail reset state pada bagian berikut **belum merupakan kode yang dijalankan atau keputusan pemilik tambahan**. Tidak ada izin testing iklan produksi, upload Play, atau fase implementasi baru yang disimpulkan dari tugas laporan.

## 2. Arti kesiapan dan kepastian yang dapat diuji

Target rekayasa adalah **jangan kehilangan kesempatan yang sah karena urutan startup, hitungan rekaman, atau cooldown awal yang salah**. Preload, eligibility, kesempatan tampil, `show`, dan impression merupakan kejadian berbeda.

| Istilah | Bukti yang diperlukan |
|---|---|
| Consent eligible | UMP aktual mengembalikan `canRequestAds()=true` setelah update resmi dimulai; tidak ada form wajib yang masih terbuka |
| Request | Loader SDK benar-benar dipanggil dengan unit yang benar |
| Ready | SDK mengembalikan creative valid, belum kedaluwarsa, dan masih sesuai generation consent |
| Show | SDK menerima pemanggilan tampil pada Activity/surface yang aman |
| Impression | Callback impression resmi SDK; bukan perkiraan dari tombol, jumlah rekaman, atau screenshot |

**Tidak ada jaminan 100% tayang di produksi** ketika jaringan offline, no-fill, akun belum siap, SDK gagal, atau consent tidak eligible. Tidak boleh mengarang impression, menyimpan creative SDK ke disk, memaksa consent, atau menahan pengguna tanpa batas agar angka target terlihat terpenuhi. Di QA DEMO dengan consent, cache, dan keadaan aman yang dikendalikan, kesempatan pembukaan/rekaman pertama yang ditargetkan harus dibuktikan menghasilkan callback tampil/impression.

Google mengarahkan App Open cold start ditampilkan saat loading dan dilewati apabila pengguna sudah mencapai konten utama. Proses baru tidak memiliki creative in-memory dari proses sebelumnya. [Panduan App Open](https://developers.google.com/admob/android/next-gen/app-open#handle_cold_starts_and_loading_screens).

Consent yang pernah diisi tidak menggantikan pengecekan UMP sesi saat ini. Bila wilayah tidak memerlukan form, gunakan hasil SDK; jangan membuat syarat persetujuan lokal palsu. Penolakan personalisasi juga tidak boleh otomatis disamakan dengan `canRequestAds=false`. [Panduan UMP](https://developers.google.com/admob/android/next-gen/privacy#request_ads_with_user_consent).

## 3. App Open — perilaku yang diminta

| Kondisi | Target perilaku |
|---|---|
| Pembukaan pertama / onboarding pertama | Tidak ada App Open, termasuk bila consent selesai pada pembukaan itu |
| Form consent wajib belum selesai atau UMP ineligible | Tidak request/init iklan melalui jalur yang belum eligible; tidak ada App Open |
| Proses baru mulai pembukaan kedua, onboarding selesai, UMP eligible | Mulai pemuatan sedini mungkin pada konteks startup yang aman; tampilkan satu App Open jika ready selama loading yang sah |
| Creative tiba setelah Home menjadi interaktif | Tidak tampil di atas Home dan tidak menunggu minimize berikutnya sebagai kesempatan pengganti |
| Home lalu minimize dan kembali, PID/proses sama | Tidak ada App Open, berapa pun lamanya di background |
| Standby/wake atau kembali dari share/permission/settings sistem, proses sama | Tidak ada App Open |
| Rotasi atau Activity dibuat ulang dalam proses sama | Tidak dihitung sebagai cold entry baru; tidak ada App Open tambahan |
| OS mematikan proses saat background, kemudian aplikasi diluncurkan lagi | Ini proses baru; evaluasi cold entry sesuai onboarding/consent, bukan berdasarkan dugaan dari tombol minimize |
| Playback, Composer, kamera, recording, export, overlay atau form privasi aktif | Tidak ada App Open yang menyela |
| Offline/no-fill/error/expiry | Lanjut ke aplikasi; simpan alasan yang benar untuk QA; tidak ada iklan terlambat |

Tombol Back, swipe dari recent apps, force-stop, dan minimize bukan bukti proses berubah. QA harus mencatat identitas proses/startup, bukan hanya nama langkah manual. Definisi pembukaan yang dihitung perlu mengikuti proses, tidak lagi setiap `onResume` atau `onStop`.

### Temuan kode saat ini

| Temuan | Lokasi | Akibat |
|---|---|---|
| Startup mengecek show sekali pada frame awal lalu melepas loading | `app/src/main/java/com/kineticmusic/pendulum/MainActivity.kt:65`; `ads/AdsOrchestrator.kt:140`; `ui/PendulumViewModel.kt:96` | Pada proses baru creative belum tersedia dan kesempatan cold start dapat habis sebelum loading selesai memuat iklan |
| `openAd` hanya disimpan di memori; callback load hanya mengisi cache | `ads/AdsOrchestrator.kt:66`, `:270` | Tidak ada creative yang bertahan setelah proses mati; hasil load terlambat tidak membuktikan cold-start impression |
| Genuine warm return memanggil `show(APP_OPEN)` | `ads/AdsOrchestrator.kt:149`; `ads/AppEntryBoundary.kt` | Implementasi masih mengizinkan iklan pada minimize/foreground; bertentangan dengan keputusan terbaru |
| Tidak ada self-cooldown antar-App Open | `ads/AdPolicy.kt:51` | Pada baseline lama, re-entry singkat bisa menjadi kesempatan baru berulang; tidak sesuai target baru cold-only |
| SDK init/load bersifat asynchronous dan gated | `ads/AdsOrchestrator.kt:216`; `privacy/PrivacyFoundation.kt`; `privacy/ConsentCoordinator.kt` | Urutan consent → init → request → ready harus dikoordinasikan, bukan diasumsikan sudah selesai pada first frame |

Lokasi di atas relatif terhadap `app/src/main/java/com/kineticmusic/pendulum/` bila diawali `ads/`, `ui/`, atau `privacy/`.

### Usulan perbaikan terbatas

1. Satu kesempatan startup per **proses aplikasi**, dengan state yang bertahan terhadap recreation Activity; penanda first-ever/onboarding tetap disimpan secara aman tanpa menghapus preferensi lama.
2. Pemilik startup harus mengetahui onboarding selesai, hasil UMP, SDK initialized, loading masih aktif, dan creative ready. Evaluasi tampil selama window loading yang valid, bukan hanya sekali sebelum request sempat selesai.
3. Hapus kesempatan tampil App Open dari warm foreground. Callback background/foreground tidak mengubahnya menjadi cold entry.
4. Saat startup ditutup, hentikan kesempatan App Open sesi tersebut. Callback terlambat harus melepaskan creative sesuai API SDK; tidak memicu show, retry tanpa batas, atau preload App Open berulang di Home yang tidak memiliki kesempatan tampil berikutnya pada proses itu.
5. Proses baru tidak dapat dijamin memiliki cache siap sebelum mulai. Apabila loading asli terlalu cepat untuk pemuatan iklan, rancangan loading yang berbatas jelas perlu ditinjau secara eksplisit; jangan menyisipkan fake loading atau delay tanpa batas. Target setiap cold entry tidak boleh diberi label PASS hanya dari adanya fungsi preload.

## 4. Interstitial — rekaman pertama Hand dan Face

Urutan yang diminta: **Start → Stop/selesai → capture dan mux terverifikasi → kesempatan Interstitial pertama → dismissal/failure → Simpan/Bagikan**. Iklan tidak tampil selama kamera, musik, perekaman, atau pemrosesan media berlangsung.

Rekaman pertama sukses pada Hand dan pada Face harus diuji masing-masing. Satu rekaman sukses bukan dua rekaman; Start dan Stop manual adalah dua aksi pengguna pada rekaman yang sama. Save/Share/Back atas file yang sama tidak membuat kesempatan tambahan.

Jeda 90 detik boleh berlaku untuk **kesempatan berikutnya sesudah iklan rekaman benar-benar ditayangkan**. Awal aplikasi, masuk modul, mulai merekam, atau skip karena cache belum siap tidak boleh menginisialisasi cooldown seolah impression rekaman pertama sudah terjadi.

### Temuan kode saat ini

| Temuan | Lokasi | Penilaian |
|---|---|---|
| Hand memanggil `verifiedRecording(...,"hand",manualStop)` setelah MP4 valid | `hand/HandStudioController.kt:283` | Boundary setelah finalisasi sudah ada |
| Face memanggil jalur yang sama untuk `"face"` | `face/FaceStudioController.kt:192` | Boundary setelah finalisasi sudah ada |
| Start + Stop manual dihitung dua aksi | `ads/AdsOrchestrator.kt:296` | Tidak ada aturan eksplisit menunggu rekaman kedua untuk rekaman manual pertama |
| Stop otomatis dihitung satu aksi | `ads/AdsOrchestrator.kt:298`; `ads/AdPolicy.kt:70` | Setelah history interstitial tertentu, guard aksi dapat berbeda; jangan memalsukan manual Stop untuk melewatinya |
| App Open memblokir recording selama 90 detik | `ads/AdPolicy.kt:58` | Dapat melewatkan rekaman pertama yang singkat; bukan bukti Google no-fill |
| `recordingEnded` dipakai bersama Hand/Face | `ads/AdPolicy.kt:8`, `:53`, `:107` | Iklan Hand dapat membuat rekaman pertama Face tertahan 90 detik |
| App Open load didahulukan sebelum Interstitial | `ads/AdsOrchestrator.kt:250` | Bila cepat masuk kamera, request Interstitial bisa belum dimulai/selesai |
| Request memerlukan safe surface; live camera/audio/recording terlindungi | `ads/AdsOrchestrator.kt:81`, `:216`, `:275`; `ui/HandMusicScreen.kt`; `ui/FaceMusicScreen.kt` | Preload perlu dipersiapkan di Home/HUB aman; jangan menunggu selesai rekaman untuk mulai meminta iklan |
| Cache miss langsung melanjutkan destination | `ads/AdsOrchestrator.kt:307` | Tidak ada show terlambat; kesempatan pertama yang dilewati tidak diulang di destination |
| `AdPolicy.end()` memperbarui cooldown juga saat show berakhir gagal sebelum impression | `ads/AdPolicy.kt:103` dan callback akhir `ads/AdsOrchestrator.kt:319` | Perlu membedakan cooldown monetisasi dari proteksi fullscreen/failure recovery; gagal tampil bukan impression sukses |

### Usulan perbaikan terbatas dan konflik yang perlu ditutup

1. Interstitial memiliki readiness/request state sendiri. Pemuatan App Open yang lambat tidak boleh menggantung kesiapan Interstitial tanpa batas; penjadwalan tetap mengikuti consent, konteks aman, dan perlindungan real-time.
2. Kesempatan pertama diperiksa setelah file valid, dengan state pertama untuk Hand dan Face yang dapat dibedakan. Tidak ada penghitung yang mensyaratkan rekaman kedua.
3. **Usulan untuk review:** tandai kesempatan pertama per modul dalam sesi proses, tanpa reset pada Back, minimize, atau recreation Activity. Detail reset belum ditetapkan secara eksplisit oleh pemilik. Jangan memperkenalkan reset cooldown persisten pada tiap peluncuran proses; cap/history lama tetap aman.
4. Angka 90 detik untuk rekaman berikutnya diterima pemilik. Batas apakah cooldown lanjutan tetap lintas-Hand/Face atau per modul perlu dinyatakan dalam keputusan implementasi; baseline saat ini masih satu bucket. Kebutuhan first-Hand/first-Face harus diuji berurutan, bukan hanya setelah reinstall terpisah.
5. Guard 90 detik dari App Open harus ditinjau terhadap prioritas rekaman pertama. Jangan mengklaim first-record pasti tayang jika guard lama ini tetap aktif tanpa pengecualian atau aturan penjadwalan yang dijelaskan.
6. **Proteksi yang belum dicabut:** consent/eligibility, fullscreen lock, larangan saat kamera/audio/recording/export aktif, deduplikasi, cap global delapan impression interstitial per jam, serta guard lintasformat 15 detik dan crash/clock recovery. Angka guard ini adalah kebijakan aplikasi, bukan angka wajib Google. Jika guard yang dipertahankan memblokir suatu first opportunity, hasilnya harus dicatat eksplisit dan dibahas sebagai konflik target, bukan diam-diam diberi PASS atau dipindahkan ke rekaman kedua.
7. Bedakan state request, ready, show attempted, show failed, impression, dan dismissed. Skip/no-fill/show-failed tidak boleh dicatat sebagai impression sukses atau menghabiskan penanda first-success. Tidak ada iklan yang muncul belakangan setelah destination sudah interaktif. Batas aman serta kebutuhan melanjutkan pengguna tetap dipertahankan.

Tidak ada proteksi yang dihapus oleh laporan ini. Istilah “pastikan pertama muncul” menjadi acceptance case yang wajib dibuktikan pada kondisi eligible/ready/aman; bila owner menginginkan pengecualian terhadap guard lain, pengecualian itu harus dinyatakan pada scope implementasi. Perubahan tersebut bukan izin untuk traffic produksi selama QA.

Google menyediakan pemuatan manual maupun preloader SDK dengan availability dan failure callbacks; pilihan API belum dikunci oleh laporan. Tidak diperlukan upgrade dependency untuk sekadar menyusun rencana ini. [Panduan Interstitial](https://developers.google.com/admob/android/next-gen/interstitial).

## 5. Kriteria penerimaan dan checklist QA DEMO

Semua skenario di bawah **BELUM DIJALANKAN untuk kebijakan baru**. Gunakan QA terpisah dengan unit resmi Google, applicationId tetap `com.kineticmusic.pendulum`; tidak menggunakan APK/AAB produksi untuk runtime QA. Jangan clear data atau uninstall tanpa izin khusus. Catat PID/process entry, route, waktu monotonic, consent epoch, request/ready/error, placement, show/impression/dismissal dan alasan skip. Jangan mencatat data rekaman pribadi, kredensial atau ID pengguna sensitif.

| ID | Skenario terkontrol | Hasil wajib |
|---|---|---|
| AO-01 | Pembukaan pertama, consent belum selesai | Nol App Open show/impression; tidak ada init/request sebelum eligibility yang sah |
| AO-02 | Consent selesai pada pembukaan pertama | Tetap nol App Open pada pembukaan itu |
| AO-03 | Proses baru/pembukaan kedua, consent eligible, creative DEMO ready selama loading | Tepat satu show dan satu impression resmi sebelum Home interaktif |
| AO-04 | Proses baru berikutnya dalam kondisi yang sama | Kesempatan cold entry dievaluasi lagi; tidak terhalang penanda konsumsi proses lama secara salah |
| AO-05 | Home → minimize/foreground berulang, PID sama; jeda pendek maupun panjang | Nol App Open untuk seluruh warm returns |
| AO-06 | Standby/wake, rotate, permission/share/Settings return, proses sama | Nol App Open; bukan cold entry palsu |
| AO-07 | Ad load tiba setelah Home | Nol late show; callback/creative ditangani aman |
| AO-08 | Offline/no-fill/error/UMP ineligible/revocation | Fallback bekerja, nol show tidak sah; alasan nyata tercatat |
| AO-09 | Proses dimatikan OS lalu relaunched | Diakui proses baru; gating consent/onboarding dan satu cold opportunity tetap benar |
| IN-H1 | Hand, rekaman manual pertama valid, consent/cache/guard aman | Satu Interstitial sesudah finalisasi dan sebelum destination; tidak perlu rekaman kedua |
| IN-F1 | Face, rekaman manual pertama valid dengan prasyarat sama | Hasil sama seperti Hand |
| IN-HF | Hand pertama lalu Face pertama, dan urutan sebaliknya | Buktikan perilaku bucket dan first opportunity yang dipilih; hasil skip dari guard lama adalah konflik yang harus diselesaikan, bukan PASS |
| IN-AO | Cold App Open DEMO tampil, rekaman pertama selesai <90 detik sesudahnya | Buktikan keputusan prioritas first-record versus App Open guard; aturan yang dipilih harus tercatat, tidak diasumsikan |
| IN-15 | Rekaman pertama berada dalam guard lintasformat 15 detik | Nyatakan hasil guard/konflik; tidak menumpuk dua fullscreen atau membuat loading palsu |
| IN-90 | Setelah recording impression, uji kesempatan berikutnya pada 89 detik dan >=90 detik | Bucket yang dipilih bekerja; sesudah batas hanya tampil jika seluruh eligibility/cache/guard terpenuhi |
| IN-MISS | Cache belum siap/no-fill/show gagal pada rekaman pertama | Tidak ada late ad; file dan destination tetap dapat digunakan; first-success/cooldown tidak dipalsukan |
| IN-RETRY | Setelah IN-MISS, kesempatan valid selanjutnya | Tidak ada penundaan buatan karena skip pertama dianggap sukses; retry/request terkendali |
| IN-AUTO | Hand/Face berhenti otomatis karena durasi/ukuran | Tidak memalsukan aksi manual; nilai apakah perlu aturan kesempatan valid tersendiri sebelum acceptance |
| IN-FAIL | Rekaman batal, gagal, tanpa musik yang valid, interrupted | Nol recording Interstitial |
| IN-DUP | Save, Share, Back atau callback finalisasi duplikat atas file sama | Tidak ada impression kedua atas kesempatan yang sama |
| SAFE | Consent dicabut, musik/editor/kamera/record/export/overlay aktif | Tidak request/show yang melanggar boundary; tidak mengubah output musik/media |
| DATA | Save/Reopen, favorit, kreasi dan hasil rekaman sebelum/sesudah QA | Data terjaga; tidak ada reset DB/preferensi untuk membuat tes lulus |

Untuk first-record QA, tulis waktu dan kesiapan cache sebelum pengguna masuk kamera; jangan membuat fixture “ready” tanpa callback load resmi lalu menyebutnya bukti perangkat. Unit tests dapat memakai fake clock/loader untuk kebijakan, tetapi bukti impression fisik harus datang dari SDK DEMO nyata.

## 6. Bukti yang ada dan yang belum ada

| Sumber | Yang dibuktikan | Yang tidak dibuktikan |
|---|---|---|
| Inspeksi Kotlin pada tugas ini | Cabang startup, warm return, preload, manual-stop count dan cooldown di tabel temuan | Alasan pasti skip pada sesi manual pemilik tanpa log kejadian |
| `handover/phase_08c/evidence_optional/app_open_upload_signed/results.json` | DEMO warm Home/Templates return dengan cache siap pernah menghasilkan show/impression; Composer terlindungi | Cold-only policy baru; kesiapan setiap proses baru; fill produksi |
| `handover/phase_08c/evidence_optional/final_signed_standby_result.json` | App Open DEMO pernah tampil setelah standby pada baseline lama | Penerimaan aturan baru; menurut aturan baru skenario warm ini harus menghasilkan nol App Open |
| Existing JVM cases `RevisionOpportunityTest` / `AppEntryBoundaryTest` | Riwayat test kebijakan lama, manual Stop/actions, cooldown, cap dan guard | Runtime first recording Hand/Face pada perangkat, atau acceptance aturan baru |
| `docs/reports/final_integration/FINAL_INTEGRATION_RELEASE_MATRIX.md` dan `handover/final_integration/PRODUCTION_AAB_INTEGRITY.json` | AAB produksi bertanda tangan/ID/R8/manifest/Firebase/UMP statis valid untuk build lama | Cold-only App Open atau first-record guarantee yang belum diimplementasikan |

Tidak ada native build, JVM rerun, lint rerun, instrumentasi, device install/launch, load/display/click iklan, atau pengujian Console yang dilakukan dalam tugas laporan ini. Status source inspection = **DIINSPEKSI**; rencana QA baru = **BELUM DIJALANKAN**; owner review = **PENDING**. Tidak ada PASS runtime atau revenue yang disimpulkan.

## 7. Artifact lama, preservasi, dan handover

AAB produksi lama tetap: `D:\PROJECT\KINETIC_PENDULUM\handover\final_integration\Kinetic_Music_Pendulum_PRODUCTION_UPLOAD_SIGNED_OWNER_REVIEW.aab` | **56.034.414 byte** | SHA-256 `245043da86b79c0d2f2e6f13e439c93f59dc18e660d46006072fedf9cc59e8a2`.

Hash ini tidak menunjukkan kebijakan baru sudah diterapkan. Jangan relabel artifact lama sebagai versi perbaikan monetisasi. Penerapan berikutnya, bila ditugaskan, memerlukan build dan bukti baru; produksi tetap tidak dipasang/dijalankan pada POCO untuk QA. Gunakan keystore yang sudah ada hanya bila build signing nanti memang diotorisasi; tidak ada input sandi yang diperlukan untuk laporan ini.

Preservasi tugas laporan diverifikasi terhadap snapshot `handover/monetization_review/BASELINE_PROTECTION.json`, termasuk source/assets/schema/authority dan delivery FINAL INTEGRATION sebelumnya. Hasil per-file, manifest, dan CRC/path/duplicate/hash ZIP dicatat pada `handover/monetization_review/DELIVERY_INTEGRITY.json`. DELTA hanya laporan baru dan manifest, tanpa APK/AAB/evidence bulk/secrets/config privat. Tidak ada baseline DELETE.

**NO_GIT_REPO; tidak ada perintah Git. Tidak upload/publish Play atau mengubah AdMob/UMP/Firebase Console. STOP — AWAIT OWNER REVIEW.**
