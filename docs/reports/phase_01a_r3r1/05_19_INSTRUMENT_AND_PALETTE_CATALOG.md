# Instrument and palette catalog

**19 requested first-party modeled families + Warm Glass = 20 patches.** All 20 have separate excitation/spectrum/decay recipes and individually rendered JVM PCM; **20/20** have actual POCO output captures. No downloaded or competitor samples, waveforms, code, OGG, fonts or models are used. Instrument names identify procedural family character, not acoustic sample authenticity or competitor equivalence.

| Program | 6s JVM RMS dBFS | Full-scale clips | POCO capture | Per-family listening |
| --- | --- | --- | --- | --- |
| PIANO | -12.82 | 0 | YES | OWNER PENDING |
| ELECTRIC_PIANO | -11.66 | 0 | YES | OWNER PENDING |
| MUSIC_BOX | -12.24 | 0 | YES | OWNER PENDING |
| CELESTA | -13.92 | 0 | YES | OWNER PENDING |
| JAL_TARANG | -10.76 | 0 | YES | OWNER PENDING |
| KALIMBA | -13.78 | 0 | YES | OWNER PENDING |
| MARIMBA | -13.70 | 0 | YES | OWNER PENDING |
| XYLOPHONE | -15.45 | 0 | YES | OWNER PENDING |
| GLOCKENSPIEL | -12.52 | 0 | YES | OWNER PENDING |
| TUBULAR_BELLS | -11.59 | 0 | YES | OWNER PENDING |
| STEEL_DRUM | -13.18 | 0 | YES | OWNER PENDING |
| HARP | -11.84 | 0 | YES | OWNER PENDING |
| GUITAR | -14.28 | 0 | YES | OWNER PENDING |
| KOTO | -13.47 | 0 | YES | OWNER PENDING |
| SITAR | -13.09 | 0 | YES | OWNER PENDING |
| PIZZICATO_STRINGS | -14.16 | 0 | YES | OWNER PENDING |
| FLUTE | -11.97 | 0 | YES | OWNER PENDING |
| TABLA | -15.81 | 0 | YES | OWNER PENDING |
| SYNTH | -11.94 | 0 | YES | OWNER PENDING |
| WARM_GLASS | -11.22 | 0 | YES | OWNER PENDING |

`InstrumentPrograms.kt` owns the 20 recipes: hammer/string partials; electric-piano FM; inharmonic bars/bells/bowls; plucked harmonic ladders, guitar body resonance, koto pitch excursion and sitar buzz; flute attack/breath/vibrato; Tabla membrane/noise and narrow drum register; layered synth and glass resonators. Instruments vary in attack/body/tail, partial ratios, FM, noise, pitch excursion and register. Canonical aliases NEON_PLUCK→Kalimba, CRYSTAL_BELL→Warm Glass remain decodable and serialized with their original enum values until explicitly changed.

The initial analysis found Piano/Harp/Guitar overly similar (highest normalized waveform correlation 0.9903); these were revised. Final spectra/correlation are in `MODEL_SPECTRAL_COMPARISON.json` (maximum about 0.960), not a claim of perceptual acceptance. Every patch has a deterministic original demonstration configuration; audition plays a short program-specific phrase in the current key/scale on the existing worker, joining an active melody. Paused audition stops itself; no second AudioTrack or UI-thread synthesis. Melodic card configurations vary motif, root, scale, register, tempo and delta. Tabla is explicitly disclosed as a tuned membrane/noise model.

**Weaknesses requiring listening review:** acoustic realism remains provisional, particularly Piano, Guitar/Koto/Sitar, Flute and Tabla. Modal bells/wood families may still need register/dynamics/tail refinement. Objective differences do not establish 19 perceptually satisfying families. Owner reported comfortable loudness at Android 12/15 for the running material; individual approval of all 20 is pending.

20-program level tests and 120 low/high tempo × 2/8/12 ball cases exercise finite bounded output, 0/50/100 master and true settled zero. 48 active voices + 16 short steal-release slots; four-second bounded tails; 12ms master ramp; soft output bound ±0.92. Existing voices retain their patch when the selected program changes. No forced Android/Windows volume change or unrelated background song.

## Eight independent palettes

| Stable ID | 12-ball RGB assignment |
| --- | --- |
| hyper_magenta | FF2BB5 19F1FF 8854FF FF2BB5 19F1FF 8854FF FF2BB5 19F1FF 8854FF FF2BB5 19F1FF 8854FF |
| laser_cyan | 19F1FF 1CDFFF 1FCDFF 22BAFF 25A8FF 2896FF 3297FF 44ACFF 56C1FF 68D6FF 7AEAFF 8CFFFF |
| ultraviolet | 8854FF 9158FF 9B5CFF A461FF AD65FF B669FF C165F8 CE5AEB DA4EDD E642D0 F337C2 FF2BB5 |
| gold_pulse | FFCF58 FFC456 FFBA54 FFAF52 FFA450 FF994E FF9C55 FFAB64 FFBA73 FFC982 FFD891 FFE7A0 |
| aurora_gradient | 19F1FF 2DD4FF 41B8FF 569BFF 6A7FFF 7E62FF 9350F8 A849EB BE41DD D43AD0 E932C2 FF2BB5 |
| rainbow_spectrum | FF5F88 FFAA58 FFE76B 78F59E 19F1FF 758CFF CE79FF FF5F88 FFAA58 FFE76B 78F59E 19F1FF |
| pastel_dream | FFC8E8 B7F3FF D7C6FF FFF0B8 FFC8E8 B7F3FF D7C6FF FFF0B8 FFC8E8 B7F3FF D7C6FF FFF0B8 |
| monochrome_glow | FFFFFF F2F5F8 E6EAF1 D9E0EA CCD6E3 BFCBDC BDC9DA C4CFDF CCD5E4 D4DCE9 DBE2ED E3E8F2 |

Palettes apply to balls, rods, paths, trails, highlights, Composer preview and My Creations/library thumbnails. Gradient stops interpolate by index/count; solid multicolor palettes cycle deterministically by index. Colors do not cycle with time, flash, alter physics or change the tune. Ball-count changes rebalance gradient positions; unchanged configurations retain exact mapping. Glow remains separate. Unknown IDs retain their raw payload and use Hyper Magenta fallback. App shell remains exact #000000 with house accents.
