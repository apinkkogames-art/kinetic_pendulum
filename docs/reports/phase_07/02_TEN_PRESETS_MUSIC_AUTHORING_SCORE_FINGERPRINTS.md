# Ten first-party Face arrangements — actual score self-check

Schema/revision 1. Separate from SongArrangement/Room. All events are authored deterministic data, not face-frame note triggers. No recorded loops or copyrighted samples. Base banks preserve extended chord pitches; A/B use complete inversion/voicing branches rather than arbitrary pose MIDI.

| ID | BPM / meter | Programs: melody / harmony / bass | Base progression | Note events by stem (four parts) | Rests by stem | Full score seconds |
|---|---|---|---|---|---|---|
| violet_dreams | 76 / 4/4 | WARM_GLASS / PIANO / FLUTE | Am → Fmaj7 → C → G | [68, 112, 40] | [8, 0, 16] | 50.526 |
| neon_dj_club | 124 / 4/4 | SYNTH / ELECTRIC_PIANO / SYNTH | Am → F → C → G | [92, 184, 176] | [21, 0, 16] | 30.968 |
| sunshine_parade | 112 / 4/4 | MARIMBA / PIANO / KALIMBA | C → G → Am → F | [88, 184, 56] | [9, 0, 16] | 34.286 |
| blue_rain | 68 / 4/4 | PIANO / WARM_GLASS / HARP | Dm → Bb → F → C | [61, 104, 32] | [12, 0, 16] | 56.471 |
| midnight_groove | 108 / 4/4 | ELECTRIC_PIANO / GUITAR / SYNTH | Em7 → A7 → Dmaj7 → B7 | [93, 220, 64] | [25, 0, 16] | 35.556 |
| cosmic_rise | 92 / 4/4 | SYNTH / FLUTE / TUBULAR_BELLS | Gm → Eb → Bb → F | [73, 184, 80] | [3, 0, 16] | 41.739 |
| lofi_drizzle | 84 / 4/4 | ELECTRIC_PIANO / KALIMBA / GUITAR | Fmaj7 → Dm7 → Gm7 → C7 | [73, 88, 40] | [24, 0, 16] | 45.714 |
| pixel_sprint | 138 / 4/4 | SYNTH / GLOCKENSPIEL / STEEL_DRUM | Em → C → D → Bm | [111, 344, 64] | [15, 0, 16] | 27.826 |
| velvet_heart | 74 / 3/4 | PIANO / HARP / WARM_GLASS | Bbmaj7 → Gm7 → Ebmaj7 → F7 | [67, 88, 40] | [2, 0, 16] | 38.919 |
| zen_orbit | 62 / 4/4 | WARM_GLASS / FLUTE / CELESTA | Dmaj7 → Aadd9 → Bm7 → Gmaj7 | [44, 64, 32] | [17, 0, 16] | 61.935 |

Counts use the actual base-bank authored data including density/lift/percussion choices. Harmony rests can be implicit gate gaps; explicit rest events are counted separately. All four parts contain every core stem. Live starts Intro once and alternates Main/Variation; neutral safety fades instead of forcing a long Outro. The score duration counts all four authored parts, not an export-duration promise.

