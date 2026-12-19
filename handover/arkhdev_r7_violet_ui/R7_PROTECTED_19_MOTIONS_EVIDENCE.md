# Proteksi 19 motion — R7

Status: PASS pemeriksaan sumber dan satu pembanding pixel native; OWNER UAT PENDING.

21 berkas musik/renderer/KineticConfiguration di bawah sama SHA-256 sebelum dan
sesudah. KineticCatalog mempertahankan 19 motion/19 templates/20 program/8 palet.
Semua sumber audio, CameraX/MediaPipe, mux/export, Room/DataStore, MainActivity,
R6 guard/preload/Save/Share, Gradle/Firebase/manifest produksi/strings dan AAB
lama di luar allowlist visual juga tetap. Total baseline tidak berubah: **956**
berkas; original read-only: **587** berkas yang dipantau; empat
berkas delivery closed-test juga sama. Ini batas inventaris yang benar-benar
dihash, bukan klaim seluruh disk diperiksa.

Area canvas pada dua screenshot default baru/paused, komposisi default sama,
POCO 24069PC21G/API36/resolusi1220×2712/density480: crop
`(0,580)-(1220,1600)`, **1.244.400 pixel RGB identik**, termasuk geometri berwarna
yang terlihat. Perbandingan tidak mencakup semua pola/waktu/frame; bukti untuk
19 pola lengkap adalah sumber dan palet yang identik serta isolasi callsite.
Tidak mengklaim benchmark FPS, determinisme semua screenshot timeline, atau
audio listening UAT dari perbandingan ini.

`KineticPreview` masih mengambil warna dari ColorPalette.rgb dan posisi dari
PatternGeometry. Tidak ada filter pada preview preset/palet atau AndroidView
PendulumSurface. Tidak ada import token UI dari direktori GL. Accent yang berubah
hanya digunakan kontrol/border/text UI; pose/canvas tidak menggunakannya.

Pengecualian visual yang diotorisasi: tinta layer note dalam ArrangementScreen
(UI editor, tidak mengubah note/layer/score), frame selector UI shared, artwork
dekoratif native, dan ikon baru atas instruksi lanjutan. Tidak ada pengecualian
renderer/preset/composition yang diubah. Database privat tidak dibaca untuk
membuat klaim hash; tidak ada save/update/delete owner, uninstall atau clear.

| Path relatif | SHA-256 sebelum = sesudah |
|---|---|
| `app/src/main/java/com/kineticmusic/pendulum/gl/FrameDeliveryMeter.kt` | `24e8a3ea21eb283720a83b6c0b7db3a89b2d8e6247d3aac6a3df7dcedb36428c` |
| `app/src/main/java/com/kineticmusic/pendulum/gl/KineticGlScene.kt` | `4e21d8365de4974d61cca67c54556a09671be3e06f0a5953e6a12b45bf527fd8` |
| `app/src/main/java/com/kineticmusic/pendulum/gl/PendulumSurface.kt` | `2de760454e19422ed0ee0aae2a671885b6eb38537932b6ac5cb3e88cbbc7c2bf` |
| `app/src/main/java/com/kineticmusic/pendulum/ui/KineticConfiguration.kt` | `c9fbd1ee73ffd6ae6a8dec7b474074366e6af890af626df5c15e34d0d8f5fa6f` |
| `music/src/main/kotlin/com/kineticmusic/pendulum/face/FacePerformance.kt` | `8e35cb7964e333b472d7fbb8c1fc13521f99aa77ee88ae2d20b2f420884a8c76` |
| `music/src/main/kotlin/com/kineticmusic/pendulum/face/FacePresetScoreCatalog.kt` | `4ed74f7652132ae395c0f270240c83757d1c4544696a3b1db9fe1238541f0903` |
| `music/src/main/kotlin/com/kineticmusic/pendulum/face/FaceScore.kt` | `00a870f7c28c58c07f1c8e26c2a3acf5b26a7dff6d60dcb8c00f80a4adc92194` |
| `music/src/main/kotlin/com/kineticmusic/pendulum/hand/HandAccompaniment.kt` | `ed2bad45812e6e2724f33d62960256fa6ba9d425d131d65ff8c317a819e2c1d6` |
| `music/src/main/kotlin/com/kineticmusic/pendulum/hand/HandMusic.kt` | `13381590c04191e9e259ff6eb5b5cf34263a7f446b272a3c4a9d5459360daa8b` |
| `music/src/main/kotlin/com/kineticmusic/pendulum/music/FaceArrangementRenderer.kt` | `b4613416f2e2d9d5b2a9fd3bf5252fe9c033372d83adda8d4daba27791192547` |
| `music/src/main/kotlin/com/kineticmusic/pendulum/music/HandPcmSynth.kt` | `e2d6bd80d9d90ad16537791bbac1360ffd45241b4be39ea4d12c1c3b9baf06c9` |
| `music/src/main/kotlin/com/kineticmusic/pendulum/music/InstrumentPrograms.kt` | `6fd55d479bcf20ea99eaf2cb8364cb6aec54151ac9d5d179cd1794ac5100955a` |
| `music/src/main/kotlin/com/kineticmusic/pendulum/music/KineticCatalog.kt` | `105739124baaa7ebca33dde63429c49bf413fe976c57f19b35e7b7eb80b0cbec` |
| `music/src/main/kotlin/com/kineticmusic/pendulum/music/LayerMixer.kt` | `d411f68cca7a0104f79789bb90fc3f83c095b1fac7ccb32d87b6ff137302430a` |
| `music/src/main/kotlin/com/kineticmusic/pendulum/music/Music.kt` | `9e976f2c1d30ec81fe0a036e5c5cad78aabbb96ced2abc05a3eede5f31a80be5` |
| `music/src/main/kotlin/com/kineticmusic/pendulum/music/OfflineWavRenderer.kt` | `f76bcd367de47bab190d31f25f19f220d2608a753fe6612264cbdfcbc7731236` |
| `music/src/main/kotlin/com/kineticmusic/pendulum/music/ScoreEditor.kt` | `cf00b782bca4c9f7a5cc0e8e77274b4b88c8930581a1e2e70677ac6e2e91362b` |
| `music/src/main/kotlin/com/kineticmusic/pendulum/music/SongArrangement.kt` | `c1fcfe89ca6c20586abeb3a91236a01d561c1ae38d39ccf7fd8d365ea7ec0790` |
| `music/src/main/kotlin/com/kineticmusic/pendulum/music/SongCatalog.kt` | `39d5031fc670bc2292b7ffa81575407fa1b4c2aa1f364d16a1b4c0871aaebf45` |
| `music/src/main/kotlin/com/kineticmusic/pendulum/music/VideoTimeline.kt` | `cee3cdb12a97fb1980e8dc5f9096f0251d3bea5a1c06a6ba68e28cbe0addda55` |
| `music/src/main/kotlin/com/kineticmusic/pendulum/visual/VisualFramePacing.kt` | `c661f3b47d9ea476b615cc4d76bd89d917000b704550c8897f34e9a2cadacb37` |
