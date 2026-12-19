# PHASE 06-R3 — original export signature

`ExportSignature` draws an original orbital arc, suspended pendulum and cyan bob, warm-white KINETIC MUSIC lettering and restrained magenta/cyan accents. The platform sans-serif-medium typeface is used; no font, stock image, competitor mark, remote service or new bitmap asset is downloaded. Provenance: first-party Canvas/GL code authored in this phase. Added production media files: zero.

Signature bounds: width 36% of video width, height 7.8% of width, right inset 3.5% of width, bottom reserve max(3.5% width, 4.5% height). A subtle dark rounded scrim preserves readability on light camera footage. Position is fixed, lower-right per the owner's latest request; the existing chord HUD is uppermost. Static placement avoids pose-driven watermark jitter. An opposite-corner layout parameter exists for future occupied-HUD adaptation, but this delivery does not silently move the owner's chosen lower-right position.

Hand Camera draws actual signature pixels in the existing CameraX PREVIEW/VIDEO_CAPTURE effect, including before the first inference result. It counter-rotates and counter-mirrors text into upright crop coordinates. Sensor-to-overlay skeletal projection remains separate. Composer uploads one 512×112 Canvas signature texture in its existing encoder EGL context, composites after the scene and restores additive plasma blending. Live Composer GL and WAV audio remain unbranded. Composer's production profile stays 720×1280/30 fps and its original stereo synthesis/AAC path.

Fullscreen keeps CameraX's viewport constant. Show controls/Stop recording occupy a bounded lower-left column, preserving the signature's lower-right area. Configuration panels cover the same camera surface instead of changing negotiated recording dimensions mid-clip. Encoded branding remains independent of UI panels and does not capture Compose navigation controls.

## Executed physical decode evidence

On the initial physical R3 export test, native decode verified first/middle/last frames of Composer and both front/rear Hand exports. Signature-only safe-area pixels contained cyan, magenta and white at all three positions. Visual inspection confirmed readable normal-direction text for Composer and the front-camera example. The Hand overlay fixture in that automated recording is **synthetic**, even though source footage is from the physical camera; it is not proof of optical hand alignment.

Independent PyAV decode of those local QA files measured Composer 90 frames/30.0 fps; Hand front 449 frames/30.0 fps and rear 449 frames/~30.020 fps, each about 15 seconds. Frame-interval p95 was ~33.33 ms. Hand negotiated 576×1280 in that test, rather than a claimed fixed Composer profile. Idle AAC windows at 0–2 s, 8–9 s and 14–14.5 s had zero decoded peak/RMS; active windows had nonzero music. PCM peaks were ~0.422, decoded AAC peaks ~0.418/0.425. No microphone or Android screen-capture audio was used.

Final-build export results, including enabled accompaniment, are listed in report 05 when executed. Initial evidence remains under `evidence_optional/physical/exports_first/`; updated outputs stay outside DELTA. No pre-existing owner export was edited or deleted. No watermark paywall or ad gate was added.

Native decode/colored-pixel assertions prove actual compositing, not subjective owner acceptance. First/middle/last screenshots, full decoded cadence, light/dark readability, physical front/rear rotation and optical/music alignment remain distinguished in the evidence; a null clock uncertainty is not replaced with a fabricated sync bound.
