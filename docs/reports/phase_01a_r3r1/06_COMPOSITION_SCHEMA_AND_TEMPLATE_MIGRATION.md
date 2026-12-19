# Non-destructive composition and template compatibility

Room database/entity/schema remain **version 1**; no migration, destructive fallback, uninstall, clear-data or owner-row rewrite. Existing package/debug suffix and signing identity retained. JSON adds optional `pattern`, `palette`, `register`, `motif`; existing balls/BPM/delta/root/scale/timbre/intensity/schemaVersion/masterVolume remain. Canonical string decoding/encoding is tested in JVM and the actual Android JSONObject adapter. Missing new fields default to Pendulum, Hyper Magenta, register0/motif0; missing R1 volume remains80. Legacy NEON_PLUCK/CRYSTAL_BELL values remain valid.

Unknown future pattern/palette IDs remain stored as their original strings; resolving a renderer fallback does not mutate the composition. This is compatibility for these visual IDs, not a guarantee for arbitrary future schemas or unknown enum families. Existing saved values/title/ID/timestamps are not migrated when built-in defaults change. Editing/update keeps ID/createdAt and changes updatedAt normally; Save as New copies all fields to a new UUID. Built-ins are immutable pure Kotlin seed objects, never Room rows.

Baseline POCO rows: **1**. Original row preservation result: **True**. Only irreversible digests enter evidence/DELTA; private DB/WAL copies stay in TEMP. Agent-created QA rows are explicitly named and separate from original owner rows.

Native save/layout evidence: `{"newSaveAllFields": true, "saveAsNewPreservesOriginal": true, "updatePreservesIdentityCreatedAt": true, "reopenVisuals": true, "reopenInstrument": true, "resumeNote": "Earlier save/copy/update/reopen assertions passed before slider harness lookup failed; corrected descendant semantics and continued without duplicate QA records.", "masterZeroActualOutputSilent": true, "master50Output": {"avd": "POCO_F5_PRO", "seconds": 3.0099791666666667, "sampleRate": 48000, "channels": 2, "peakDbfs": -4.130883910563028, "rmsDbfs": -13.776375645469436, "clippingCount": 0, "sha256": "a0d7de592638275846e1e07d226b34a206bc35da87c0e47d6e4ba91ea37f0406", "source": "Actual POCO emulator output, not physical endpoint listening or app media export"}, "master100Output": {"avd": "POCO_F5_PRO", "seconds": 3.0099791666666667, "sampleRate": 48000, "channels": 2, "peakDbfs": -1.7398232288827564, "rmsDbfs": -10.364237370987206, "clippingCount": 0, "sha256": "7aade2abe723c3a3b35f41128829485f55acf9c06918ad5b3f365b885bec2f3a", "source": "Actual POCO emulator output, not physical endpoint listening or app media export"}, "nativeLowControls": ["Back", "R3R1_QA_Heart", "Save", "Settings", "Composer", "Balls: 2 \u00b7 30 BPM \u00b7 \u0394 1/4", "Unsaved changes", "Expand canvas", "Pause", "Reset", "Simple", "Sound", "Visual", "Balls", "2", "Balls", "BPM", "30", "BPM", "Tempo delta (1/X)", "1/4", "Tempo delta (1/X)", "Root key", "\u2304"], "nativeHighControls": ["Back", "R3R1_QA_Heart", "Save", "Settings", "Composer", "Balls: 12 \u00b7 180 BPM \u00b7 \u0394 1/32", "Unsaved changes", "Expand canvas", "Pause", "Reset", "Simple", "Sound", "Visual", "Balls", "12", "Balls", "BPM", "180", "BPM", "Tempo delta (1/X)", "1/32", "Tempo delta (1/X)", "Root key", "\u2304"], "backgroundPause": true, "layoutCasesCaptured": 4, "categoryFilterNative": true, "actualLegacyOwnerRowReopenedWithoutMutation": true, "preservation": {"oldCount": 1, "currentCount": 3, "allOriginalRowsByteIdentical": true}}`. Read `NATIVE_STORAGE_LAYOUT_RESULTS.json` for actual executed results; absence is pending, not PASS.

## 19 built-in configurations

Stable seed IDs were introduced because the previous four-entry list had no separate persisted template-ID field. Original four display resources/titles remain; their prescribed defaults change only for new template opens. Every one of the 19 pattern IDs appears exactly once across these 19 cards; no original card is removed. Category filtering uses real metadata. A template supplies editable defaults rather than locking Animation/Instrument/Color.

| Stable ID | Pattern | Program | Palette | BPM | Root | Scale | Register | Motif |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| magenta_current | pendulum | PIANO | hyper_magenta | 84 | 9 | MINOR_PENTATONIC | 0 | 0 |
| glass_garden | flower | MUSIC_BOX | pastel_dream | 64 | 0 | MAJOR | 12 | 1 |
| violet_cascade | wave | KALIMBA | ultraviolet | 112 | 2 | NATURAL_MINOR | 0 | 2 |
| cyan_constellation | orbit | WARM_GLASS | laser_cyan | 96 | 7 | MINOR_PENTATONIC | -12 | 3 |
| amber_horizon | half_disc | ELECTRIC_PIANO | gold_pulse | 72 | 5 | MAJOR | 0 | 4 |
| silver_dial | disc | CELESTA | monochrome_glow | 88 | 4 | MAJOR | 0 | 5 |
| bouncing_copper | bounding | MARIMBA | gold_pulse | 126 | 0 | MINOR_PENTATONIC | 0 | 6 |
| porcelain_spiral | spiral | JAL_TARANG | aurora_gradient | 68 | 9 | NATURAL_MINOR | 0 | 7 |
| carousel_keys | roundabout | XYLOPHONE | rainbow_spectrum | 118 | 5 | MAJOR | 0 | 8 |
| velvet_passage | tunnel | SYNTH | ultraviolet | 80 | 2 | MINOR_PENTATONIC | -12 | 9 |
| stellar_chimes | star | GLOCKENSPIEL | gold_pulse | 74 | 7 | MAJOR | 0 | 10 |
| carmine_strings | heart | HARP | hyper_magenta | 62 | 0 | MAJOR | 0 | 11 |
| endless_breath | infinity | FLUTE | pastel_dream | 58 | 4 | MINOR_PENTATONIC | 0 | 12 |
| radial_resonance | spoke | TUBULAR_BELLS | monochrome_glow | 90 | 2 | NATURAL_MINOR | -12 | 13 |
| double_sun | fan | STEEL_DRUM | rainbow_spectrum | 108 | 9 | MINOR_PENTATONIC | 0 | 14 |
| aurora_plucks | aurora_ribbon | GUITAR | aurora_gradient | 76 | 7 | MAJOR | 0 | 15 |
| woven_silk | lissajous_loom | KOTO | laser_cyan | 92 | 0 | MINOR_PENTATONIC | 0 | 16 |
| tidal_raga | tidal_interference | SITAR | gold_pulse | 86 | 2 | NATURAL_MINOR | 0 | 17 |
| helix_pizzicato | helix_bloom | PIZZICATO_STRINGS | aurora_gradient | 104 | 5 | MAJOR | 0 | 18 |
