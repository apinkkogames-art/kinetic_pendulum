# 12 original Songs and consumed score catalog

First-party, individually authored Kotlin score phrases. No third-party songs, samples, lyrics, models or competitor assets. These are original synthetic arrangements; no human-curator/native-listener approval is claimed.

The actual engine consumes SongCatalog.kt → SongArrangement. Integer PPQ480; token durations in the Kotlin authoring DSL are sixteenths (120 ticks). Explicit rests use MIDI−1. Every event with start/duration/velocity/layer and every section boundary is expanded in `evidence/SCORE_CATALOG_AND_AUDIO_QA.json` and the compact `evidence/score_catalog.tsv`.

| Stable ID / title | Category | Meter / BPM / duration | Lead / root / scale | Pattern / palette |
|---|---|---|---|---|
|neon_nocturne / Neon Nocturne|ambient|4/4 · 72 · 40.000s|WARM_GLASS · A · NATURAL_MINOR|orbit / hyper_magenta|
|glass_horizon / Glass Horizon|relax|4/4 · 78 · 36.923s|MUSIC_BOX · C · MAJOR|flower / laser_cyan|
|electric_bloom / Electric Bloom|groove|4/4 · 116 · 24.828s|SYNTH · D · NATURAL_MINOR|lissajous_loom / ultraviolet|
|moonlit_clock / Moonlit Clock|classic|4/4 · 88 · 32.727s|TUBULAR_BELLS · G · MAJOR|disc / monochrome_glow|
|solar_waltz / Solar Waltz|classic|3/4 · 84 · 25.714s|PIANO · C · MAJOR|roundabout / gold_pulse|
|rain_ribbon / Rain Ribbon|relax|4/4 · 76 · 37.895s|KALIMBA · E · NATURAL_MINOR|tidal_interference / aurora_gradient|
|violet_drift / Violet Drift|ambient|4/4 · 60 · 48.000s|FLUTE · F · NATURAL_MINOR|infinity / pastel_dream|
|golden_tide / Golden Tide|relax|4/4 · 82 · 35.122s|HARP · F · MAJOR|aurora_ribbon / gold_pulse|
|orbit_runner / Orbit Runner|groove|4/4 · 120 · 24.000s|MARIMBA · C · MINOR_PENTATONIC|spoke / rainbow_spectrum|
|midnight_arcade / Midnight Arcade|groove|4/4 · 112 · 25.714s|ELECTRIC_PIANO · E · NATURAL_MINOR|tunnel / ultraviolet|
|lumen_garden / Lumen Garden|ambient|4/4 · 66 · 43.636s|CELESTA · D · MAJOR|star / laser_cyan|
|paper_comet / Paper Comet|classic|4/4 · 108 · 26.667s|PIZZICATO_STRINGS · A · NATURAL_MINOR|helix_bloom / hyper_magenta|

## Neon Nocturne

A spacious minor glass arch alternates sixteenth-based dotted groups with long holds; B begins on F and climbs to A5 over a changed bass progression.

Form:2-bar Intro,4-bar Main A,4-bar Variation B,2-bar Outro. 49 explicit note/rest entries. Normalized musical fingerprint: `1828bb383c3fa5910495726f42adb6759e2f26e0f52eeab0de0a0ed921fcf5d2`.

| Section | Ticks [start,end) | Pitched events | MIDI range | Rendered RMS |
|---|---|---|---|---|
|intro|0–3840|5|45–76|0.04288|
|main|3840–11520|15|45–79|0.05915|
|variation|11520–19200|14|48–81|0.05760|
|outro|19200–23040|5|45–72|0.04103|

Complete render:48kHz stereo PCM16, 1920000 frames, peak0.25766, RMS0.05347, zero full-scale samples; maximum four-second voice occupancy 6. WAV SHA256 `3418a6ebaa03a7bba176b5516ec471587394f5e57eb8548dbd3f1369bb582004`.

## Glass Horizon

An ascending C-major music-box opening leads to an uneven high answer. B uses dotted-sixteenth pickups and descending upper-register responses; no copied A transposition.