| ID | Normalized melody SHA-256 | Arrangement SHA-256 | 10 s rendered WAV SHA-256 | Peak |
|---|---|---|---|---|
| violet_dreams | `d9adfd3f08fe11e974ac3274f7b2f37d9c1de79360a3707f05109cc78aceca5a` | `23b8b99db2ba95e0dd8f3d31f5637793ec047b29abe000eb3f3224bed49c12b8` | `07249439253b281f7df460ca76054f1fb7333ba1716d9aaadad6572c2e3f3c8a` | 0.743259 |
| neon_dj_club | `cb8da65f09e4312a49ee0a0b934c0fa3728a880fc2af86d640af1cf6417576a2` | `d050004343d748d9331f27cd76ff3297b6d82f640d5b44392d809733615e2f77` | `ffb4b709ad83d598b91d5fb173b02a289070490a12465934850b075424310dea` | 0.768690 |
| sunshine_parade | `5c9ec9823eaaed55ff224a34b6a8f72153ed9961d9d3c11f468436661a2d16e7` | `a806eb687b01ba24f9316e69c8d7bf2ef2574c70c86e7ea46f16554e6bdf8826` | `045fabf5e05f8a822e1a7e250b6e6b6a6774d9313d44756d8971ef59131a56f8` | 0.762563 |
| blue_rain | `0b7fbc32718c9817bb072fbc151143aa0c26f7e8876b4fa9b1a11428799d5e13` | `ed5ee071f0279205b68515ad460267014682b033615e5b7efbe603f1479f362c` | `5eaf2e129c0efcaf40da86fe1d9d0000990e1baa143fb3a6d54ae3be869db542` | 0.717715 |
| midnight_groove | `16ab8847cbc2574a2259bf79294afd150310bada6c763103772ed18c414d1a18` | `73790698d6f20dd16e9d5e485832029cfe810c8902957f1fd19c5f56a23319d1` | `d9435c9bdd07e5f90944e4d77aa43d49ed38b124a7640eaee6dcad5285b2c05a` | 0.760991 |
| cosmic_rise | `8bdc39dbe1cb26fc5f8532d0d00d7ec2fca9322a71fbeb6ac1f4a422c88d2e5c` | `3e34e97fea1381b7a275777109793427bf1f41fb7a1e439ee9e16e73f694c731` | `31f1c6edf7cc8052be2928729a6b53020315b9c983b3992b9a3fe3f62cf2b915` | 0.719711 |
| lofi_drizzle | `9c76cb4159c54beae151ea512b4fd9b63ae97a1830c4932df11cf0ea4bcf6df0` | `7f285ba1da2adfb117fe3c50d81b56ee46485b24c5ed913223fdc8d7b29f9038` | `8a24edabd2d773a92cbc65b5223d263a530c87336ee269c5aaf60cf0cc8c50c3` | 0.507588 |
| pixel_sprint | `26358ee78ebaa5706619701699f246fc6d69f2321cd5e5b00d49afd9de01b785` | `8482343d399f9d82c963524161b2a0416146771df21f9fa4e39aad82dfcff055` | `803afd45ec158915038cc66c6bdf668837a2a9a5d3d057da49f048c1aae1a80f` | 0.756049 |
| velvet_heart | `986d9fd1f750eb957b628b253cbecae3bb2cf518faf03fff08391e45d8fb7170` | `4ba37af53f084d2dd3e45fb4a6d48892618d288d1ff3e8c311f882505f083365` | `c06219d094e884ecb1499e4b3759b178b71f965dbc4885a6e6b0c0fc3a273e39` | 0.745664 |
| zen_orbit | `fa1546b69f0cb98f07cfc05aa800e88ce226dda624be01db927289b58c87c6cf` | `7d66b4286d0efc28964280fa3a6d59b407e9c7a9868755113e8f13c4e3bdaf7e` | `5470f93aa980028e79c55e4b8ada347654dbc581bb2e13f02cc4d71d3935cb5f` | 0.398514 |

## violet_dreams — Slow rising arpeggio / held answer

| Part | Melody / Harmony / Bass note counts | Explicit rests |
|---|---|---|
| INTRO | [17, 36, 8] | [3, 0, 4] |
| MAIN_A | [21, 36, 12] | [1, 0, 4] |
| VARIATION_B | [21, 36, 12] | [1, 0, 4] |
| OUTRO | [9, 4, 8] | [3, 0, 4] |

## neon_dj_club — Four pulse kick / offbeat stabs / sixteenth hook

| Part | Melody / Harmony / Bass note counts | Explicit rests |
|---|---|---|
| INTRO | [18, 36, 40] | [8, 0, 4] |
| MAIN_A | [32, 68, 56] | [6, 0, 4] |
| VARIATION_B | [33, 68, 72] | [3, 0, 4] |
| OUTRO | [9, 12, 8] | [4, 0, 4] |

## sunshine_parade — Bouncing eighth motif / ascending chorus answer

| Part | Melody / Harmony / Bass note counts | Explicit rests |
|---|---|---|
| INTRO | [19, 36, 8] | [4, 0, 4] |
| MAIN_A | [28, 68, 20] | [1, 0, 4] |
| VARIATION_B | [27, 68, 20] | [1, 0, 4] |
| OUTRO | [14, 12, 8] | [3, 0, 4] |

## blue_rain — Falling phrase / breath / long resolution

| Part | Melody / Harmony / Bass note counts | Explicit rests |
|---|---|---|
| INTRO | [15, 20, 8] | [4, 0, 4] |
| MAIN_A | [19, 36, 8] | [3, 0, 4] |
| VARIATION_B | [17, 36, 8] | [1, 0, 4] |
| OUTRO | [10, 12, 8] | [4, 0, 4] |

## midnight_groove — Anticipated offbeats / clipped bass turnaround

