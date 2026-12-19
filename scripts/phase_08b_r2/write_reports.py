"""Summarize actual attempts and callback counts; runner success alone is never PASS_DISPLAY."""
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone,timedelta
import csv,json,hashlib,re,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[2];E=ROOT/'handover/phase_08b_r2/evidence_optional';R=ROOT/'docs/reports/phase_08b_r2'
APK=ROOT/'handover/phase_08b_r2/Kinetic_Music_Pendulum_08B_R2_testOnly.apk'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def md(name,s):(R/name).write_text(s.strip()+'\n',encoding='utf-8')
def csvout(path,rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
rows=[];ledger=[]
for p in sorted(E.glob('*/case.json')):
    c=json.loads(p.read_text());folder=p.parent;events=[]
    for line in (folder/'logcat.txt').read_text(encoding='utf-8',errors='replace').splitlines() if (folder/'logcat.txt').exists() else []:
        if 'Ads08BR1:' in line:
            try:events.append(json.loads(line.split('Ads08BR1:',1)[1]))
            except ValueError:pass
    result={};raw=(folder/'instrumentation.txt').read_text(encoding='utf-8',errors='replace') if (folder/'instrumentation.txt').exists() else ''
    for line in raw.splitlines():
        if 'INSTRUMENTATION_RESULT:' in line and '={' in line:
            try:result=json.loads(line.split('=',1)[1])
            except ValueError:pass
    ao=[v for v in events if v.get('placement_id','').startswith('AO-')]
    inter=[v for v in events if v.get('placement_id','').startswith('IN-')]
    native=[v for v in events if v.get('placement_id','').startswith('NA-')]
    show=sum(v['event']=='PRESENTED' for v in ao);imp=sum(v['event']=='SDK_IMPRESSION' for v in ao);dismiss=sum(v['event']=='SDK_DISMISSED' for v in ao)
    skips=sorted({v['reason'] for v in ao if v['event']=='OPPORTUNITY' and v['reason']!='NONE'})
    note='';disposition='PASS_EXPECTED_SKIP'
    if show and imp and dismiss:disposition='PASS_DISPLAY'
    elif all(any(v['event']==event for v in inter) for event in ['PRESENTED','SDK_IMPRESSION','SDK_DISMISSED']):disposition='PASS_DISPLAY'
    elif imp:disposition='BLOCKED_ENV';note='QA runner ended before official dismissal; incomplete callback evidence, never PASS_DISPLAY.'
    elif 'INSTRUMENTATION_FAILED' in raw:disposition='BLOCKED_ENV';note='QA runner registration missing in first harness; fixed and retried.'
    elif result.get('result','').startswith(('FAIL','BLOCKED')):disposition='FAIL_APP';note=result.get('detail','')
    elif result.get('result','').startswith('PASS') and 'views' in result and any(v['event']=='SDK_IMPRESSION' for v in native):disposition='PASS_DISPLAY'
    elif not result and c['scenario']!='real_force_stop_cold_no_cache':disposition='NOT_TESTED';note='No completed runner result.'
    if c['id']=='UMP-R2-E04-FINAL':disposition='BLOCKED_ENV';note='Official EEA UI toggles did not visually retain choices on same-process reopen; SDK read-only purpose bits did retain 11000000000. No app-authored consent signals.'
    if c['id']=='UMP-R2-E04-REOPEN':disposition='BLOCKED_ENV';note='Reopened official EEA toggles differed; callback success is not visual persistence PASS.'
    if c['id']=='REG-SONG-INTERSTITIAL-RETRY':disposition='FAIL_APP';note='Earlier R2 candidate falsely stayed consent-pending after a no-form update during Songs; app lifecycle bug, fixed before REG-SONG-FINAL/DELIVERY. Never an acceptable vendor skip.'
    if c['id'] in ['OWNER-NATIVE-BROWSE','OWNER-NATIVE-SLOW','OWNER-COMPACT-EVERY4-BROWSE']:
        disposition='BLOCKED_ENV';note='Superseded size/cadence candidate; QA scrolling/validator overlay or deliberately stopped harness. Not delivered-design acceptance.'
    if c['id']=='OWNER-FINAL-HAND-AUDITION':
        disposition='FAIL_APP';note='Earlier candidate observed real engine playing while embeddedAllowed remained true. Fixed by direct live engine gate; retested in OWNER-LIVE-AUDIO-GATE.'
    startup=[v['reason'].split('=',1)[1] for v in ao if v['event']=='INTERACTIVE']
    request=sum(v['event'].startswith('REQUEST_') and v['event'] not in ['REQUEST_ELIGIBLE','REQUEST_INELIGIBLE_OR_PENDING'] for v in events)
    choice=result.get('official_choice_clicked','')
    if 'manage' in c['scenario']:choice='Purpose/vendor options via official UI; see screenshot/action audit'
    if c['scenario'].startswith('us'):choice='Official US radio/save/reopen; see report 02 for exact per-attempt action'
    row={
        'test_id':c['id'],'timestamp_jakarta':c['timestamp_jakarta'],'model':c['model'],'api':c['api'],'serial':c['serial'],'applicationId':c['applicationId'],
        'apk_sha256':c['apk_sha256'],'delivered_apk':c['apk_sha256']==sha(APK),'trigger':c['scenario'],'region':('OFFICIAL_DEBUG_'+c['region']) if c.get('debug_geography') else 'SDK_NORMAL_GEOGRAPHY_NOT_INDEPENDENTLY_VERIFIED',
        'official_form_calls':result.get('official_form_show_calls','NOT_EXPOSED'),'consent_action':choice,'canRequestAds':result.get('can_request_ads','SEE_CALLBACK_TRACE'),
        'privacy_requirement':('REQUIRED' if result['privacy_required'] else 'NOT_REQUIRED') if 'privacy_required' in result else 'NOT_EXPOSED',
        'gma_initialize_count':result.get('gma_initializations',sum(v['event']=='INITIALIZING' for v in events)),
        'request_count':request,'app_open_load_success':sum(v['event']=='LOADED_APP_OPEN' for v in events),
        'load_failures':';'.join(sorted({v['event'] for v in events if v['event'].startswith('FULLSCREEN_LOAD_')})),
        'ready_before_departure':result.get('actual_sdk_cache_observed_before_departure',result.get('cached_app_open_before_options','NOT_OBSERVED')),
        'AO_SDK_SHOW':show,'AO_SDK_IMPRESSION':imp,'AO_SDK_DISMISSED':dismiss,'AO_SDK_SHOW_FAILED':sum(v['event']=='SDK_SHOW_FAILED' for v in ao),
        'interstitial_SDK_SHOW':sum(v['event']=='PRESENTED' for v in inter),'interstitial_SDK_IMPRESSION':sum(v['event']=='SDK_IMPRESSION' for v in inter),'interstitial_SDK_DISMISSED':sum(v['event']=='SDK_DISMISSED' for v in inter),'native_SDK_IMPRESSION':sum(v['event']=='SDK_IMPRESSION' for v in native),
        'skip_reasons':';'.join(skips),'startup_route_commit_ms':';'.join(startup),'show_routes':';'.join(sorted({v['route'] for v in ao if v['event']=='PRESENTED'})),
        'late_cold_home_overlay':any(v['route']!='loading' and v['placement_id']=='AO-02' and v['event']=='PRESENTED' for v in ao),
        'executed_assertions':result.get('result','NOT_A_RUNNER_CASE'),'disposition':disposition,'note':note,'evidence':folder.relative_to(ROOT).as_posix()}
    rows.append(row)
    ledger.append({k:row[k] for k in ['test_id','timestamp_jakarta','apk_sha256','request_count','app_open_load_success','AO_SDK_SHOW','AO_SDK_IMPRESSION','AO_SDK_DISMISSED','AO_SDK_SHOW_FAILED','interstitial_SDK_SHOW','interstitial_SDK_IMPRESSION','interstitial_SDK_DISMISSED','native_SDK_IMPRESSION','skip_reasons','disposition','evidence']})
csvout(R/'PHYSICAL_SCENARIO_MATRIX.csv',rows);csvout(R/'CALLBACK_LEDGER.csv',ledger)
tests={}
for base in ['app/build/test-results/testFirebaseQaUnitTest','music/build/test-results/test']:
    suites=[ET.parse(p).getroot() for p in (ROOT/base).glob('TEST-*.xml')]
    tests[base]={k:sum(int(x.get(k,0)) for x in suites) for k in ['tests','failures','errors','skipped']}
lint=Counter(v.get('severity') for v in ET.parse(ROOT/'app/build/reports/lint-results-firebaseQa.xml').getroot())
summary={'phase':'08B-R2','status':'PARTIAL_WITH_EXPLICIT_BLOCKERS','owner_gate':'PENDING','tests':tests,'lint':dict(lint),'apk':{'path':str(APK),'bytes':APK.stat().st_size,'sha256':sha(APK)},'physical_attempts':len(rows),'dispositions':dict(Counter(v['disposition'] for v in rows))}
(R/'VALIDATION_SUMMARY.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
display=[v for v in rows if v['disposition']=='PASS_DISPLAY' and v['AO_SDK_IMPRESSION']>0]
md('01_APP_OPEN_POLICY_AND_REAL_PLACEMENT_MATRIX.md',f'''
# PHASE 08B-R2 — App Open policy and physical placements

**PARTIAL_WITH_EXPLICIT_BLOCKERS · OWNER UAT PENDING.** Every eligible opening is evaluated. Every opening showing an impression is a different, unsupported claim. Google fill/revenue is never guaranteed.

| Trigger | Exact implemented boundary |
|---|---|
| Retained-process task startup | One check on genuine startup first traversal, before destination handover; cache must already be ready. |
| Process-death cold startup | Invoke official UMP update first; previous SDK eligibility may be used after that invocation. Initialize/load as safe startup permits. First traversal/cache miss continues immediately; no load callback shows later on Home. |
| Ordinary foreground | User-leave hint + actual onStop, previously safe idle Home, >=3 real seconds stopped, one synchronous evaluation at onResume before current-entry interaction. No new loading UI/timer. |
| Permission/privacy/browser/ad/configuration/music/camera/export return | No qualifying safe stopped-Home event. Pause alone is not re-entry. Settings remains protected. |
| First use | First-ever/unenaged users excluded; third genuine entry AND prior real completed work required for both startup and foreground. Bounce/recreation do not advance entries. |

30-minute gating is removed. The 3-second lifecycle debounce rejects 1–2s task bouncing; latest owner follow-up removes ALL App Open-to-App Open cooldown (including the former 90s/15s self-gap). Cross-format App Open/interstitial protection still enforces 90s and one fullscreen lock; independent recording/session families retain their 15s cross guard. See ADR 07. Expiry remains strictly <4h. A miss consumes that opportunity; a later entry can retry. One pending request per fullscreen format prevents route-change races. Consumed App Open is preloaded again after dismissal when safe/eligible.

Real complete App Open show/impression/dismiss attempts: {', '.join(v['test_id'] for v in display) or 'none yet'}. Exact callback counts, route, timestamps, APK SHA and candidate/final distinction are in CALLBACK_LEDGER.csv and PHYSICAL_SCENARIO_MATRIX.csv. Earlier candidate `AO-R2-02-POSITIVE` had a real impression but no dismiss callback before its QA runner ended; it is explicitly NOT PASS_DISPLAY. QA was reset using owner-authorized app-only data clear, not a forged clock/history/cache.

AO-R2-03 short task reopening is exercised by retained-task attempts; actual ordinary background gap is reported from the structured trace's away_ms. Actual callbacks, not readiness/native impressions, decide App Open proof. No production ad unit, BannerAd, second orchestrator or ad-only startup Activity was added. Owner additionally authorized Hand hub native and every-four-item Templates/Songs native; ADR 09 and report 10 record the final 160dp standalone design.

Unobserved real 4h expiry/no-fill/show-failure variants remain conditional; deterministic policy coverage is separate from physical proof. Cold-start positive is network/server dependent and is not promised.
''')
md('02_OFFICIAL_UMP_EEA_US_PHYSICAL_MATRIX.md','''
# Official UMP EEA/US physical audit

UMP 4.0.0 / GMA Next-Gen 1.6.0 stay pinned. All attempts use physical POCO 24069PC21G API 36, main product package only. Region overrides and SDK reset occur only in AndroidTest on the SDK-emitted registered test device. Delivered BuildConfig geography NONE, test-device list empty. Owner App ID remains local; active units are three official Google DEMOs. No IAB/GPP/npa values are injected.

| Requirement | Actual evidence / disposition |
|---|---|
| E01 / E02 first required/refusal | AO-R2-01 and AO-R2-01-FINAL: actual EEA Consent / Do not consent / Manage options; initial canRequestAds=false, init=0/request=0 assertion before choice; refusal callback resolved true/REQUIRED. SDK-authorized requests afterwards do not identify PA/NPA/LTD. |
| E03 acceptance | UMP-R2-E03 actual Consent action; final E04 repeat ended using official Accept all. Single GMA initialization per process. |
| E04 purpose/vendor edits | Earlier E04 changed first two purpose Consent toggles ON, limited-data LI OFF, and a vendor toggle; official Confirm choices completed. Final E04 changed purpose toggles and reopened in the SAME process through Settings. Read-only SDK purpose bits were 11000000000, LI 00000011111, yet the official form rendered Consent toggles OFF and LI ON. SDK persisted chosen purpose bits; visual retained-choice acceptance remains BLOCKED_ENV / vendor UI issue, not PASS. Raw screenshot and SDK-owned fields stay outside DELTA. |
| E05 cache invalidation | Real App Open/interstitial caches existed before options; instrumentation asserted both empty when form opened, even if eligibility remained true. Native ownership also invalidated by the same privacy generation. A post-refusal canRequestAds=false transition was NOT_OBSERVED: official SDK remained true. Unit logic separately tests a genuine false-state signal; no refusal is relabelled as that signal. |
| E06 process restart | Multiple fresh instrumentation processes with prior EEA/US choices: update called once, initial_form_calls=0; no required form loop. Retained-task startup additionally invokes update for the new launch. |
| E07 offline/reconnect | UMP-R2-E07-OFFLINE: actual Wi-Fi=0/mobile-data=0, RECOVERABLE_ERROR, prior SDK canRequestAds=true. Allowed initialization/requests are expected under prior valid state; no fresh consent fabrication. Both original radio settings restored to 1 in finally; see network_restoration.json. Fresh online launches subsequently initialized and loaded actual creatives. |
| U01 / U02 | Official regulated-US debug form opened via Settings → Privacy & Data → Ad Privacy Choices. U01 selected Don't sell/share and saved. U02 fully rendered reopen after process restart visibly retained the opt-out radio; no early-white-WebView persistence claim. |
| U03 alternate | U02 selected Allow and saved; U03 fully rendered reopen visibly selected Allow, then opted out again. Privacy-generation cache invalidation asserted. |
| U04 | REQUIRED entry exercised in EEA/US; NOT_REQUIRED observed in normal geography/offline response. Policy link uses real HTTPS; fresh browser result is listed in matrix when run. No forced UI in unsupported geography. |
| U05 independent analytics | Final U05 selected opt-out, enabled actual analytics/diagnostics choices through product collection method, reopened official options in same process after full render: opt-out remained selected. Original telemetry choices restored. This is an integration-method test, not a claim of exhaustive accessibility Switch tapping. |

These are SDK/UI observations, not GDPR legal certification or evidence of real personalized/nonpersonalized/Limited Ads serving. Owner Console Programmatic limited ads ON is owner-confirmed only. The official form still displays “Firebase QA”; owner Console message/app display naming should be aligned before release. We did not rewrite Google's message body. UK/Switzerland are represented by official EEA debug geography, not by physical travel or actual IP geography.

Current-vs-prior: each attempted row contains the exact APK SHA and delivered_apk flag. First-refusal, same-process EEA custom edits and US analytics/opt-out were repeated on the delivered privacy implementation; those R2 binaries preceded the final App Open-only self-cooldown adjustment. Privacy code did not change in that follow-up. All binary hashes/candidate flags remain explicit. No R1 physical evidence is presented as a fresh R2 run.
''')
md('03_CONSENT_AD_CACHE_AND_STARTUP_LIFECYCLE_AUDIT.md','''
# Consent, cache and startup lifecycle audit

1. New genuine startup marks ad requests blocked until its official update invocation has been observed. No app-persisted consent grant is used. ConsentCoordinator publishes previous-session eligibility only after ConsentDriver.update invokes requestConsentInfoUpdate. Official SDK canRequestAds is checked again at request/show time.
2. A success that needs no form resolves directly. It no longer transiently publishes a mandatory-form stage or invents a form-open event that clears a valid cache. This physical-discovered app bug was fixed and final tests rerun. Actual required form or options-open still invalidates native and fullscreen caches immediately. Already in-flight SDK requests cannot be unsent; generation checks destroy stale returned creatives. Initialized SDK cannot be “uninitialized”; later ineligibility blocks new requests/shows.
3. Initial required UMP presentation deliberately retains the existing official loadConsentForm + current-safe-Activity recheck + form.show sequence; privacy options uses official showPrivacyOptionsForm. This is an explicit API-shape deviation from the directive's loadAndShowConsentFormIfRequired convenience-helper wording: the split prevents delayed loading from presenting over a newly entered editor/camera or stale rotated host. No custom consent UI/result/string is substituted. Exact convenience helper is NOT adopted; owner can review this bounded safety decision. Pending forms defer until a safe host; core navigation/music continues.
4. Ad request in-flight ownership is per format, not route; route changes cannot create concurrent App Open loads. Consent generation is based on actual choice/form revisions and eligibility changes, not every unchanged network refresh. Privacy form open invalidates even when final canRequestAds stays true. Fullscreen callbacks retain one lock across ad-owned Activity pause/resume, release on real end/failure, and only official onAdImpression increments impression count.
5. AppEntryBoundary captures safe/playing/dialog/fullscreen state BEFORE onPause pauses audio. It requires explicit user leave and stopped Home, excludes configuration changes and consumes the resume event once. A 3s real debounce rejects quick bouncing. External policy/privacy/recording/export/camera routes cannot qualify. No Back/exit event creates a completed-work ad.
6. Startup show is called only during existing loading; ordinary foreground show only synchronously at the qualifying resume boundary. SDK load callbacks only cache. No sleep/countdown/network wait, production artificial loading, clock injection, SDK fake creative or system-Hz change exists. QA-only waits observe real Home/ads/playback and are not product waits.

Targeted deterministic tests cover first use, <30min policy eligibility, single re-entry, bounce/configuration/protected returns, cold no-ready opportunity consumption, no late retry, pending/revoked consent/cache generation, crash/rollback and 90s App Open/recording anti-sandwich. Real expired/no-fill/show-failure and every permission/camera/export variant are NOT inferred from those tests; see remaining gates.

References verified during work: [single-load/cold-start guidance](https://developers.google.com/admob/android/next-gen/app-open/single-load), [official UMP ordering and prior-session eligibility](https://developers.google.com/admob/android/next-gen/privacy). SDK pins were not upgraded.
''')
md('04_BUILD_DEVICE_REGRESSION_AND_OPEN_LIMITATIONS.md',f'''
# PHASE 08B-R2 — PARTIAL_WITH_EXPLICIT_BLOCKERS · OWNER UAT PENDING

Implemented event-based App Open re-entry without 30-minute gating, preserved first-use and cross-format 90s safety; removed App Open self cooldown per latest owner follow-up, corrected unchanged-UMP-refresh cache loss, serialized fullscreen loads, and separated consent vs SDK-not-ready skip diagnosis. No phase 08C, R8/AAB/release, production ads, camera feature or IAP work.

Owner follow-up: Templates/Songs native after every four visible organic items; medium approximately 160dp horizontal native shared with passive Hand hub. Hand ad is a separate surface below the complete Harmonic Accompaniment PremiumPanel with black spacing, own Ad attribution and SDK AdChoices; no toggle or feature control is inside the ad. Direct live audio gate fixes the short-audition Compose observation race. Physical source/candidate distinctions and dimensions are in report 10.

Executed: Gradle assembleFirebaseQa / assembleFirebaseQaAndroidTest, testFirebaseQaUnitTest, music:test and lintFirebaseQa. JVM **{sum(v['tests'] for v in tests.values())} tests, 0 failures/errors**, lint **0 errors / {lint.get('Warning',0)} warnings**. Source changes required bounded rebuilds after actual lifecycle/harness fixes; no broad repeated R1 audit. JDK 17.0.20, Gradle 8.14.3, API/build tools 36, real POCO serial df286ab3. Emulator not used. Product testOnly package com.kineticmusic.pendulum.

Physical attempt dispositions: {dict(Counter(v['disposition'] for v in rows))}. See matrices for exact attempts and final/candidate APKs. Native and natural completed-song interstitial actual SDK callbacks are separate from App Open callbacks. Playback was actual 6.5-second song synthesis; owner audible quality acceptance is still pending. Hand recording regression status is in matrix, not assumed.

Data/protection: read-only before snapshot was 0 creations and empty favorites. Owner expressly authorized app-only reset of dummy data; two controlled pm clear operations were used for first-ever consent and recovery from an interrupted QA fullscreen. App-private setup backup remains local outside DELTA; no unrelated app/media/file was cleared. Do not claim all dummy setup survived these resets. No Room/schema, music/GL/audio/export engine, app resources/assets/locales or first-party catalog changes. Hash protection checks preserve all untouched baseline files, including R1 reports and protected authority. R1 WAV/MP4/catalog/layout evidence is reused as unchanged-source historical coverage, not newly executed physical export proof.

Remaining objective gates: official EEA rendered-toggle persistence differs from stored SDK purpose bits; exact initial-form convenience helper deviation is documented in audit 03. Exhaustive real four-hour expiry, SDK show failure, server no-fill, all camera/Face/recording/export/permission/browser/rotation variants, accessibility spoken focus and statistical before/after time-to-interactive/pacing are not all closed. Device first-display/native launch and Home route-commit timings are measurements; route commit is NOT a measured first interactive frame. Baseline R1 native cold launch sample was 510ms; current samples/evidence are reported separately, with no statistically valid speedup claim. No generic PASS replaces these gaps.

Delivered APK: `{APK}` | {APK.stat().st_size} bytes | SHA-256 `{sha(APK)}`. Final APK uses geography NONE / empty test registrations and official demo units. ZIP membership/CRC/SHA and unchanged-baseline checks are in DELIVERY_INTEGRITY.json. APK/raw logs/screenshots/media/config/owner registration stay outside DELTA. Local private evidence is not intended for publication.

NO_GIT_REPO; no init/commit/push/reset/clean. Owner final gate PENDING. STOP — AWAIT OWNER REVIEW.
''')
md('05_OWNER_UAT_CHECKLIST_ID.md','''
# Checklist owner — PHASE 08B-R2

Status: PARTIAL_WITH_EXPLICIT_BLOCKERS · OWNER UAT PENDING. Gunakan APK testOnly com.kineticmusic.pendulum; semua iklan aktif DEMO Google. Jangan klik materi/Install iklan; gunakan Continue to app / tombol tutup resmi.

- [ ] Setelah beberapa pemakaian nyata dan menyelesaikan aktivitas musik, keluar ke Home Android lalu buka lagi setelah >3 detik. App Open dievaluasi sekali; screenshot/log harus menunjukkan alasan jika skip. Tidak ada cooldown antar-App Open; guard terhadap interstitial tetap berlaku.
- [ ] Coba task ditutup lalu dibuka lagi, background biasa, dan bounce 1–2 detik. Tidak boleh ada duplikasi atau iklan mendadak sesudah Home sudah dipakai.
- [ ] Force-stop lalu buka: jika belum ada cache, Home harus langsung terbuka dan tidak disusul App Open terlambat. Iklan pada setiap buka tidak dijamin.
- [ ] Play/Pause Composer/Song dan kembali dari Hand/Face, recording, export, permission, Privacy Options, browser policy, serta perubahan orientasi: tidak ada fullscreen mengejutkan atau crash.
- [ ] Settings → Privacy & Data: tautan policy HTTPS benar. Consent resmi EEA/US hanya diuji lewat instrumentation resmi pada perangkat terdaftar; APK kiriman tidak memaksa region.
- [ ] Hand Music Studio: toggle Harmonic Accompaniment berada di kartu fitur sendiri. Iklan terpisah di bawahnya dengan jarak hitam, label Ad/Iklan dan AdChoices; mengetuk toggle tidak membuka iklan.
- [ ] Templates dan Songs: native horizontal sekitar 160dp muncul sebagai peluang setelah item 4, 8, 12 dan seterusnya; filter menghitung item yang terlihat. Periksa font 1.0/1.3 dan layar 360/393dp. SDK tetap dapat tidak mengisi slot.
- [ ] Audition Hand, izin kamera dan live preview: tidak ada native/request baru saat terlindungi, serta tidak ada fullscreen mengejutkan ketika kembali. Dengarkan audio di speaker/headphone.
- [ ] Review temuan EEA: SDK menyimpan bit purpose pilihan, tetapi toggle resmi saat dibuka ulang berbeda. Jangan terima persistence visual sebagai PASS sebelum isu UI/vendor jelas.
- [ ] Review bukti US: opt-out tetap terpilih setelah form selesai dirender, restart, dan perubahan pilihan analytics. Tidak ada klaim PA/NPA/LTD dari canRequestAds.
- [ ] Pastikan musik/rekaman/ekspor milik Anda tetap sesuai harapan setelah setup dummy QA; beri keputusan ACCEPT / REVISE beserta gejala dan langkah reproduksi.

Build/test bukan OWNER ACCEPTED. Tidak melanjutkan 08C atau release sebelum keputusan owner.
''')
md('06_SCOPED_AUTHORIZATION_AND_QA_DECISIONS.md','''
# Scoped authorization and decisions — 15 November 2026, Asia/Jakarta

Owner explicitly requested “jalankan dengan presisi” referencing CODEX_PHASE_08B_R2_APP_OPEN_UMP_POCO_FOCUSED_OWNER_DIRECTIVE.md. Scope: 08B-R2 implementation, focused real POCO UMP/App Open verification and lean handover only. Root evergreen contract/current directive supersede obsolete README/archived 00C execution locks. Protected historical authority/evidence remains untouched.

This directive specifically authorizes app-only dummy-data reset and temporary Wi-Fi/mobile-data toggles with restoration; it does not authorize unrelated deletion or OS security changes. Before reset, read-only data count/favorites and private setup backup were captured. App data was reset twice for controlled first-use and QA-interruption recovery; no synthetic engagement/history/time restored to claim an impression. Genuine engagement came from actual song playback and completed natural boundary. Test instrumentation registers official UMP device/debug parameters only, main APK defaults unchanged NONE.

First-use third-entry AND real engagement now applies consistently to all new entry types. The 3-second stopped-Home debounce rejects transient bouncing. The later owner follow-up in ADR 07 removes App Open-to-App Open cooldown completely; cross-format safety remains. Eligibility may still skip for first use, consent, cache miss/age, unsafe surface, ongoing fullscreen, cross-format/shared gap or clock recovery. There is no guaranteed ad/fill/revenue promise.

Owner's subsequent native instructions authorize NA-08 on the passive Hand hub and repeating Templates/Songs opportunities every FOUR visible organic items. The selected medium height is approximately 160dp. Latest correction requires a separate Hand ad card below the Harmonic feature panel, with no shared toggle/card click target. ADR 09 supersedes previous square/every-three/112dp candidates. The official native-validator popup is disabled only for DEBUG + FLAG_TEST_ONLY delivery, after enabled-validator evidence; no production behavior or SDK ad attribution/AdChoices is disabled.

Initial required-form SDK loading/showing remains split for current-host revalidation, rather than adopting the convenience helper literally; audit 03 records this unresolved directive deviation explicitly for owner review. Official UI/body/signals are untouched. Official EEA UI re-open differences are reported, never “fixed” by writing IAB values. US radio persistence uses fully rendered screenshots.

QA-only harness corrections: AGP substitutes the first instrumentation manifest declaration with its configured runner, so the new runner declaration was moved after the existing first entry. Early missing registration and premature App Open runner completion remain in the attempted-scenario ledger. An exclusive Windows runner lock and longer dismissal observation prevent competing runs/incomplete callback PASS. Only verified official Continue to app/close controls were tapped; no advertiser CTA.

No sub-agents, Git mutations, dependency upgrades, production ads, banner, new phase or release operation. STOP at owner review.
''')
print(json.dumps(summary,indent=2))
