"""Summarize actual local evidence; never turn a missing callback into an impression."""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone, timedelta
import csv,hashlib,json,re,xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[2]
E=ROOT/'handover/phase_08b_r1/evidence_optional'
R=ROOT/'docs/reports/phase_08b_r1'

def read(p):
    b=p.read_bytes()
    return b.decode('utf-16' if b.startswith((b'\xff\xfe',b'\xfe\xff')) else 'utf-8-sig',errors='replace')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def csvout(p,rows,fields):
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
def md(name,text): (R/name).write_text(text.strip()+'\n',encoding='utf-8')
def run_results():
    results={}
    for p in sorted(E.glob('physical*.txt')):
        for line in read(p).splitlines():
            if line.startswith('INSTRUMENTATION_RESULT:') and '={' in line:
                try:results[p.name]=json.loads(line.split('=',1)[1])
                except ValueError:pass
    for p in sorted(E.glob('ump_*.txt')):
        for line in read(p).splitlines():
            if 'INSTRUMENTATION_RESULT: ump08b=' in line:
                try:results[p.name]=json.loads(line.split('=',1)[1])
                except ValueError:pass
    return results

POLICY=[
('AO-01','First-ever open','First installation/onboarding','APP_OPEN','SKIP','First-ever launch; consent first'),
('AO-02','Startup','Returning cold start','APP_OPEN','CONDITIONAL','Third process entry + prior real work + genuine loading + cache ready; never delay Home'),
('AO-03','Foreground','Warm resume','APP_OPEN','CONDITIONAL','Meaningful history, >=30min away, genuine loading; short switch skips'),
('IN-01','Composer','Committed Save & Exit','NORMAL','CONDITIONAL','Saved composition, stable session ID; before destination'),
('IN-02','Songs / Song','Completed >=5s preview, leave to Home','NORMAL','CONDITIONAL','Stable preview session; ordinary selection/back never counts'),
('IN-03','Hand Music','Completed performance, exit hub to Home','NORMAL','CONDITIONAL','>=3 musical commands spanning >=5s; camera and audio stopped'),
('IN-04','Face Music','Completed performance, exit hub to Home','NORMAL','CONDITIONAL','>=3 musical commands spanning >=5s; camera and audio stopped'),
('IN-05','Hand recording','Verified private MP4 after Lottie -> Save/Share','RECORDING','CONDITIONAL','Verified private MP4; independent recording clock; no ad on later Save/Back'),
('IN-06','Face recording','Verified private MP4 after Lottie -> Save/Share','RECORDING','CONDITIONAL','Verified private MP4; independent recording clock; share without Gallery; no retry after skip'),
('IN-07','Composer export','Verified WAV/MP4 -> result','EXPORT','CONDITIONAL','No separate export cooldown; shared gap/actions/cap still apply'),
('NA-01','Home','One native slot after Home CTAs','NATIVE','CONDITIONAL','All viewport sizes; final app has no banner'),
('BA-01','Home','Removed by latest owner instruction','BANNER','EXCLUDED','REMOVED_BY_OWNER: final app uses App Open, Native and Interstitial only'),
('NA-02','Songs','After 4 real filtered cards','NATIVE','CONDITIONAL','No slot for 1-3 results, one segment slot, SDK AdChoices/clicks'),
('NA-03','Face catalog','After 4 real presets, camera off','NATIVE','CONDITIONAL','Not in active performance'),
('NA-04','Hand recordings','After 4 real recordings','NATIVE','CONDITIONAL','No synthetic media or empty placeholders; no player/dialog ad'),
('NA-05','Face recordings','After 4 real recordings','NATIVE','CONDITIONAL','Camera off; short lists skip'),
('NA-06','Templates / Creations','After 4 real filtered entries','NATIVE','CONDITIONAL','One separated slot, outside clickable content panel'),
('NA-07','Export result','Optional passive result browsing','NATIVE','EXCLUDED','Current results use constrained dialogs/player controls; no safe standalone passive area'),
('BA-02','Additional pages','Removed by latest owner instruction','BANNER','EXCLUDED','REMOVED_BY_OWNER: no banner unit, request, renderer or placement remains'),
('NO-01','Editor / Camera / Record','Active music or capture','NONE','SKIP','No new embedded/fullscreen request while actively creating; pending network callbacks may finish'),
('NO-02','Privacy / Permission / Error','Privacy form, permission, picker, dialog','NONE','SKIP','UMP gate and overlay invalidation protect these flows'),
('NO-03','Ordinary Back / cancel / fail','No completed meaningful work','NONE','SKIP','No general ad-on-navigation rule; cancel/error consumes performance')]