Form:2-bar Intro,4-bar Main A,4-bar Variation B,2-bar Outro. 48 explicit note/rest entries. Normalized musical fingerprint: `399899087a1e71c7c0e563d84ba18a68d6ae2c14bbbd0764d67ff2b329c148c6`.

| Section | Ticks [start,end) | Pitched events | MIDI range | Rendered RMS |
|---|---|---|---|---|
|intro|0–3840|7|60–72|0.05366|
|main|3840–11520|15|64–76|0.05527|
|variation|11520–19200|15|67–79|0.05489|
|outro|19200–23040|4|60–65|0.03595|

Complete render:48kHz stereo PCM16, 1772308 frames, peak0.22916, RMS0.05213, zero full-scale samples; maximum four-second voice occupancy 7. WAV SHA256 `5dcafaf5bc6cc330f720ae694843548edf4dc62a16d9b46542dd46b5db9c8507`.

## Electric Bloom

D-minor offbeat synth cells use3+1 and2-unit gaps with changing low roots. B adds B-flat color and fast high-register pickups before the tonic cadence.

Form:2-bar Intro,4-bar Main A,4-bar Variation B,2-bar Outro. 78 explicit note/rest entries. Normalized musical fingerprint: `94001d03df96ea0f11082741d4ddcb112b5e9fdaaa7319de037d362328d1eead`.

| Section | Ticks [start,end) | Pitched events | MIDI range | Rendered RMS |
|---|---|---|---|---|
|intro|0–3840|10|38–72|0.05735|
|main|3840–11520|21|38–74|0.05966|
|variation|11520–19200|22|43–81|0.05817|
|outro|19200–23040|7|38–70|0.05454|

Complete render:48kHz stereo PCM16, 1191725 frames, peak0.24261, RMS0.05795, zero full-scale samples; maximum four-second voice occupancy 13. WAV SHA256 `ba12c32e513a20181b6b9283e8d1a8d7613de01352826ffd174c9fafaa832fb3`.

## Moonlit Clock

Separated bell calls alternate with short replies in G. B broadens into longer high answers over E/C/A/D roots; the outro resolves F-sharp to G.

Form:2-bar Intro,4-bar Main A,4-bar Variation B,2-bar Outro. 74 explicit note/rest entries. Normalized musical fingerprint: `b13ca31f8bdce00cd1154ae32db1ba8553f8dab109cce262097ca89739b0e606`.

| Section | Ticks [start,end) | Pitched events | MIDI range | Rendered RMS |
|---|---|---|---|---|
|intro|0–3840|8|43–74|0.05032|
|main|3840–11520|21|43–76|0.05790|
|variation|11520–19200|20|45–79|0.05713|
|outro|19200–23040|7|43–72|0.04878|

Complete render:48kHz stereo PCM16, 1570910 frames, peak0.25153, RMS0.05499, zero full-scale samples; maximum four-second voice occupancy 10. WAV SHA256 `fa1edf5d4eccd05366ddf4e30fdf2d61b658fc9d5234b3f354786cb461d50feb`.

## Solar Waltz

The only3/4 score: independent low beat and two upper chord replies per bar. A uses dotted-quarter waltz contours; B breaks into short descending pickups then sustained replies.

Form:2-bar Intro,4-bar Main A,4-bar Variation B,2-bar Outro. 96 explicit note/rest entries. Normalized musical fingerprint: `7aae28062ddc9687b7a941f8ef9121478c773590432dec7949b2ea2ebf477be5`.

| Section | Ticks [start,end) | Pitched events | MIDI range | Rendered RMS |
|---|---|---|---|---|
|intro|0–2880|15|43–67|0.07379|
|main|2880–8640|32|41–74|0.07101|
|variation|8640–14400|31|41–77|0.06582|
|outro|14400–17280|14|43–67|0.06131|

Complete render:48kHz stereo PCM16, 1234286 frames, peak0.33319, RMS0.06826, zero full-scale samples; maximum four-second voice occupancy 18. WAV SHA256 `41408d2ab07cd6951212112b8f594d67959e4ff4c9a798087c3075a50df76532`.

## Rain Ribbon

Descending E-minor kalimba droplets are separated by substantial written rests. B reverses direction into climbing phrases and longer high replies.

