# Hand illustration alignment

The final camera photograph is `hand_fullscreen_clean_camera.png`, generated with built-in imagegen from the fullscreen edit. A targeted follow-up removed generated tracking marks while preserving the pose and lighting. Exact cleanup prompt:

Use case: precise-object-edit. Edit this exact image. Remove ONLY the magenta tracking lines and all white tracking dots from the hand, palm, wrist and forearm, reconstructing the same natural skin texture underneath. Preserve the hand's exact silhouette, five-finger open pose, size, position, every finger joint, premium magenta/cyan lighting, dark studio background, all existing text/HUD, buttons, branding, status bar, navigation, and overall 841x1870 portrait composition. Do not move or resize anything. Do not add tracking, new text, or new objects. The purpose is to have a clean underlying photograph so precise native-style anatomical guide geometry can be composited separately. All interface text must remain unchanged.

The final code-native SVG uses 21 anatomical landmarks and the same six connection chains, magenta/white colors and proportional stroke/radius rules as the current first-party `HandCameraOverlay.kt`. Landmarks are aligned to the synthetic hand in `tools/render_listing.py`; no dots are placed along the forearm. These guides are illustrative marketing content, not an optical detection measurement. The open five-finger pose matches the preserved real UI's silent stop state.

All actual HUD, buttons and the Kinetic Music signature are composited from the original ADB capture, independently of generated text. The camera subject and studio backdrop are the owner-authorized illustrated area.