def main():
    device=json.loads((E/'device.json').read_text());results=run_results()
    (E/'scenario_summary.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
    format_meta=json.loads((E/'format_revision.json').read_text()) if (E/'format_revision.json').exists() else {}
    final_since=format_meta.get('three_formats_since_device_epoch_ms',2**63-1)
    events=[];processes={};seen=set()
    traces=[E/'poco_ad_consent_trace.log',E/'poco_owner_record_revision.log']
    combined=[(path,line) for path in traces if path.exists() for line in read(path).splitlines()]
    for tracepath,line in combined:
        if 'Ads08BR1:' not in line:continue
        try:j=json.loads(line.split('Ads08BR1:',1)[1].strip())
        except ValueError:continue
        prefix=line.split('Ads08BR1:',1)[0].split();pid=prefix[1] if len(prefix)>2 else 'unknown'
        identity=(j['timestamp'],pid,j['event'],j.get('placement_id',''),j.get('reason',''))
        if identity in seen:continue
        seen.add(identity)
        if pid not in processes:processes[pid]=f'qa-process-{len(processes)+1:02d}'
        timestamp=datetime.fromtimestamp(j['timestamp']/1000,tz=timezone.utc).astimezone(timezone(timedelta(hours=7), 'Asia/Jakarta')).isoformat()
        events.append({**j,'rule_revision':'three-formats-v3' if j['timestamp']>=final_since else 'recording-independent-v2' if 'owner_record' in tracepath.name else 'original-shared-v1','timestamp':timestamp,'scenario_id':processes[pid],
            'SDK_callback':j['event'] if j['event'] in ['LOADED','RENDERED','PRESENTED','SDK_IMPRESSION','SDK_DISMISSED','SDK_SHOW_FAILED'] else '',
            'device':device['model'],'build_fingerprint':device['fingerprint']})
    fields='timestamp,scenario_id,route,placement_id,event,reason,eligible,privacy_generation,foreground,safe_surface,ad_age_ms,away_ms,normal_gap_remaining_ms,shared_gap_remaining_ms,meaningful_actions_since_impression,interstitial_impressions_last_hour,SDK_callback,device,build_fingerprint,recording_gap_remaining_ms,session_gap_remaining_ms,cross_format_gap_remaining_ms,rule_revision'.split(',')
    csvout(R/'08B_R1_AD_EVENT_TRACE.csv',events,fields)
    matrix=[]
    counts={}
    for pid,screen,trigger,fmt,expect,rule in POLICY:
        observed=[j for j in events if j.get('placement_id')==pid and (pid not in ['IN-05','IN-06'] or j['rule_revision'] in ['recording-independent-v2','three-formats-v3'])]
        historical=Counter(j['event'] for j in observed)
        if pid in ['BA-01','BA-02']:observed=[]
        if pid in ['NA-01','AO-02']:observed=[j for j in observed if j['rule_revision']=='three-formats-v3']
        count=Counter(j['event'] for j in observed);counts[pid]=dict(count)
        reasons=sorted({j['reason'] for j in observed if j['event'] in ['OPPORTUNITY','EXPECTED_SKIP'] and j['reason'] not in ['NONE','']})
        outcome='SDK_IMPRESSION' if count['SDK_IMPRESSION'] else 'EXPECTED_SKIP' if any(j['event']=='EXPECTED_SKIP' or j['event']=='OPPORTUNITY' and j['reason']!='NONE' for j in observed) else 'EXCLUDED' if expect=='EXCLUDED' else 'NOT_TESTED'
        notes=[]
        if pid in ['NA-04','NA-05'] and 'physical_three_formats_browse.txt' in results:
            outcome='EXPECTED_SKIP';reasons.append('SHORT_ORGANIC_LIBRARY')
        if pid=='NO-01' and any(v.get('composer_requests_while_playing')==0 for v in results.values()):
            outcome='EXPECTED_SKIP';reasons.append('ACTUAL_PLAYBACK_ZERO_NEW_REQUESTS')
        if pid=='NO-02' and any(v.get('fullscreen_privacy_cache_cleared') for v in results.values()):
            outcome='EXPECTED_SKIP';reasons.append('REAL_OFFICIAL_PRIVACY_FORM_CACHE_INVALIDATION')
        if pid in ['IN-01','IN-02','IN-03','IN-04','IN-05','IN-06','IN-07']:
            notes.append('Uses shared preloaded interstitial pool; request/load callbacks are not attributed to a future placement. Per-placement request/load=0 means not independently attributable, not no preload.')
        if pid in ['IN-05','IN-06']:notes.append('Owner ADR 09 supersedes original shared clock: recording family 90s independent from NORMAL/ordinary EXPORT, global cross-family guard 15s and App Open guard 90s remain. Only post-decision trace is counted here.')
        if pid=='BA-01':notes.append(f'Removed by ADR 10 after earlier banner UX acceptance. Historical prior-build SDK impressions={historical["SDK_IMPRESSION"]}; none are claimed active in final build.')
        if pid=='AO-01':notes.append('Existing owner data retained; no reinstall/data clear to manufacture a first-ever launch. Deterministic first-launch suppression tested.')
        if pid in ['AO-02','AO-03']:notes.append('AO-02 positive proof is a real fresh-Activity/task relaunch in a retained warm process with SDK cache; it is NOT a process-death cold-start creative. Cold cache-miss and short interactive resume skip promptly. No synthetic cache or time.')
        if pid in ['NA-04','NA-05']:notes.append('Short organic libraries skip; fixture media was not fabricated. Face library was opened and one original recording observed; a thumbnail screenshot was not retained to avoid packaging user imagery.')
        matrix.append(dict(placement_id=pid,screen=screen,trigger=trigger,ad_format='INTERSTITIAL' if fmt in ['NORMAL','EXPORT','RECORDING'] else fmt,why_expected=rule,
            policy_family=fmt,cross_family_anti_sandwich_seconds=15,consent_state='Official UMP state in event trace; true eligibility never proves PA/NPA/LTD',eligibility_rules=rule,
            normal_cooldown_seconds=90,shared_fullscreen_gap_seconds=90,meaningful_actions_required='First:1; subsequent interstitials:2 distinct completed activities',rolling_hour_cap=8,
            expected_show_or_skip=expect,physical_test_timestamp=observed[0]['timestamp'] if observed else '',actual_sdk_requests=count['REQUESTED'],actual_loaded=count['LOADED'],
            actual_presented_or_rendered=count['PRESENTED']+count['RENDERED'],actual_impressions=count['SDK_IMPRESSION'],actual_dismissed=count['SDK_DISMISSED'],
            skip_reason=';'.join(reasons),screen_or_log_evidence='08B_R1_AD_EVENT_TRACE.csv; evidence_optional/scenario_summary.json',outcome=outcome,historical_impressions=historical['SDK_IMPRESSION'] if pid in ['BA-01','BA-02'] else '',notes=' '.join(notes)))
    csvout(R/'08B_R1_AD_PLACEMENT_MATRIX.csv',matrix,list(matrix[0]))
    (E/'callback_counts.json').write_text(json.dumps(counts,indent=2),encoding='utf-8')
    tests=[]
    for folder in ['app/build/test-results/testFirebaseQaUnitTest','music/build/test-results/test']:
        roots=[ET.parse(p).getroot() for p in (ROOT/folder).glob('TEST-*.xml')]
        tests.append({'suite':folder,'tests':sum(int(x.get('tests',0)) for x in roots),'failures':sum(int(x.get('failures',0)) for x in roots),'errors':sum(int(x.get('errors',0)) for x in roots)})
    lint=Counter(x.get('severity') for x in ET.parse(ROOT/'app/build/reports/lint-results-firebaseQa.xml').getroot())
    apk=ROOT/'handover/phase_08b_r1/Kinetic_Music_Pendulum_08B_R1_testOnly.apk'
    summary={'tests':tests,'lint':dict(lint),'apk':{'path':str(apk),'bytes':apk.stat().st_size,'sha256':sha(apk)},'counts':counts,'owner_banner':'REMOVED_BY_LATEST_OWNER_REQUEST','owner_audio_hand_sample':'CLEAN_REPORTED_BY_OWNER','programmatic_limited_ads':'OWNER_VERIFIED_ON_NOT_DIRECT_CONSOLE_ACCESS'}
    (R/'VALIDATION_SUMMARY.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    md('01_IMPLEMENTATION_CHANGELOG.md','''# PHASE 08B-R1 implementation and scoped authorization

Owner explicitly requested execution of the attached corrective 08B-R1 prompt and physical POCO USB UAT. Root evergreen AGENTS supersedes archived 00C execution locks; historical evidence stays untouched. This is 08B-R1 only, not 08C or a production release. NO_GIT_REPO; no init/commit/push/reset/clean.

- NORMAL 120s -> 90s. Latest owner ADR 09: session/ordinary-export and verified-recording families have independent persisted 90s clocks from dismissal, a 15s cross-family anti-sandwich guard, and 90s App Open protection. Global rolling cap remains 8 actual interstitial impressions/hour. These product defaults do not assert Google/legal certification.
- AdOpportunities centralizes routes, placement IDs and real four-entry catalog boundaries. Hand/Face performance qualification requires >=3 actual musical commands spanning >=5s, with stable session identity. Recording attempts consume that performance. Verified private MP4 after the finalization Lottie owns one opportunity BEFORE Save/Share. Successful manual Start and Stop count as two real actions only after verification; auto-stop does not invent a second action. Gallery publication and Back do not create another recording opportunity. Ordinary Back, cancellation, failures and idle visits do not qualify.
- Fresh task/startup uses prior engagement and third entry, the existing first native traversal and ready cache, with immediate continuation on miss; warm resume retains 30min. No timer or network wait is added to startup. The existing loading surface hands over immediately after the genuine first traversal unless an already-ready App Open presents; no late Home overlay, Hz change or fabricated callback.
- Persisted crash/clock recovery now survives a second process without extending on each normal restart. A prior interrupted legacy fullscreen left a genuine recovery guard in early physical probes; those skips are preserved in evidence.
- Native after 6 -> 4 real entries; new Templates/Creations slot; Home now has one native after its CTAs. Latest ADR 10 REMOVES banners entirely, superseding the intermediate banner acceptance. Only App Open, Native and Interstitial demo units remain. Owner separately accepted Lottie -> recording interstitial -> Save/Share ordering; whole-phase acceptance remains pending.
- One mounted route, 210ms forward/180ms Home return alpha+10dp entry. Reduced animation honors platform animation enablement and Compose duration scale; no simultaneous outgoing/incoming CameraX/EGL surfaces. Ad requests pause during transition. Duplicate completed boundaries are consumed.
- Consumer Privacy/About/language copy corrected; obsolete QA claims removed from runtime. Terms row disabled truthfully because final terms are not supplied; no invented agreement. Original third-party license text remains intact, with obsolete phase/alpha framing removed from its introduction.
- Missing Home/editor strings translated across all declared locales; prior English pattern/instrument descriptions translated. Hand/Face HUD enum/neutral labels use cached localized labels; no new work in real-time audio callbacks. Exact string differences are in COPY_CHANGES.csv.

Saved composition schema, Room/data, synthesis, export production profile, 19 geometries, 19 templates, 20 programs, 8 palettes and original assets remain intact. Final baseline/hash protection and logical creation/favorite comparison are in delivery integrity/evidence. No global phone settings, uninstall or app-data clear.
''')
    policy='\n'.join(f'|{a}|{b}|{d}|{e}|{f}|' for a,b,c,d,e,f in POLICY)
    md('02_AD_POLICY_AND_OPPORTUNITY_MATRIX.md',f'''# Policy and opportunity map

One orchestrator, official UMP eligibility/generation gate, SDK-owned attribution/AdChoices/click handling, no production ad units. Opportunities are consumed even on skip, before destination/result interaction. No delayed queue.

|ID|Surface|Format|Expected|Guard / exclusion|
|---|---|---|---|---|
{policy}

Latest timing authority is 09_OWNER_RECORDING_BOUNDARY_ADR.md; earlier global-90s results are historical and labeled by rule_revision. Full measured results: 08B_R1_AD_PLACEMENT_MATRIX.csv and 08B_R1_AD_EVENT_TRACE.csv. Shared cache loads cannot honestly be assigned to a future completed-work placement. Render/load alone never count as an impression. Foreground=false in an SDK show callback can describe the host pausing for the official fullscreen AdActivity; eligibility was checked before presentation.

Primary references reviewed: [interstitial placement](https://support.google.com/admob/answer/6201362), [recommended transitions](https://support.google.com/admob/answer/6201350), [App Open](https://developers.google.com/admob/android/next-gen/app-open), [banner cautions](https://support.google.com/admob/answer/6275345), [native attribution](https://developers.google.com/admob/android/next-gen/native/advanced). Numeric frequency defaults are the owner's product choices.
''')
    md('03_UMP_GDPR_US_QA.md','''# Official UMP and privacy QA

Google UMP 4.0.0 and GMA Next-Gen 1.6.0 remain pinned. Delivered geography NONE; instrumentation alone decorates official request parameters for a registered test device. No SDK results, IAB consent fields, personalization or npa values are forged. Genuine owner App ID remains excluded local configuration; the three current units are official Google DEMOs; the old banner unit is removed. Test registration identifiers stay only in excluded local testing evidence.

The local event trace records request eligibility and cache-generation invalidation. GMA initialization/request gates wait for requestConsentInfoUpdate and resolved official flow. canRequestAds is an eligibility signal, not a PA/NPA/LTD classification. Official first-form QA reset is explicit and testOnly/registered-device guarded; delivered production-default geography stays NONE. Source revocation destroys caches; pending network requests cannot be unsent. Deterministic refusal/ineligible, error, generation and restart cases ran with the JVM suite. Actual region/form results are enumerated in 08B_R1_SCENARIO_RESULTS.md; prior 08B evidence is historical, never silently presented as a fresh R1 execution.

Owner initially had not checked Programmatic limited ads, then explicitly confirmed it ON in this conversation. Status: OWNER_VERIFIED_ON; no direct Console access/screenshot claim. SERVING_MODE_UNVERIFIED remains correct for DEMO creatives. Expanded collapsible fill and actual revenue are vendor-controlled.

Privacy Policy HTTPS 200 was fetched and inspected. Its camera/local processing, optional Firebase, advertising/consent and exported-file retention descriptions broadly align with current SDKs/permissions. Public policy uses the shorter name Pendulum Music; owner should align operator/product naming and finish Terms before release. Terms are disabled in-app, not invented. License notices retain original required license bodies and URLs; these legal texts are not machine-translated.

No global network, airplane mode or Wi-Fi changes were authorized. A genuine radio-off/offline runtime case is NOT_TESTED unless separately recorded in scenario evidence; deterministic driver/network-error recovery is not claimed as physical offline proof. No legal certification or Play-release approval is asserted.

References: [official UMP](https://developers.google.com/admob/android/privacy), [Limited Ads](https://support.google.com/admob/answer/10105530).
''')
    md('04_SETTINGS_AND_RELEASE_COPY_AUDIT.md','''# Consumer copy and Settings audit

COPY_CHANGES.csv enumerates changed effective values with before/after in each locale. COPY_RESIDUES.csv lists remaining search hits with context. The four English owner/phase/planned strings are dormant resource definitions after removing their UI branches; no reachable Settings/Home control uses them. Code/test symbols, QA APK version metadata and genuine original catalog names are not blindly renamed.

Removed runtime references to eligible QA builds, owner Firebase setup, obsolete four instruments/export-planned claims and draft-language prompts. Privacy still explains Google AdMob, UMP, optional Firebase and device/network/local-storage use. Analytics and diagnostics display persisted actual choices and disable honestly if unavailable. Privacy Policy is a labeled real link. Terms is disabled with a localized availability explanation; store rating remains disabled because no published store listing is available. About reflects current features. Full legal publication remains an owner release dependency.

Settings rows and action controls retain >=48dp target sizing and scrolling. Phone locale screenshots and constrained-layout evidence are outside DELTA. Screenshot capture is execution evidence, not professional language proofreading or a blanket no-truncation assertion. Locale/layout captures were made before final banner removal and the last privacy-copy refinement; final Home/native and startup were separately exercised. Do not claim every final-language/result layout was visually rechecked. Third-party licenses and authored/user text are explicit translation exemptions. The official SDK-rendered UMP form still displays the AdMob Console name with Firebase QA; source app label is clean. Owner must rename that Console display name; official consent wording is never patched. No credentials, owner App ID or production ad-unit values are included in these reports.
''')
    audit=json.loads((R/'RESOURCE_AUDIT.json').read_text())
    locale_table='\n'.join(f'|{k}|{v["covered"]}/{v["total"]}|{len(v["missing_translatable"])}|{len(v["format_errors"])}|' for k,v in audit['locales'].items())
    md('05_LOCALIZATION_AUDIT.md',f'''# Localization audit

Declared locales: en, de-DE, fr-FR, es-ES, pt-BR, ja-JP, ko-KR, zh-Hant. Android's generic-language plus regional override resolution is preserved. Inventory scans ALL XML string/plural/array keys and Kotlin Compose/semantics/Canvas text paths. Effective fallback is recorded rather than silently counted as a translated definition.

|Locale|Effective keys|Missing translatable|Format mismatches|
|---|---:|---:|---:|
{locale_table}

LOCALIZATION_COVERAGE.csv has every key and explicit nontranslatable/identical-English review classifications. Plural placeholder comparison checks each localized plural form against the default other form; differing grammatical form counts are valid. 35 nontranslatable keys include branding, note names/notation and dormant planned labels. No RTL language is declared. XML linking/lint validate escaping and resource syntax.

KOTLIN_VISIBLE_TEXT_REVIEW.csv contains {audit['kotlin_text_paths_for_review']} literal/interpolated rendering paths, not that many untranslated English sentences. These include numeric musical notation, user titles, original song/preset/section names, SDK ad content and glyphs. Hand enum/program captions, Face neutral/BASE captions and custom instrument selection were corrected. Remaining original names, musical genres/section notation and third-party license bodies are documented exemptions; identical values also require language review. No claim of zero English-shaped musical terms or 100% professionally proofread copy.

All eight locales were actually switched through the app locale framework on the POCO, including Home, Songs, Hand/Face hubs, Settings/Privacy, Composer and export options. The previous app language was restored. 360/393dp and 1.0/1.3 font cases use test-only Compose constraints on the physical phone, not altered global density/font settings. Result playback/export verification is measured in English; every result variant in every locale is not claimed tested. Translations remain engineering drafts pending native-speaker review.
''')
    gfx_files=list(E.rglob('gfx_navigation.txt'))
    gfx=next((read(p) for p in gfx_files if 'Total frames rendered' in read(p)),'No valid live-process gfx dump captured.')
    lines=[l.strip() for l in gfx.splitlines() if any(k in l for k in ['Total frames rendered','Janky frames','percentile','Missed Vsync','High input latency'])]
    md('06_NAVIGATION_SMOOTHNESS_PERFORMANCE.md',f'''# Navigation and performance

Single-route entry animation: 210ms forward, 180ms return to Home, alpha +10dp; platform reduced animation respected. The old live CameraX/EGL surface is disposed before mounting the new route. No artificial ad loading screen. Existing camera/result sub-state architecture is retained; no navigation framework migration.

Physical navigation runner exercised Home -> Songs/Settings/Hand hub/Face hub/Templates/Creations -> Home and Composer exit with playback stopped. Detailed assertion results are in physical_navigation evidence. Instrumentation/screenshots and SDK initialization can affect this sample; no matched pre-change numeric baseline exists. Therefore these numbers are Android HWUI statistics, not OpenGL presentation FPS or proof of an improvement percentage.

Method: reset gfxinfo for this package, collect framestats before the instrumented process exits. An earlier after-process-exit dump was unusable and is not treated as zero jank.

```
{chr(10).join(lines) or gfx}
```

Audio/export samples record real AudioTrack diagnostics; owner reported the bounded Hand sample clean. No full-volume/headphone/thermal/long-duration or optical-latency certification. Measured jank is nonzero and the HWUI tail includes large frame times; smoothness is not a blanket numeric PASS. No new audio callback logging, synthesis change, display Hz change or live-FPS-to-export coupling.

References: [Compose animation](https://developer.android.com/develop/ui/compose/animation/quick-guide), [FrameTimingMetric](https://developer.android.com/topic/performance/benchmarking/macrobenchmark-metrics).
''')
    status_table='\n'.join(f'|{k}|{v.get("result","UNCLASSIFIED")}|{v.get("detail","")}|' for k,v in results.items())
    md('08B_R1_SCENARIO_RESULTS.md',f'''# Executed physical scenarios and missing gates

Device: POCO {device['model']}, API {device['api']}, USB df286ab3, physical (not an AVD). Application com.kineticmusic.pendulum, testOnly. All source/build changes are bounded to 08B-R1.

|Evidence file|Actual runner outcome|Detail|
|---|---|---|
{status_table}

Runner PASS means only its executed assertions; inspect each JSON field for whether fullscreen was actually observed. A failed first system-Back automation attempt is retained; app-button retry is separately identified. An early browse runner interrupted by starting another instrumentation process is retained and superseded by the complete sequential rerun. Neither is concealed as a product PASS. The phone accepts in-app accessibility actions; official ad X dismissal is distinct from a system Back that SDK/OEM may ignore.

Placement-by-placement counts, including every missing/conditional placement, are in the matrix and event trace. First-ever app installation was not recreated by clearing data. The registered QA device used the official UMP reset API in instrumentation only for the first-required-form test; music data/favorites were preserved. App Open positive proof, if present in the appopen scenario, is a real retained-process task relaunch. Process-death cold-start positive remains NOT_OBSERVED; expired/missing caches skip. Collapsible/banner format is removed by owner, not an outstanding fill gate. No-fill/failure paths are deterministically tested; a real Google no-fill is not asserted unless logged. Rolling cap is tested deterministically, not by farming eight live impressions. NORMAL/shared 89s/90s, one/two distinct actions, idempotency, cold/warm/startup, persistence and privacy-gate cases ran in JVM tests.

Physical camera/recording/UMP coverage is exactly the rows above. Unexecuted refusal/manage/offline/restart variants remain NOT_TESTED, even if prior 08B reports covered related happy paths. Owner listening and UX observations are scoped to their specific samples; phase-wide owner acceptance stays pending.
''')
    visible='\n'.join(f'- **{row["placement_id"]} · {row["screen"]}**: {row["outcome"]}; impression SDK={row["actual_impressions"]}; alasan skip={row["skip_reason"] or "lihat catatan matrix"}.' for row in matrix)
    md('WHERE_ADS_ACTUALLY_APPEARED_ID.md',f'''# Lokasi iklan yang benar-benar terukur di POCO

Hanya callback SDK_IMPRESSION dihitung sebagai impression. LOADED/RENDERED saja tidak berarti pengguna melihat iklan. Angka merupakan callback sampel QA, bukan fill-rate atau pendapatan. NA-06 menggabungkan Templates dan Creations; bedakan lewat kolom route pada trace.

{visible}

Banner kemudian DIHAPUS atas instruksi owner terbaru. Format final hanya App Open, Native dan Interstitial. Audio sampel Hand dinyatakan bersih. Programmatic limited ads ON dikonfirmasi owner; PA/NPA/LTD tetap belum terverifikasi dari DEMO. Screenshot/log asli ada di evidence_optional, di luar DELTA. Tidak ada screenshot iklan buatan, klik advertiser, atau jaminan setiap peluang mendapat fill.
''')
    checklist='''# Checklist owner POCO 08B-R1

Status akhir fase tetap OWNER UAT PENDING; persetujuan banner tidak otomatis menerima seluruh fase.

1. Buka aplikasi: App Open hanya saat siap pada layar awal. Setelah ditutup, Home tampil tanpa banner; tombol/navigasi mudah disentuh.
2. Gulir Home: semua CTA Hand/Face dan koleksi tetap dapat diakses.
3. Buka Songs; iklan native muncul setelah empat lagu, jelas bertanda iklan dan bukan kartu lagu.
4. Cari hingga tersisa 1-2 lagu: tidak ada slot kosong atau iklan dipaksakan.
5. Buka Templates/Creations: iklan tidak menutupi tombol Open/Rename/Delete.
6. Mainkan Composer, simpan, buka ulang; periksa karya lama tetap benar.
7. Save & Exit setelah bekerja: jika iklan muncul, tutup X; tujuan tetap benar. Back biasa/discard tidak memicu iklan.
8. Mainkan Hand: tidak ada iklan saat kamera/audio aktif. Selesai, kembali ke hub/Home dan periksa musik benar-benar berhenti.
9. Mainkan Face setelah kalibrasi; cek transisi, audio, kamera berhenti dan tidak ada iklan di tengah permainan.
10. Rekam Hand/Face: Lottie selesai -> interstitial bila eligible -> pilihan Save to Gallery/Share. Share tidak otomatis menyimpan ke Galeri. Save/Back tidak memunculkan iklan kedua.
11. Batalkan rekaman: tidak ada iklan dan tidak ada hasil palsu.
12. Ekspor WAV 30 detik / MP4 15 detik, putar file; periksa audio dan sinkronisasi, tanpa menganggap sample ini tes durasi panjang.
13. Settings -> Privacy & Data: ubah pilihan melalui formulir Google resmi; musik tetap dapat dipakai. Cek sakelar analytics/diagnostics sesuai pilihan nyata.
14. Ganti delapan bahasa, periksa label panjang, Privacy, editor dan tombol ekspor; laporkan terjemahan yang kurang alami.
15. Nilai perpindahan layar dan frekuensi iklan: terasa wajar atau mengganggu. Catat device, langkah, hasil, dan PASS/PARTIAL/FAIL.

Tidak ada ajakan mengeklik advertiser. App Open tidak wajib tampil jika tidak ada loading nyata/cache siap. Jangan menghapus data/karya untuk mengulang tes.
'''
    md('08B_R1_OWNER_POCO_UAT_CHECKLIST_ID.md',checklist)
    md('07_FINAL_QA_AND_OWNER_UAT.md',f'''# PHASE 08B-R1 - PARTIAL - OWNER UAT PENDING

Engineering and bounded real POCO checks delivered for owner review; no whole-phase OWNER ACCEPTED claim, no 08C. Exact scenario and callback ledgers are mandatory companions to this summary.

Tests: {sum(t['tests'] for t in tests)} JVM cases, {sum(t['failures']+t['errors'] for t in tests)} failures/errors. Lint: {dict(lint)}. Gradle assembleFirebaseQa, relevant tests and lint actually ran. Instrumentation APK is tooling only, not a second app implementation. Final main package remains com.kineticmusic.pendulum with official Google DEMO units and geography NONE.

APK: `{apk}` | {apk.stat().st_size} bytes | SHA-256 `{sha(apk)}`.

Actual camera, audio, exports, locale, layout, navigation and UMP cases: 08B_R1_SCENARIO_RESULTS.md and evidence_optional/scenario_summary.json. Legacy/earlier-candidate evidence is distinguished from the final-source runs; changes between candidates are recorded, not hidden. Source-level catalog/storage protection and logical data before/after are checked separately.

Owner decisions recorded: earlier banner proportions accepted then superseded by explicit banner removal; bounded Hand audio reported clean; new recording ordering accepted; Programmatic limited ads confirmed ON. Whole-phase owner gate remains PENDING. Native-language proofreading, any unexecuted physical privacy/offline or recording variant, process-death cold cache misses, full-volume/long-duration tests and final Terms remain explicitly documented; banner/collapsible is removed and is not an acceptance gate; see per-scenario ledger. No app-side failure may be waived as vendor uncertainty. Remaining evidence gaps: genuine offline/network-failure device case, EEA purpose-specific custom changes, fresh US opt-out radio persistence capture, and exhaustive final-copy visual proofreading. Official EEA refusal/accept/reopen and real pre-change fullscreen-cache invalidation passed. US official form/opt-out path opened and closed; numeric GPP fields were not exposed, and the reopen screenshot arrived before form pixels, so no fresh persistence PASS is asserted.

Lean DELTA, DELTA_MANIFEST.csv, DELIVERY_INTEGRITY.json, APK metadata and evidence index are generated by package_delta.py. APK, raw logs/screenshots/traces/media, Firebase JSON, local.properties, SDK/build/cache trees, private test registration, user databases and unchanged assets are excluded from DELTA. No app data clear/uninstall, global device change, Git mutation, production ad unit or release operation.

STOP - AWAIT OWNER REVIEW.
''')
    print(json.dumps({'tests':tests,'lint':dict(lint),'impressions':{p:c.get('SDK_IMPRESSION',0) for p,c in counts.items()},'scenarios':len(results)},indent=2))

if __name__=='__main__':main()