Form:2-bar Intro,4-bar Main A,4-bar Variation B,2-bar Outro. 47 explicit note/rest entries. Normalized musical fingerprint: `12df7f5b1aa0ba1a9662e712334a475959175a0011e95dc9b16ca3f5169ca686`.

| Section | Ticks [start,end) | Pitched events | MIDI range | Rendered RMS |
|---|---|---|---|---|
|intro|0–3840|5|64–76|0.03671|
|main|3840–11520|14|64–76|0.04342|
|variation|11520–19200|12|67–79|0.04129|
|outro|19200–23040|4|64–69|0.02860|

Complete render:48kHz stereo PCM16, 1818948 frames, peak0.16873, RMS0.03947, zero full-scale samples; maximum four-second voice occupancy 6. WAV SHA256 `2f6dbd76e3abe1443f7c86f42ca0b606d3beda576bd0721d4effa516368d6e93`.

## Violet Drift

F-minor flute phrases use98% gates and breathing rests; B moves into C6/B-flat/Ab territory with denser answers. Low roots change independently.

Form:2-bar Intro,4-bar Main A,4-bar Variation B,2-bar Outro. 45 explicit note/rest entries. Normalized musical fingerprint: `d44f1afe95f51186014e0bf40b2da1043b7563f47f8bed842f3e758c68808e1d`.

| Section | Ticks [start,end) | Pitched events | MIDI range | Rendered RMS |
|---|---|---|---|---|
|intro|0–3840|4|41–77|0.03072|
|main|3840–11520|12|41–80|0.04234|
|variation|11520–19200|14|44–84|0.04849|
|outro|19200–23040|5|41–77|0.03432|

Complete render:48kHz stereo PCM16, 2304000 frames, peak0.17825, RMS0.04165, zero full-scale samples; maximum four-second voice occupancy 5. WAV SHA256 `e6991298587294117b911fa52398ebd9f88de2934ee5c6ba344f86a678fd8f82`.

## Golden Tide

F-major harp arpeggios span low-to-high chord tones across F/G/A/B-flat/C roots. B replaces the regular arpeggio subdivision with dotted held replies.

Form:2-bar Intro,4-bar Main A,4-bar Variation B,2-bar Outro. 75 explicit note/rest entries. Normalized musical fingerprint: `623134bdab83bdcdfc59f2ba9ea2b800c47c758d5f2d482e70a2e4c31ae610f1`.

| Section | Ticks [start,end) | Pitched events | MIDI range | Rendered RMS |
|---|---|---|---|---|
|intro|0–3840|12|41–74|0.06282|
|main|3840–11520|30|41–76|0.06945|
|variation|11520–19200|19|43–77|0.06132|
|outro|19200–23040|7|41–67|0.04917|

Complete render:48kHz stereo PCM16, 1685854 frames, peak0.22473, RMS0.06262, zero full-scale samples; maximum four-second voice occupancy 13. WAV SHA256 `6e3e928658bf0bc142c3bba67f8a86cd0923e518562b259f5ca99fd1950dd037`.

## Orbit Runner

Compact C-minor-pentatonic marimba cells repeat with short gaps; B replaces the ostinato with3+1 pickups, descending fourth-like replies and a decisive low C ending.

Form:2-bar Intro,4-bar Main A,4-bar Variation B,2-bar Outro. 83 explicit note/rest entries. Normalized musical fingerprint: `54b0ad7fb91250557103a3b800176a8504500943e66e8d411af78f8e69662a3f`.

| Section | Ticks [start,end) | Pitched events | MIDI range | Rendered RMS |
|---|---|---|---|---|
|intro|0–3840|13|36–72|0.06086|
|main|3840–11520|30|36–77|0.06608|
|variation|11520–19200|20|41–79|0.05540|
|outro|19200–23040|8|36–70|0.05070|

Complete render:48kHz stereo PCM16, 1152000 frames, peak0.32941, RMS0.05937, zero full-scale samples; maximum four-second voice occupancy 16. WAV SHA256 `21f3270424daa3e3c5ceae1a4fce3f6ad50555b6f10cd76ce085c2ad0cf6d6b5`.

