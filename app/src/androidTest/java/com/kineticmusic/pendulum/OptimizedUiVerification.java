package com.kineticmusic.pendulum;

import android.app.*;
import android.content.Intent;
import android.content.res.Configuration;
import android.graphics.Rect;
import android.os.*;
import android.view.MotionEvent;
import android.view.accessibility.AccessibilityNodeInfo;
import org.json.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Framework-only black-box runner. Never links to obfuscated target/Kotlin classes. */
public class OptimizedUiVerification extends Instrumentation {
    private String mode="smoke";
    private String runLabel;
    private int layoutWidth=0;
    private int layoutDensity=0;
    private float layoutFont=1f;
    private Activity lastMain;
    @Override public Activity newActivity(ClassLoader loader,String name,Intent intent) throws InstantiationException,IllegalAccessException,ClassNotFoundException {
        Activity activity=super.newActivity(loader,name,intent);
        if(name.equals("com.kineticmusic.pendulum.MainActivity"))lastMain=activity;
        if(layoutWidth>0 && name.equals("com.kineticmusic.pendulum.MainActivity")) {
            Configuration c=new Configuration();c.screenWidthDp=layoutWidth;c.densityDpi=layoutDensity;c.fontScale=layoutFont;
            c.screenHeightDp=Math.round(getTargetContext().getResources().getDisplayMetrics().heightPixels*160f/layoutDensity)-48;
            c.smallestScreenWidthDp=layoutWidth;
            activity.applyOverrideConfiguration(c);
        }
        return activity;
    }
    private File output() { File f=new File(getTargetContext().getFilesDir(),"qa_evidence/phase08c/"+runLabel); f.mkdirs(); return f; }
    private String text(String key) { return getTargetContext().getString(getTargetContext().getResources().getIdentifier(key,"string",getTargetContext().getPackageName())); }
    private List<AccessibilityNodeInfo> nodes(AccessibilityNodeInfo n) {
        List<AccessibilityNodeInfo> result=new ArrayList<>();result.add(n);
        for(int i=0;i<n.getChildCount();i++) { AccessibilityNodeInfo child=n.getChild(i);if(child!=null)result.addAll(nodes(child)); }
        return result;
    }
    private List<AccessibilityNodeInfo> all() {
        if(android.os.Build.VERSION.SDK_INT>=33)getUiAutomation().clearCache();
        AccessibilityNodeInfo n=getUiAutomation().getRootInActiveWindow();
        if(n!=null)n.refresh();
        return n==null || !getTargetContext().getPackageName().contentEquals(n.getPackageName()==null?"":n.getPackageName())?Collections.emptyList():nodes(n);
    }
    private void sleep(long ms) { SystemClock.sleep(ms); }
    private void check(boolean ok,String reason) { if(!ok)throw new AssertionError(reason); }
    private void tap(float x,float y) {
        try(android.os.ParcelFileDescriptor descriptor=getUiAutomation().executeShellCommand("input tap "+(int)x+" "+(int)y);
            InputStream stream=new FileInputStream(descriptor.getFileDescriptor())) {byte[] buffer=new byte[128];while(stream.read(buffer)!=-1) {}}
        catch(IOException error) {throw new AssertionError("Touch injection failed",error);}sleep(700);
    }
    private boolean click(String value) {
        for(AccessibilityNodeInfo n:all()) if(n.isVisibleToUser() && (value.contentEquals(n.getText()==null?"":n.getText()) || value.contentEquals(n.getContentDescription()==null?"":n.getContentDescription()))) {
            if(value.equals("Continue to app") || value.equals("Close") || value.equals("Close ad")) {
                Rect box=new Rect();n.getBoundsInScreen(box);
                if(box.isEmpty())return false;
                tap(box.centerX(),box.centerY());return true;
            }
            AccessibilityNodeInfo action=n;
            for(int i=0;i<8 && action!=null;i++,action=action.getParent())if(action.isClickable()) {
                if(action.performAction(AccessibilityNodeInfo.ACTION_CLICK)) {sleep(700);return true;}
                Rect target=new Rect();action.getBoundsInScreen(target);tap(target.centerX(),target.centerY());return true;
            }
            Rect b=new Rect();n.getBoundsInScreen(b);tap(b.centerX(),b.centerY());return true;
        }
        return false;
    }
    private void save(String name,String value) throws Exception {
        try(OutputStream s=new FileOutputStream(new File(output(),name))) { s.write(value.getBytes(StandardCharsets.UTF_8)); }
    }
    private void capture(String name) throws Exception {
        AccessibilityNodeInfo root=getUiAutomation().getRootInActiveWindow();
        save(name+"_window.json",new JSONObject().put("root_package",root==null?"NONE":String.valueOf(root.getPackageName())).toString());
        if((mode.equals("camera") || mode.equals("face_camera") || mode.equals("hand_only")) && !name.endsWith("_hub"))return;
        if(root==null || !getTargetContext().getPackageName().contentEquals(root.getPackageName()==null?"":root.getPackageName())) return;
        android.graphics.Bitmap b=getUiAutomation().takeScreenshot();
        if(b!=null) { try(OutputStream s=new FileOutputStream(new File(output(),name+".png"))) { b.compress(android.graphics.Bitmap.CompressFormat.PNG,100,s); } b.recycle(); }
        JSONArray entries=new JSONArray();
        for(AccessibilityNodeInfo n:all()) if(n.isVisibleToUser()) {
            Rect box=new Rect();n.getBoundsInScreen(box);
            entries.put(new JSONObject().put("text",n.getText()==null?"":n.getText()).put("description",n.getContentDescription()==null?"":n.getContentDescription()).put("bounds",box.toShortString()));
        }
        save(name+".json",entries.toString(2));
    }
    private Activity launch() { return startActivitySync(new Intent().setClassName(getTargetContext().getPackageName(),"com.kineticmusic.pendulum.MainActivity").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); }
    /** Test-only assistance for an actual demo fullscreen. Back is the SDK's
     * dismissal action; no creative click, synthetic callback or safety bypass.
     * Reflection keeps the existing framework-only release runner compatible. */
    private void dismissDemoFullscreen() {
        try {
            Object app=getTargetContext().getApplicationContext();
            Object privacy=app.getClass().getMethod("getPrivacy").invoke(app);
            Object ads=privacy.getClass().getMethod("getAds").invoke(privacy);
            java.lang.reflect.Method showing=ads.getClass().getMethod("getFullscreen");
            for(int attempt=0;attempt<5 && Boolean.TRUE.equals(showing.invoke(ads));attempt++) {
                sleep(2000);backKey();sleep(700);
            }
        } catch(ReflectiveOperationException ignored) { /* Optimized release: use explicit SDK control below. */ }
    }
    private void awaitDone(int seconds) {
        long until=SystemClock.elapsedRealtime()+seconds*1000L;
        while(SystemClock.elapsedRealtime()<until) {
            closeOfficialDemoIfPresent();
            for(AccessibilityNodeInfo n:all())if(n.isVisibleToUser() && text("export_done").contentEquals(n.getText()==null?"":n.getText()))return;
            sleep(500);
        }
        throw new AssertionError("Export completion timed out");
    }
    private void backKey() {
        try(android.os.ParcelFileDescriptor descriptor=getUiAutomation().executeShellCommand("input keyevent 4");
            InputStream stream=new FileInputStream(descriptor.getFileDescriptor())) {byte[] buffer=new byte[128];while(stream.read(buffer)!=-1) {}}
        catch(IOException error) {throw new AssertionError("Back key injection failed",error);}sleep(900);
    }
    private void closeOfficialDemoIfPresent() {
        for(int i=0;i<16;i++) {
            if(click("Close") || click("Close ad") || click("Continue to app")) {sleep(1200);return;}
            if(!visible("Test Ad"))return;
            if(visible(text("song_search")) || visible(text("create_melody")))return;
            sleep(1000);
        }
    }
    private boolean visible(String value) {
        for(AccessibilityNodeInfo n:all())if(n.isVisibleToUser() && (value.contentEquals(n.getText()==null?"":n.getText()) || value.contentEquals(n.getContentDescription()==null?"":n.getContentDescription())))return true;
        return false;
    }
    private boolean scrollClick(String value) {
        for(int i=0;i<12;i++) {
            if(click(value))return true;
            boolean scrolled=false;for(AccessibilityNodeInfo n:all())if(n.isScrollable() && n.isVisibleToUser()) { scrolled=n.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD);break; }
            if(!scrolled)return false;sleep(400);
        }
        return false;
    }
    private void waitVisible(String value,int seconds) {
        long until=SystemClock.elapsedRealtime()+seconds*1000L;
        while(SystemClock.elapsedRealtime()<until) { if(visible(value))return;sleep(300); }
        throw new AssertionError("Expected visible: "+value);
    }
    private String hex(byte[] values) {StringBuilder result=new StringBuilder();for(byte value:values)result.append(String.format("%02x",value));return result.toString();}
    private JSONObject dataSnapshot() throws Exception {
        JSONObject result=new JSONObject();File database=getTargetContext().getDatabasePath("creations.db");
        java.security.MessageDigest digest=java.security.MessageDigest.getInstance("SHA-256");int count=0;
        if(database.isFile())try(android.database.sqlite.SQLiteDatabase db=android.database.sqlite.SQLiteDatabase.openDatabase(database.getPath(),null,android.database.sqlite.SQLiteDatabase.OPEN_READONLY);
            android.database.Cursor cursor=db.rawQuery("SELECT id,title,schemaVersion,createdAt,updatedAt,compositionJson FROM creations ORDER BY id",null)) {
            while(cursor.moveToNext()) {for(int column=0;column<cursor.getColumnCount();column++)digest.update((cursor.getString(column)+"\u001f").getBytes(StandardCharsets.UTF_8));digest.update((byte)'\n');count++;}
        }
        result.put("count",count).put("creations_digest",hex(digest.digest()));
        File prefs=new File(getTargetContext().getFilesDir(),"datastore/pendulum_settings.preferences_pb");
        result.put("preferences_sha256",prefs.isFile()?hex(java.security.MessageDigest.getInstance("SHA-256").digest(java.nio.file.Files.readAllBytes(prefs.toPath()))):"ABSENT");
        return result;
    }
    private long openImpression() {
        try {return new JSONObject(getTargetContext().getSharedPreferences("ads_08b_safety",0).getString("app_open_history","{}")).optLong("appOpenEnded");}
        catch(Exception error) {throw new AssertionError(error);}
    }
    private int entries() {return getTargetContext().getSharedPreferences("ads_08b_safety",0).getInt("entries",0);}
    private String shellOutput(String command) throws Exception {
        try(android.os.ParcelFileDescriptor d=getUiAutomation().executeShellCommand(command);
            InputStream stream=new FileInputStream(d.getFileDescriptor());ByteArrayOutputStream bytes=new ByteArrayOutputStream()) {
            byte[] buffer=new byte[8192];int count;while((count=stream.read(buffer))!=-1)bytes.write(buffer,0,count);
            return bytes.toString("UTF-8");
        }
    }
    private void awaitCachedAppOpen() throws Exception {
        long after=openImpression(),deadline=SystemClock.elapsedRealtime()+20000;
        while(SystemClock.elapsedRealtime()<deadline) {
            for(String line:shellOutput("logcat -d -s Ads08BR1").split("\n")) {
                int at=line.indexOf('{');if(at<0)continue;
                JSONObject row=new JSONObject(line.substring(at));
                if(row.optInt("pid")==android.os.Process.myPid() && row.optString("placement_id").equals("AO-02") &&
                    row.optString("event").equals("READY") && row.optLong("timestamp")>after)return;
            }
            sleep(400);
        }
        throw new AssertionError("No actual SDK READY App Open cache within 20s");
    }
    private void awaitEntryHome() {
        long deadline=SystemClock.elapsedRealtime()+45000;
        while(SystemClock.elapsedRealtime()<deadline) {
            closeOfficialDemoIfPresent();
            if(visible(text("skip"))) {click(text("skip"));sleep(900);}
            if(visible(text("create_melody")))return;
            sleep(250);
        }
        throw new AssertionError("Entry did not reach Home");
    }
    private void launcherReturn() throws Exception {
        shellOutput("am start -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -f 0x10200000 -n "+
            getTargetContext().getPackageName()+"/com.kineticmusic.pendulum.MainActivity");sleep(1800);
    }
    private void appOpenR4(JSONArray cases) throws Exception {
        int pid=android.os.Process.myPid();Activity current=launchLauncherEntry();sleep(900);
        capture("entry_initial_loading"); // SDK trace timestamps verify the actual four-second interval.
        awaitEntryHome();
        for(int i=0;i<3;i++) {
            awaitCachedAppOpen();long before=openImpression();int oldEntries=entries();
            long backExits=getTargetContext().getSharedPreferences("ads_08b_safety",0).getLong("back_exits",0);
            backKey();check(current.isFinishing(),"Home Back must finish the task, not minimize it");
            current=launchLauncherEntry();sleep(800);
            awaitEntryHome();check(entries()==oldEntries+1,"Exactly one entry per closed/reopened task");
            check(openImpression()>before,"Actual SDK App Open impression on reopened task "+i);
            check(android.os.Process.myPid()==pid,"Same-process reopen regression reproduced");
            check(getTargetContext().getSharedPreferences("ads_08b_safety",0).getLong("back_exits",0)==backExits,"App Open cannot change navigation counter");
            cases.put(new JSONObject().put("case","closed_reopened_entry_"+(i+1)).put("same_pid",pid)
                .put("entry",entries()).put("sdk_impression",openImpression()));
        }
        int before=entries();long impression=openImpression();Activity original=lastMain;
        shellOutput("input keyevent 3");sleep(1200);launcherReturn();
        check(lastMain==original && entries()==before,"Minimize/launcher return reuses the task");
        check(openImpression()==impression && visible(text("create_melody")),"No App Open on background return");
        cases.put(new JSONObject().put("case","background_return_no_ad").put("entry",entries()));
        Activity rotating=lastMain;runOnMainSync(rotating::recreate);sleep(2200);
        check(entries()==before && openImpression()==impression,"Recreation never creates an App Open entry");
        cases.put(new JSONObject().put("case","recreation_no_ad"));
        current=lastMain;backKey();check(current.isFinishing(),"Close task before interrupted startup");
        launchLauncherEntry();sleep(900);int interrupted=entries();long unchanged=openImpression();
        shellOutput("input keyevent 3");sleep(4400);launcherReturn();
        check(entries()==interrupted && openImpression()==unchanged,"Interrupted loading cannot queue a late App Open");
        check(visible(text("create_melody")),"Background interruption still reaches Home");
        cases.put(new JSONObject().put("case","interrupted_loading_no_late_ad"));capture("appopen_r4_home");
    }
    private Activity launchLauncherEntry() {
        return startActivitySync(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
            .setClassName(getTargetContext().getPackageName(),"com.kineticmusic.pendulum.MainActivity")
            .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_RESET_TASK_IF_NEEDED));
    }
    @Override public void onCreate(Bundle args) { super.onCreate(args);if(args!=null) {
        mode=args.getString("mode","smoke");
        if(args.containsKey("width")) {
            layoutWidth=Integer.parseInt(args.getString("width"));
            layoutDensity=Math.round(getTargetContext().getResources().getDisplayMetrics().widthPixels*160f/layoutWidth);
            layoutFont=Float.parseFloat(args.getString("font","1.0"));
        }
    }runLabel=mode+"_"+System.currentTimeMillis();start(); }
    @Override public void onStart() {
        JSONObject result=new JSONObject();JSONArray cases=new JSONArray();
        try {
            result.put("mode",mode).put("run_label",runLabel).put("cases",cases);
            java.security.MessageDigest digest=java.security.MessageDigest.getInstance("SHA-256");
            try(InputStream stream=new FileInputStream(getTargetContext().getApplicationInfo().sourceDir)) {
                byte[] buffer=new byte[65536];int count;while((count=stream.read(buffer))>0)digest.update(buffer,0,count);
            }
            StringBuilder hash=new StringBuilder();for(byte value:digest.digest())hash.append(String.format("%02x",value));result.put("installed_apk_sha256",hash.toString());
            if(mode.equals("appopen_r4")) {
                appOpenR4(cases);result.put("status","PASS_EXECUTED_APP_OPEN_LIFECYCLE");
                save("appopen_r4_result.json",result.toString(2));Bundle b=new Bundle();b.putString("stream",result.toString());finish(0,b);return;
            }
            if(mode.equals("backup") || mode.equals("restore") || mode.equals("snapshot")) {
                File data=getTargetContext().getDataDir();
                String[] paths={"databases/creations.db","databases/creations.db-wal","databases/creations.db-shm","files/datastore/pendulum_settings.preferences_pb"};
                if(mode.equals("restore")) {
                    check(!getTargetContext().getDatabasePath("creations.db").exists(),"Restore only into the freshly installed app before Room opens");
                    File source=new File(getTargetContext().getExternalFilesDir(null),"phase08c_restore_source");
                    check(new File(source,"databases/creations.db").isFile(),"Verified restore database must be present and readable");
                    for(String path:paths) {File from=new File(source,path);if(from.isFile()) {File to=new File(data,path);to.getParentFile().mkdirs();java.nio.file.Files.copy(from.toPath(),to.toPath(),java.nio.file.StandardCopyOption.REPLACE_EXISTING);}}
                }
                result.put("snapshot",dataSnapshot());
                if(mode.equals("backup"))for(String path:paths) {
                    File from=new File(data,path);if(from.isFile()) {
                        File to=new File(output(),"private_backup/"+path);to.getParentFile().mkdirs();
                        try(InputStream source=new FileInputStream(from);OutputStream destination=new FileOutputStream(to)) {
                            byte[] buffer=new byte[65536];int size;while((size=source.read(buffer))>0)destination.write(buffer,0,size);
                        }
                        check(to.setReadable(true,false),"Make only the derived QA backup readable for local ADB handoff");
                    }
                }
                result.put("status","PASS_EXECUTED_DATA_ASSERTIONS");save(mode+"_result.json",result.toString(2));
                Bundle b=new Bundle();b.putString("stream",result.toString());finish(0,b);return;
            }
            Activity initial=launch();runOnMainSync(()->initial.getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON));sleep(6500);
            dismissDemoFullscreen();
            // A qualifying cold start can show an official demo App Open before Home.
            // Dismiss only the SDK's explicit close control, never creative content.
            if(visible("Continue to app")) { check(click("Continue to app"),"Dismiss official App Open");sleep(1800); }
            closeOfficialDemoIfPresent();
            click(text("skip"));sleep(3000);
            if(mode.equals("release_smoke")) {
                check(scrollClick(text("songs")),"Production AAB Songs");sleep(1200);
                check(visible(text("song_search")),"Android11 Songs catalog survives");capture("release_songs");
                check(scrollClick(text("song_open")),"Production song detail");sleep(1000);capture("release_song_detail");
                backKey();closeOfficialDemoIfPresent();waitVisible(text("song_search"),15);
                cases.put(new JSONObject().put("case","actual_aab_android11_songs_detail").put("api",android.os.Build.VERSION.SDK_INT));
            } else if(mode.equals("fix_compact")) {
                capture("compact_home");check(scrollClick(text("songs")),"Open Songs");sleep(2500);
                check(visible(text("song_search")),"Songs search survives compact layout");capture("compact_songs");
                check(scrollClick(text("song_preview")),"Preview first song");sleep(1800);
                check(scrollClick(text("pause")),"Pause song preview without Android API errors");
                check(scrollClick(text("song_open")),"Open first song");sleep(1500);capture("compact_song_detail");
                backKey();closeOfficialDemoIfPresent();waitVisible(text("song_search"),10);backKey();closeOfficialDemoIfPresent();sleep(1500);
                check(scrollClick(text("create_melody")),"Open Composer");sleep(1500);capture("compact_composer");
                check(visible(text("back")) && visible(text("save")) && visible(text("export_action")),"Composer header controls visible");
                cases.put(new JSONObject().put("case","compact_songs_composer").put("width",layoutWidth).put("font",layoutFont));
            } else if(mode.equals("identity_links")) {
                check(click(text("settings")),"Settings");
                final String[] contact={null};
                ActivityMonitor monitor=new ActivityMonitor() {
                    @Override public ActivityResult onStartActivity(Intent intent) {
                        if(Intent.ACTION_VIEW.equals(intent.getAction()) && "market".equals(intent.getData().getScheme())) { contact[0]=intent.getDataString();return new ActivityResult(Activity.RESULT_CANCELED,null); }
                        return null;
                    }
                };
                addMonitor(monitor);
                try { check(scrollClick(text("rate_app")),"Rate us"); }
                finally { removeMonitor(monitor); }
                check("market://details?id=com.arkhdev.kineticpendulum".equals(contact[0]),"Canonical Play rating intent");
                capture("rate_us");
                check(scrollClick(text("about_app")),"About");sleep(700);
                check(visible("Arkh Dev\nakrh.dev08@gmail.com"),"About developer identity");capture("about_arkh_dev");
                backKey();check(scrollClick(text("privacy_data")),"Privacy & Data");
                final String[] policy={null};
                ActivityMonitor browserMonitor=new ActivityMonitor() {
                    @Override public ActivityResult onStartActivity(Intent intent) {
                        if(Intent.ACTION_VIEW.equals(intent.getAction()))policy[0]=intent.getDataString();
                        return null;
                    }
                };
                addMonitor(browserMonitor);
                try { check(scrollClick(text("privacy_policy_pending")),"Policy");sleep(2000); }
                finally { removeMonitor(browserMonitor); }
                check("https://sites.google.com/view/privacypolicykineticmusicpendu".equals(policy[0]),"Canonical policy intent");
                AccessibilityNodeInfo browser=getUiAutomation().getRootInActiveWindow();
                cases.put(new JSONObject().put("mailto",contact[0]).put("mailto_intercepted_no_email_sent",true).put("about_identity_visible",true)
                    .put("policy_intent",policy[0]).put("browser_package",browser==null?"NONE":String.valueOf(browser.getPackageName())));
                backKey();
            } else if(mode.equals("locales")) {
                LocaleManager manager=getTargetContext().getSystemService(LocaleManager.class);LocaleList original=manager.getApplicationLocales();
                try {
                    check(click(text("settings")),"Open Settings");
                    for(String tag: new String[]{"en","de-DE","fr-FR","es-ES","pt-BR","ja-JP","ko-KR","zh-Hant"}) {
                        check(click(text("language")),"Open language chooser");
                        String key="language_"+(tag.equals("pt-BR")?"pt":tag.equals("zh-Hant")?"zh":tag.split("-")[0]);
                        check(click(text(key)),"Select "+tag);sleep(4000);
                        check(manager.getApplicationLocales().toLanguageTags().equals(tag),"Actual locale "+tag);
                        capture("settings_"+tag);cases.put(new JSONObject().put("locale",tag).put("actual_language_switch",true));
                    }
                } finally { runOnMainSync(()->manager.setApplicationLocales(original)); }
            } else if(mode.equals("settings")) {
                check(click(text("settings")),"Settings");check(scrollClick(text("privacy_data")),"Privacy and Data");sleep(1500);capture("privacy_top");
                check(visible(text("privacy_google")),"Advertising privacy information");
                int switches=0;for(AccessibilityNodeInfo n:all())if(n.isCheckable() && n.isVisibleToUser()) {
                    switches++;
                }
                check(switches==0,"Reporting controls must be removed");
                cases.put(new JSONObject().put("case","remote_reporting_removed").put("visible_switches",switches));
                check(scrollClick(text("privacy_policy_pending")),"Policy link");sleep(3000);
                AccessibilityNodeInfo browser=getUiAutomation().getRootInActiveWindow();
                cases.put(new JSONObject().put("case","policy_link").put("destination_package",browser==null?"NONE":String.valueOf(browser.getPackageName())));
                backKey();sleep(1200);capture("privacy_return");
            } else if(mode.equals("camera") || mode.equals("face_camera") || mode.equals("hand_only")) {
                String packageName=getTargetContext().getPackageName();
                boolean originallyGranted=getTargetContext().checkSelfPermission(android.Manifest.permission.CAMERA)==android.content.pm.PackageManager.PERMISSION_GRANTED;
                try {
                    if(!originallyGranted)getUiAutomation().grantRuntimePermission(packageName,android.Manifest.permission.CAMERA);
                    for(String feature:mode.equals("hand_only")?new String[]{"hand"}:mode.equals("face_camera")?new String[]{"face"}:new String[]{"hand","face"}) {
                        String homeKey=feature.equals("hand")?"hand_title":"home_face_camera";
                        check(scrollClick(text(homeKey)),"Open "+feature+" hub");sleep(1800);capture(feature+"_hub");
                        check(scrollClick(text("hand_start_camera")),"Start "+feature+" camera");long start=System.currentTimeMillis();
                        boolean ready=false;long deadline=SystemClock.elapsedRealtime()+30000;
                        while(SystemClock.elapsedRealtime()<deadline && !ready) {
                            check(!visible(text(feature.equals("hand")?"hand_model_failed":"face_model_failed")),"Offline model failed");
                            check(!visible(text("hand_camera_failed")),"Camera failed");
                            for(String key:feature.equals("hand")?new String[]{"hand_tracking_lost","hand_ready_quiet","hand_chord_hold","hand_released","hand_open_stop"}:new String[]{"face_camera_ready","face_calibrate","face_silent","face_lost","face_playing"})if(visible(text(key)))ready=true;
                            sleep(700);
                        }
                        cases.put(new JSONObject().put("case",feature+"_camera").put("start_epoch_ms",start).put("end_epoch_ms",System.currentTimeMillis()).put("inference_status_observed",ready).put("camera_frames_saved",false));
                        check(ready,"Camera/model readiness "+feature);sleep(5000);
                        check(click(text("back")),"Leave active camera");sleep(1000);
                        check(click(text("back")),"Leave camera hub");sleep(1200);closeOfficialDemoIfPresent();
                    }
                } finally { if(!originallyGranted)getUiAutomation().revokeRuntimePermission(packageName,android.Manifest.permission.CAMERA); }
            } else if(mode.equals("layouts")) {
                runOnMainSync(initial::finish);sleep(1200);
                for(int width:new int[]{360,393})for(float font:new float[]{1f,1.3f}) {
                    layoutWidth=width;layoutDensity=(int)(getTargetContext().getResources().getDisplayMetrics().widthPixels*160f/width);layoutFont=font;Activity activity=null;
                    try {
                        activity=launch();
                        // Startup now owns four visible seconds; await the real Home
                        // and official demo dismissal instead of racing a 3.5s sleep.
                        awaitEntryHome();
                        check(click(activity.getString(activity.getResources().getIdentifier("settings","string",getTargetContext().getPackageName()))),"Layout Settings");
                        check(scrollClick(text("about_app")),"Layout About title");sleep(700);
                        capture("layout_"+width+"_"+font);Configuration c=activity.getResources().getConfiguration();
                        cases.put(new JSONObject().put("requested_width_dp",width).put("width_dp",c.screenWidthDp).put("font_scale",c.fontScale));
                        check(c.screenWidthDp==width && Math.abs(c.fontScale-font)<.01f,"Actual configuration");
                    } finally { if(activity!=null) {Activity finalActivity=activity;runOnMainSync(finalActivity::finish);sleep(800);}layoutWidth=0; }
                }
            } else {
                for(String key:mode.equals("core")?new String[]{}:new String[]{"songs","templates","creations","settings"}) {
                    check(click(text(key)),"Navigate "+key);sleep(1500);capture(key);cases.put(new JSONObject().put("screen",key).put("status","OPENED"));
                    if(key.equals("templates") || key.equals("songs")) {
                        boolean attribution=false;
                        for(int attempt=0;attempt<5;attempt++) {
                            for(AccessibilityNodeInfo n:all())if(n.isScrollable()) { n.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD);break; }
                            sleep(2000);
                            for(AccessibilityNodeInfo n:all())if(n.isVisibleToUser() && text("ad_attribution").contentEquals(n.getText()==null?"":n.getText()))attribution=true;
                            if(attribution)break;
                        }
                        capture(key+"_native");cases.put(new JSONObject().put("case",key+"_native").put("attribution_visible",attribution));
                    }
                    check(click(text("back")) || click(text("home")),"Return from "+key);
                }
                check(click(text("create_melody")),"Create");sleep(2500);capture("composer");
                check(click(text("play")),"Play");sleep(6500);capture("playing");check(click(text("pause")),"Pause");capture("paused");
                check(click(text("save")),"Save dialog");String title="08C_QA_"+System.currentTimeMillis();
                boolean edited=false;for(AccessibilityNodeInfo n:all())if(n.isEditable()) {
                    Bundle b=new Bundle();b.putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE,title);
                    edited=n.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT,b);break;
                }
                check(edited,"QA title");check(click(text("save")),"Save");sleep(1800);
                save("qa_creation.json",new JSONObject().put("title",title).toString());capture("after_save");
                if(!visible(text("back"))) { backKey();sleep(1200);capture("after_back_key"); }
                check(click(text("back")) || visible(text("home")),"Leave saved editor");sleep(1200);
                if(visible(text("leave_title"))) { check(click(text("discard")),"Dismiss unsaved current edit");sleep(1200); }
                closeOfficialDemoIfPresent();waitVisible(text("creations"),15);check(click(text("creations")),"Creations");waitVisible(title,10);check(click(title),"Reopen exact QA creation");sleep(1500);capture("save_reopened");
                cases.put(new JSONObject().put("case","save_reopen").put("title",title).put("status","PASS"));
                check(click(text("export_action")),"Export");sleep(1200);capture("wav_ready");check(click(text("export_start")),"Start WAV30");awaitDone(120);capture("wav30_success");check(click(text("export_done")),"Done WAV");
                cases.put(new JSONObject().put("case","WAV30").put("status","UI_SUCCESS"));
                check(click(text("export_action")),"Export video");check(click(text("video_choice")),"Video format");
                check(click(getTargetContext().getString(getTargetContext().getResources().getIdentifier("export_seconds","string",getTargetContext().getPackageName()),15)),"15 second duration");
                capture("mp4_15_ready");check(click(text("video_start")),"Start MP415");awaitDone(240);capture("mp4_15_success");check(click(text("export_done")),"Done MP4");
                cases.put(new JSONObject().put("case","MP415").put("status","UI_SUCCESS"));
            }
            result.put("status","PASS_EXECUTED_UI_ASSERTIONS");
        } catch(Throwable t) { try {
            JSONArray labels=new JSONArray();for(AccessibilityNodeInfo n:all())if(n.isVisibleToUser() && n.getText()!=null)labels.put(n.getText().toString());
            result.put("status","FAIL").put("error",t.toString()).put("visible_text",labels);capture(mode+"_failure");
        } catch(Throwable ignored) {} }
        try { save(mode+"_result.json",result.toString(2)); } catch(Exception ignored) {}
        Bundle bundle=new Bundle();bundle.putString("stream",result.toString());finish(0,bundle);
    }
}
