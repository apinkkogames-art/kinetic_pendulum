from pathlib import Path
import re
R=Path(__file__).resolve().parents[2]
A=R/'app/src/main/assets/information'
(A/'privacy_status.txt').write_text('''PRIVACY & DATA — KINETIC MUSIC: PENDULUM

Developer: Arkh Dev. Support and privacy contact: akrh.dev08@gmail.com.
Privacy Policy: https://sites.google.com/view/privacypolicykineticmusicpendu
Open the full policy from Settings > Privacy & Data. This information describes app features and controls; it does not replace the published policy.

Composer, Songs, editable scores and saved creations work on the device. Saved compositions use local app storage; preferences and custom camera presets also remain on the device. WAV and MP4 exports and camera recordings can be saved or shared using Android. A receiving app handles shared content under its own policies.

Hand Music and Face Music are optional camera features. Camera permission is requested for these features. Hand and facial movement processing runs on the device; camera measurements and media are not sent to Firebase. The app does not request microphone permission. Face Music maps detected movements to musical controls and does not identify emotions.

Google advertising services and the User Messaging Platform (UMP) use network access. Ad requests depend on UMP eligibility and app safety controls. Ads can be unavailable or skipped without preventing saving or sharing. Advertising services may process device and network information and use local storage, subject to applicable choices and settings. Privacy Choices can be reopened from Privacy & Data when UMP makes them available. The app does not infer personalized, non-personalized or limited-ad serving from eligibility alone.

Usage analytics and diagnostics/performance reporting are separate optional controls, off by default. When enabled, Firebase services may process app and device diagnostics. The app does not supply user IDs, composition titles, media paths or camera input as custom telemetry. See the published policy for service disclosures.

Deleting a creation removes its local saved entry. Exported or shared files are separate copies. Android manages app-data removal and uninstall; Android app backup is disabled for this app. “Share with friends” shares an app-introduction message without attaching compositions or media.
''',encoding='utf-8')
(A/'terms_status.txt').write_text('''APP INFORMATION — KINETIC MUSIC: PENDULUM

Kinetic Music: Pendulum by Arkh Dev provides original synthesized music, native visuals, Composer and Songs score editing, saved creations, WAV/MP4 export, and optional Hand Music and Face Music camera controls and recording.

Camera features process movements on the device. Face Music maps facial movements to musical controls without claiming emotion recognition. Saving and sharing remain available when an advertising opportunity is skipped or unavailable. Advertising and privacy choices use Google UMP; analytics and diagnostics have separate controls in Privacy & Data.

Support: akrh.dev08@gmail.com
Privacy Policy: https://sites.google.com/view/privacypolicykineticmusicpendu

This is product information, not a Terms of Service agreement. No separate Terms of Service agreement or acceptance requirement is supplied in the app.
''',encoding='utf-8')
# Unused historical UI label, present in all eight locale source sets. Remove only
# this unreferenced resource; do not change translated functional UI strings.
for p in (R/'app/src/main/res').glob('values*/strings_r3.xml'):
    t=p.read_text(encoding='utf-8')
    t,n=re.subn(r'^    <string name="(?:draft_review|legal_draft_notice)">[^\n]*</string>\n','',t,flags=re.M)
    assert n in (0,1,2),p
    p.write_text(t,encoding='utf-8')
print('Updated informational assets; removed unreferenced draft_review in 8 locale sets.')
