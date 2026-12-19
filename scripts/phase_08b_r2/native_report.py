"""Report exact physical native measurements and superseded-candidate limits."""
from pathlib import Path
import csv,json,hashlib
ROOT=Path(__file__).resolve().parents[2];E=ROOT/'handover/phase_08b_r2/evidence_optional';R=ROOT/'docs/reports/phase_08b_r2'
ids=['OWNER-NATIVE-160-EVERY4','OWNER-NATIVE-160-LAYOUTS','OWNER-FINAL-HAND-LAYOUTS','OWNER-NATIVE-PERMISSION','OWNER-LIVE-AUDIO-GATE','OWNER-LIVE-CAMERA-GATE']
rows=[]
def result(case):
    raw=(E/case/'instrumentation.txt').read_text()
    return next(json.loads(l.split('=',1)[1]) for l in raw.splitlines() if l.startswith('INSTRUMENTATION_RESULT: 08br2_native='))
finalsha=hashlib.sha256((ROOT/'handover/phase_08b_r2/Kinetic_Music_Pendulum_08B_R2_testOnly.apk').read_bytes()).hexdigest()
for case in ids:
    data=result(case);meta=json.loads((E/case/'case.json').read_text())
    for v in data.get('views',[]):
        rows.append({'case':case,'apk_sha256':meta['apk_sha256'],'delivered_apk':meta['apk_sha256']==finalsha,'runner_result':data['result'],'route':v.get('route','hand'),'placement':v['id'],'organic_position':v.get('organic_position',''),'constraint_width_dp':v.get('width_dp','device_default'),'font_scale':v.get('font_scale','device_default'),'width_px':v['width_px'],'height_px':v['height_px'],'density':v['density'],'height_dp':v['height_px']/v['density'],'visible_height_px':v['visible_height_px'],'registered_asset_bounds_checked':v['registered_asset_bounds_checked']})
audio=result('OWNER-LIVE-AUDIO-GATE');camera=result('OWNER-LIVE-CAMERA-GATE')
assert audio['actual_playing_samples']>0 and audio['new_requests_during_command_window']==0 and audio['native_removed_after_audition_command']
assert 'PCM started' in (E/'OWNER-LIVE-AUDIO-GATE/logcat.txt').read_text()
assert camera['actual_camerax_preview_no_ads'] and camera['new_requests_during_protected_flow']==0 and camera['no_fullscreen_on_return']
with (R/'NATIVE_PHYSICAL_MEASUREMENTS.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
text='''# Owner native follow-up — physical results

**Native separation fix: executed physical checks PASS; OWNER UAT PENDING. Overall 08B-R2 remains PARTIAL for report 04's explicit gates.** POCO 24069PC21G API 36, serial df286ab3. All creatives are official SDK DEMO native ads; real callbacks are in CALLBACK_LEDGER.csv.

The Harmonic Accompaniment feature panel now contains only its toggle and explanation/controls. NativeAdSlot is a sibling AFTER AccompanimentControls returns, outside that PremiumPanel, separated by 16dp black space plus the native's own margin. The independent native surface has Ad attribution and SDK-owned AdChoices/asset actions. No feature toggle, shared clickable parent or transparent ad click overlay. Physical screenshot `OWNER-LIVE-AUDIO-GATE/native_screens/hand_before_actual_audition.png` visually verifies the boundary. This is implementation evidence, not a guarantee of Google review outcome.

| Physical case | Measured result and limit |
|---|---|
| OWNER-NATIVE-160-EVERY4 | Actual Templates and Songs native instances after organic items 4 AND 8 each; each full native height480px/density3=160dp. Browse portion passed bounds checks and SDK impressions. Runner later failed the additional audio probe, so the whole case remains FAIL_APP, not blanket PASS. Cadence code was unchanged by later Hand separation/live-audio fixes; positions12/16 are covered by deterministic cadence tests/source rather than claimed physical scrolling. |
| OWNER-NATIVE-160-LAYOUTS | 12 combinations: three routes × 360/393dp × font1.0/1.3. Height160dp and all registered asset bounds checked. Templates widths984/1083px; Songs972/1071px. Earlier Hand widths912/1011px were INSIDE the panel and are superseded. |
| OWNER-FINAL-HAND-LAYOUTS | Four combinations after card separation: Hand widths984/1083px, height480px=160dp, asset bounds checked. At 393dp/font1.3 only303px of the480px card was in viewport; this is scroll visibility, not measured card clipping. Local Compose constraints were used; global device density/font were untouched. This predates only the direct-audio guard fix; layout source is unchanged. |
| OWNER-NATIVE-PERMISSION | Real com.google.android.permissioncontroller overlay; blocked embedded ads, zero new requests in protected window, no fullscreen return. |
| OWNER-LIVE-AUDIO-GATE | Delivered APK, genuine UI finger-1 audition, independent PCM-start log,18 actual playing samples over2015ms; embeddedAllowed false during every observed playing sample, native removed and zero new requests. Earlier candidate's real short-audio safety race is fixed, not excused as vendor behavior. |
| OWNER-LIVE-CAMERA-GATE | Delivered APK, real attached CameraX PreviewView; native guard disabled, zero new requests in the two-second protected window, no fullscreen on return. Original camera permission=false, temporary grant revoked afterwards. No camera frames were saved as QA evidence. |

Normal compact native height is160dp, horizontal icon/text/CTA, optional primary media intentionally omitted via SDK nullable MediaView registration. Font may expand for longer accessible content; no claim covers every server creative/text/localization. Each visible four-item group has a stable identity. Request-once ownership, route/privacy/safety invalidation and disposal remain; Google fill and every slot receiving an impression are not guaranteed.

Enabled SDK native-validator screenshots reported no implementation issues during layout QA. Official debug validator popup later disabled for DEBUG+testOnly to prevent interception of scrolling. Visible ad attribution, AdChoices and actual SDK callbacks remain enabled. Spoken-focus accessibility review is still owner pending.

Raw screenshots, JSON and logs remain under `handover/phase_08b_r2/evidence_optional/<case>/`, excluded from DELTA. NATIVE_PHYSICAL_MEASUREMENTS.csv preserves exact dimensions, whole-run outcome, viewport visibility and per-case APK identity. Superseded every-three/square/112dp candidates are not delivered design. Core audio/camera/export algorithms, saved composition schema and original catalogs were unchanged.
'''
(R/'10_OWNER_NATIVE_PHYSICAL_FIX_AND_RESULTS.md').write_text(text,encoding='utf-8')
print('Native report: exact measurements',len(rows),'rows; actual final audio/camera assertions verified')