| Part | Melody / Harmony / Bass note counts | Explicit rests |
|---|---|---|
| INTRO | [21, 36, 8] | [9, 0, 4] |
| MAIN_A | [31, 84, 24] | [7, 0, 4] |
| VARIATION_B | [29, 84, 24] | [5, 0, 4] |
| OUTRO | [12, 16, 8] | [4, 0, 4] |

## cosmic_rise — Long ascent / driving ostinato / dramatic release

| Part | Melody / Harmony / Bass note counts | Explicit rests |
|---|---|---|
| INTRO | [13, 36, 8] | [2, 0, 4] |
| MAIN_A | [27, 68, 32] | [0, 0, 4] |
| VARIATION_B | [23, 68, 32] | [0, 0, 4] |
| OUTRO | [10, 12, 8] | [1, 0, 4] |

## lofi_drizzle — Late offbeats / short pickup / restrained bass

| Part | Melody / Harmony / Bass note counts | Explicit rests |
|---|---|---|
| INTRO | [16, 28, 8] | [7, 0, 4] |
| MAIN_A | [23, 28, 12] | [7, 0, 4] |
| VARIATION_B | [24, 28, 12] | [5, 0, 4] |
| OUTRO | [10, 4, 8] | [5, 0, 4] |

## pixel_sprint — Sixteenth zigzag / stop-start / upper hook

| Part | Melody / Harmony / Bass note counts | Explicit rests |
|---|---|---|
| INTRO | [25, 68, 8] | [4, 0, 4] |
| MAIN_A | [37, 132, 24] | [4, 0, 4] |
| VARIATION_B | [36, 132, 24] | [3, 0, 4] |
| OUTRO | [13, 12, 8] | [4, 0, 4] |

## velvet_heart — Three-beat sway / suspended answer

| Part | Melody / Harmony / Bass note counts | Explicit rests |
|---|---|---|
| INTRO | [17, 28, 8] | [0, 0, 4] |
| MAIN_A | [20, 28, 12] | [0, 0, 4] |
| VARIATION_B | [20, 28, 12] | [0, 0, 4] |
| OUTRO | [10, 4, 8] | [2, 0, 4] |

## zen_orbit — Sparse orbit / long rests / quiet resonance

| Part | Melody / Harmony / Bass note counts | Explicit rests |
|---|---|---|
| INTRO | [10, 20, 8] | [5, 0, 4] |
| MAIN_A | [14, 20, 8] | [4, 0, 4] |
| VARIATION_B | [15, 20, 8] | [4, 0, 4] |
| OUTRO | [5, 4, 8] | [4, 0, 4] |

The ten normalized melody and arrangement hashes are distinct and generated by the real JVM renderer/self-check, not hand-entered claims. WAVs and catalog JSON are in `handover/phase_07/evidence_optional/catalog/`, excluded from DELTA. Ten-second excerpts are authoring evidence, not proof that an owner heard/accepted all genres. The house preset includes scored four-pulse TABLA percussion plus syncopated synth bass; Velvet Heart quantizes in 3/4 throughout. Zen and lo-fi retain lower energy ranges.

Extending to preset 11 adds one catalog entry; revision 1 scores/recipes must stay frozen once accepted. Unknown stored schema/revision is rejected without deleting original data. Optional copies freeze validated programs/mix/tempo/transposition/register/gesture configuration and refer to a stable immutable factory revision.

## One-minute maximum-density headroom across all three banks

| Preset | Frames | Peak | RMS | Pre-guard peak | Guard samples |
|---|---|---|---|---|---|
| violet_dreams | 2880512 | 0.767378 | 0.153584 | 0.767378 | 0 |
| neon_dj_club | 2880512 | 0.755695 | 0.155593 | 0.755695 | 0 |
| sunshine_parade | 2880512 | 0.901565 | 0.150208 | 0.949188 | 207 |
| blue_rain | 2880512 | 0.914789 | 0.138464 | 1.028479 | 322 |
| midnight_groove | 2880512 | 0.820892 | 0.124008 | 0.821107 | 2 |
| cosmic_rise | 2880512 | 0.903619 | 0.219231 | 0.956830 | 672 |
| lofi_drizzle | 2880512 | 0.702687 | 0.112609 | 0.702687 | 0 |
| pixel_sprint | 2880512 | 0.803629 | 0.162282 | 0.803630 | 2 |
| velvet_heart | 2880512 | 0.614828 | 0.113856 | 0.614828 | 0 |
| zen_orbit | 2880512 | 0.385836 | 0.069233 | 0.385836 | 0 |

All use 100% master/stems, maximum energy/lift and three bank changes. Maximum energy ceiling remains 1.08 after the final mouth-contrast correction. Rare soft guard activity is reported, not described as subjective distortion acceptance.
