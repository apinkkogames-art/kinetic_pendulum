from pathlib import Path
import json
OUT=Path(__file__).parent
observations=[
 'Language selection list; supported competitor languages do not define our locale scope.',
 'Splash/loading brand artwork; no runtime geometry inferred.',
 'Onboarding explains balls, tempo, scale, instrument, colors and saving; advertising visible.',
 'Onboarding illustrates motion/audio capability; image is promotional, not runtime proof.',
 'Onboarding advertises geometric templates; no unique mode count inferred.',
 'Settings language, speaker option, legal/share/licenses. Speaker-toggle DSP behavior unverified.',
 'Home Templates/Songs/Hand Music/My Creations destinations.',
 'Duplicate Home evidence; no extra functionality inferred.',
 'Onboarding final screen repeats configuration/saving description.',
 'My Creations empty state and Create action; no persistence behavior proven.',
 'Hand Music camera scene; future scope only.',
 'Hand Music Key chooser; does not define Composer scale semantics.',
 'Hand Music Tone chooser; separate from the 19 Composer instruments.',
 'Hand tutorial for A-major gestures; future scope.',
 'Hand Music live camera with recording affordance; no recording implementation inferred.',
 'Template library All/Relax/Groove/Hypnotic/Classic filters; Spoke Burst/Fan Strings/Bright Spiral/Nice Bounce/Wooden Dance visible.',
 'Hand Music introduction; future scope only.',
 'Color modal: solid swatches plus gradient/rainbow swatches; dedicated configuration.',
 'Animation modal: Pendulum, Half Disc, Disc, Bounding, Wave, Spiral, Roundabout (Pro), Tunnel (Pro), Orbit, Flower, Star, Heart, Infinity, Spoke, Fan.',
 'Delta chooser with minus/plus and selected 29; exact mathematical semantics unverified.',
 'Tempo BPM chooser; selected 7 visible, unit-to-crossing interpretation unverified.',
 'Root Key chooser with octave and chromatic notes; exact tuning unverified.',
 'Instrument modal: Piano, E-Piano, Music Box, Celesta, Jal Tarang, Kalimba, Marimba, Xylophone, Glockenspiel, Tubular Bells, Steel Drum, Harp, Guitar, Koto, Sitar, Pizzicato, Flute, Tabla, Synth.',
 'Expanded circular moving-object scene with Play; static capture cannot establish its path or FPS.',
 'Composer eight controls: Balls, Root Key, Tempo BPM, Delta, Scale, Animation, Instrument, Color. Play/Reset/Save.',
 'Library: Pendulum Wave, Grandfather Clock, Bell Tower, Poly Groove, Marimba Race, Rainbow Carousel; geometry families visibly vary.',
 'Library: Marimba Race, Rainbow Carousel, Orbit Chase, Positive Vibes, Hypnotic.',
 'Library: Xylo Wave, Tabla Talk, Koto Garden, Saturn Rings, Sitar Dreams, Neon Pulse.',
 'Library: Heartbeat, Love Letter, Blossom, Lotus Garden; repeated families do not imply unique algorithms.',
 'Library: Endless Loop, Infinite Calm, Lullaby, Rainfall, Moonlight Harp, Steel Carnival.',
 'Duplicate Animation modal corroborates all 15 category labels; no paywall authorized for our phase.',
 'Duplicate Color modal corroborates solids/gradients/rainbow; animation of colors unverified.',
 'Duplicate Instrument modal corroborates the 19 labels; no audio quality inferred from names.',
 'Library: Peaceful Retreat, Timeless, Long Wave, Long and Calm, Sleep Well, three/four/five-pendulum variants.',
 'Duplicate Tempo BPM chooser.',
 'Duplicate Root Key chooser.',
 'Duplicate Delta chooser.',
 'Duplicate expanded circular scene; no motion/FPS proof.',
 'Library: Nice Bounce, Wooden Dance, Mystic Pendulum, Giant Spiral, Speedy Disc, Alien Encounter, Peaceful Retreat, Timeless.',
 'Duplicate Composer control panel with rainbow balls; Save appears disabled in this capture.'
]
inventory=json.loads((OUT/'COMPETITOR_INVENTORY.json').read_text())
assert len(observations)==len(inventory['images'])==40
lines=['# Competitor feature and configuration audit','',
 '12 November 2026 (Asia/Jakarta). **40/40 supplied loose JPEGs visually reviewed**, in four temporary contact sheets (not shipped). These are read-only functional references. Our UI, geometry, synthesis and assets are original. No image, OGG, model, code, logo or copied layout is included in the product/DELTA.','',
 '## Evidence by exact filename','', '| # | Source filename | Observed / uncertain |','|---|---|---|']
for record,desc in zip(inventory['images'],observations):lines.append(f"| {record['index']} | `{record['file']}` | {desc} |")
lines+=['','## Archive and APKS handling','',
 f"`competitor.zip` was enumerated read-only ({len(inventory['zipEntries'].get('competitor.zip',[]))} entries). Its JPEG basenames match the forty loose references; duplicate images are not additional modes. Archive inventory and SHA-256 are retained in the phase inventory, no reference pixels are packaged.",
 '', 'Local APKS metadata was inspected in memory only. `base.apk` contains 160 OGG entries under 19 instrument directories. Those directory names corroborate breadth, not sound character or redistribution rights; `violin` is a directory label, while the visible UI says Pizzicato. No OGG was extracted, decoded, auditioned, sampled, bundled or licensed by implication. Competitor sound characteristics therefore remain unverified. This phase uses first-party procedural synthesis.',
 '', '## Requirements crosswalk','',
 '| Evidence | First-party implementation | Limit |','|---|---|---|',
 '| 19/31 Animation modal | 19-category scrollable native grid; shared analytic GL/Compose geometry | 15 functional categories + four original paths; no pixel copying |',
 '| 18/32 Color modal | Eight independent palettes, actual swatches, gradient interpolation, saved raw ID | Static stable color per ball; no flashing hue cycle |',
 '| 23/33 Instrument modal | 19 modeled families plus Warm Glass; audition on existing output worker | Modeled family character, not competitor or recorded-instrument equivalence |',
 '| 25/40 eight controls | Existing Balls/Root/BPM/Delta/Scale + explicit Animation/Instrument/Color, Volume/Glow retained | Existing three scales retained |',
 '| 16/26–30/34/39 library | 19 immutable presets, one of every pattern, category filtering, derived previews | Static evidence cannot prove competitor timing or audio |',
 '| 24/38 expanded | Existing Expanded Player + Show controls preserved | No hardware FPS inferred |',
 '| 10/25 saving affordance | Existing Room save/update/copy; optional JSON visual fields | Native tests/row hashes establish our behavior; competitor persistence unknown |','']
(OUT/'02_COMPETITOR_FEATURE_AND_CONFIGURATION_AUDIT.md').write_text('\n'.join(lines),encoding='utf-8')
print('Audit written: 40 source filenames; duplicates/uncertainties explicitly recorded')