## Midnight Arcade

E-minor electric-piano hooks combine3+1 and held answers. B leaps into B5/G5/F-sharp5 material before returning through the dominant to E.

Form:2-bar Intro,4-bar Main A,4-bar Variation B,2-bar Outro. 70 explicit note/rest entries. Normalized musical fingerprint: `d096ff769c6d10bb89087f2cec4e55f1d183b4dc27fd8a5adea219a8a5a4cb0d`.

| Section | Ticks [start,end) | Pitched events | MIDI range | Rendered RMS |
|---|---|---|---|---|
|intro|0–3840|9|40–74|0.05832|
|main|3840–11520|22|40–76|0.06410|
|variation|11520–19200|20|42–83|0.06148|
|outro|19200–23040|7|40–72|0.05571|

Complete render:48kHz stereo PCM16, 1234286 frames, peak0.23544, RMS0.06094, zero full-scale samples; maximum four-second voice occupancy 12. WAV SHA256 `98f8763c153b432b306a29e8e3c9103a477c72cd0f99810c50715d8d5a623a1e`.

## Lumen Garden

Sparse D-major celesta calls have long delayed replies and missing beats. B uses upper D6/B5/G5 colors and a descending answer; the cadence resolves C-sharp to D.

Form:2-bar Intro,4-bar Main A,4-bar Variation B,2-bar Outro. 46 explicit note/rest entries. Normalized musical fingerprint: `13ad242d6cf8237176b9b2aeefa77f178a021b08636062402c79fe51961c6852`.

| Section | Ticks [start,end) | Pitched events | MIDI range | Rendered RMS |
|---|---|---|---|---|
|intro|0–3840|3|74–81|0.02240|
|main|3840–11520|10|71–83|0.03427|
|variation|11520–19200|11|73–86|0.03681|
|outro|19200–23040|4|73–78|0.02595|

Complete render:48kHz stereo PCM16, 2094546 frames, peak0.17764, RMS0.03224, zero full-scale samples; maximum four-second voice occupancy 4. WAV SHA256 `955abbac619b9b0055638cc4be76463338812afc8c027a11d7e9f1646edd507d`.

## Paper Comet

45% gated A-minor pizzicato phrases alternate clipped questions and replies. B lengthens the high phrases; the ending uses an explicit G-sharp→A leading-tone cadence.

Form:2-bar Intro,4-bar Main A,4-bar Variation B,2-bar Outro. 64 explicit note/rest entries. Normalized musical fingerprint: `876a51c495b1fe651470e491b85bf191045e1dcf9e5fc1213c699822ccb281f7`.

| Section | Ticks [start,end) | Pitched events | MIDI range | Rendered RMS |
|---|---|---|---|---|
|intro|0–3840|8|64–76|0.04858|
|main|3840–11520|19|64–76|0.05291|
|variation|11520–19200|17|67–81|0.05025|
|outro|19200–23040|7|64–72|0.05081|

Complete render:48kHz stereo PCM16, 1280000 frames, peak0.29285, RMS0.05098, zero full-scale samples; maximum four-second voice occupancy 10. WAV SHA256 `88d5537e2057340674d36e00aaacc3d07adae3327c2b2448e2560330ea3111b7`.

All12 full fingerprints and all 12 lead timing/relative-pitch contours are unique, even when tempo, instrument, velocity, gate, palette and absolute pitch are ignored. A/B timing and pitch fingerprints differ for each score. Largest absolute same-time PCM correlation among66 pairs is0.07622; this is an objective diagnostic, not a perceptual quality score.

Preview plays one complete score. Composer and exports repeat the complete12-bar form including ending rests. Export end can occur partway through a later form; both formats apply the same 200ms final fade inside exact selected duration. No swing, tempo ramp, separate layer instruments or note-grid editing is offered in03A. Root transposes the original intervals; authored scale labels are nominal and may include deliberate chromatic cadence tones.

All12 full arrangements were actually rendered and independently parsed; several native export/live examples provide additional evidence. Subjective distinction, cadence quality, acoustic realism and all-song listening approval remain OWNER UAT PENDING.
