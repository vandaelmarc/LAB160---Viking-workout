package be.lab160.workout;

import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageInfo;
import android.content.pm.PackageInstaller;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import org.json.JSONArray;
import org.json.JSONObject;

/**
 * Houdt de app zelf bij: zoekt de nieuwste release op GitHub, haalt ze op en installeert ze.
 * Android aanvaardt enkel een APK die met dezelfde sleutel ondertekend is als deze app.
 */
class Updater {
    interface Listener {
        /** ready: klaar om te installeren, fail: installeren mislukt of geweigerd */
        void update(String state, String version);
    }

    private static final String LATEST = "https://api.github.com/repos/vandaelmarc/LAB160---Viking-workout/releases/latest";
    private static final String DOWNLOAD = "https://github.com/vandaelmarc/LAB160---Viking-workout/releases/download/";
    private static final String TAG = "apk-v";
    private static final long EVERY_MS = 6 * 3600 * 1000L, MAX_BYTES = 60L << 20;
    private static Updater now;

    private final Context ctx;
    private final Listener out;
    private final Handler main = new Handler(Looper.getMainLooper());
    private long checked;
    private boolean busy, quiet;
    private File apk;
    private String version;

    Updater(Context c, Listener l) {
        ctx = c.getApplicationContext();
        out = l;
        now = this;
    }

    /** De versie die klaarstaat, of null. */
    String ready() {
        return apk == null ? null : version;
    }

    /** Hoogstens om de zes uur. Zonder internet gebeurt er gewoon niets. */
    void check() {
        if (busy || apk != null || checked != 0 && System.currentTimeMillis() - checked < EVERY_MS) return;
        busy = true;
        checked = System.currentTimeMillis();
        new Thread(new Runnable() {
            public void run() {
                String v = null;
                File f = null;
                try {
                    PackageInfo me = ctx.getPackageManager().getPackageInfo(ctx.getPackageName(), 0);
                    JSONObject r = new JSONObject(text(LATEST));
                    String tag = r.getString("tag_name");
                    if (tag.startsWith(TAG) && newer(tag.substring(TAG.length()), me.versionName)) {
                        f = fetch(r.getJSONArray("assets"), me);
                        v = tag.substring(TAG.length());
                    }
                } catch (Exception e) {
                    Log.i("LAB160TV", "update zoeken: " + e);
                    f = null;
                }
                final File file = f;
                final String ver = v;
                main.post(new Runnable() {
                    public void run() {
                        busy = false;
                        if (file == null) return;
                        apk = file;
                        version = ver;
                        Log.i("LAB160TV", "update klaar " + ver);
                        out.update("ready", ver);
                    }
                });
            }
        }).start();
    }

    /** 1.10 is nieuwer dan 1.9. */
    static boolean newer(String a, String b) {
        String[] x = a.split("\\."), y = b.split("\\.");
        for (int i = 0; i < Math.max(x.length, y.length); i++) {
            int p = i < x.length ? Integer.parseInt(x[i]) : 0, q = i < y.length ? Integer.parseInt(y[i]) : 0;
            if (p != q) return p > q;
        }
        return false;
    }

    private static HttpURLConnection open(String url) throws IOException {
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        c.setConnectTimeout(15000);
        c.setReadTimeout(30000);
        c.setRequestProperty("User-Agent", "LAB160-Workout");
        if (c.getResponseCode() != 200) throw new IOException("antwoord " + c.getResponseCode());
        return c;
    }

    private static void copy(InputStream in, OutputStream to) throws IOException {
        byte[] b = new byte[16384];
        long n = 0;
        for (int r; (r = in.read(b)) > 0;) {
            if ((n += r) > MAX_BYTES) throw new IOException("bestand te groot");
            to.write(b, 0, r);
        }
    }

    private static String text(String url) throws IOException {
        HttpURLConnection c = open(url);
        try {
            ByteArrayOutputStream o = new ByteArrayOutputStream();
            copy(c.getInputStream(), o);
            return o.toString("UTF-8");
        } finally {
            c.disconnect();
        }
    }

    private File fetch(JSONArray assets, PackageInfo me) throws Exception {
        for (int i = 0; i < assets.length(); i++) {
            String url = assets.getJSONObject(i).getString("browser_download_url");
            if (!url.startsWith(DOWNLOAD) || !url.endsWith(".apk")) continue;
            File f = new File(ctx.getCacheDir(), "update.apk");
            HttpURLConnection c = open(url);
            try {
                FileOutputStream o = new FileOutputStream(f);
                try {
                    copy(c.getInputStream(), o);
                } finally {
                    o.close();
                }
            } finally {
                c.disconnect();
            }
            PackageInfo p = ctx.getPackageManager().getPackageArchiveInfo(f.getPath(), 0);
            if (p != null && p.packageName.equals(me.packageName) && p.versionCode > me.versionCode) return f;
            throw new IOException("geen bruikbare update");
        }
        return null;
    }

    /** silent: op de achtergrond, enkel als Android dat zonder vraag toelaat (vanaf Android 12). */
    void install(boolean silent) {
        if (apk == null || busy || silent && Build.VERSION.SDK_INT < 31) return;
        busy = true;
        quiet = silent;
        new Thread(new Runnable() {
            public void run() {
                PackageInstaller pi = ctx.getPackageManager().getPackageInstaller();
                PackageInstaller.Session s = null;
                try {
                    PackageInstaller.SessionParams p =
                        new PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL);
                    p.setAppPackageName(ctx.getPackageName());
                    if (Build.VERSION.SDK_INT >= 31) { // setRequireUserAction(USER_ACTION_NOT_REQUIRED)
                        PackageInstaller.SessionParams.class.getMethod("setRequireUserAction", int.class).invoke(p, 2);
                    }
                    int id = pi.createSession(p);
                    s = pi.openSession(id);
                    FileInputStream in = new FileInputStream(apk);
                    OutputStream o = s.openWrite("app", 0, apk.length());
                    try {
                        copy(in, o);
                        s.fsync(o);
                    } finally {
                        o.close();
                        in.close();
                    }
                    // FLAG_MUTABLE (vanaf Android 12): het systeem vult het resultaat in.
                    int flags = PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 31 ? 1 << 25 : 0);
                    s.commit(PendingIntent.getBroadcast(ctx, id, new Intent(ctx, Result.class), flags).getIntentSender());
                } catch (Exception e) {
                    Log.i("LAB160TV", "update installeren: " + e);
                    if (s != null) s.abandon();
                    main.post(new Runnable() {
                        public void run() {
                            done(false);
                        }
                    });
                } finally {
                    if (s != null) s.close();
                }
            }
        }).start();
    }

    private void done(boolean ok) {
        busy = false;
        if (!ok && !quiet) out.update("fail", version);
    }

    /** Antwoord van Android. Lukt de installatie, dan is deze app al vervangen en komt hier niets meer binnen. */
    public static class Result extends BroadcastReceiver {
        @Override
        public void onReceive(Context c, Intent i) {
            int st = i.getIntExtra(PackageInstaller.EXTRA_STATUS, PackageInstaller.STATUS_FAILURE);
            Log.i("LAB160TV", "update status " + st + " " + i.getStringExtra(PackageInstaller.EXTRA_STATUS_MESSAGE));
            Updater u = now;
            if (st != PackageInstaller.STATUS_PENDING_USER_ACTION) {
                if (u != null) u.done(st == PackageInstaller.STATUS_SUCCESS);
                return;
            }
            Intent ask = i.getParcelableExtra(Intent.EXTRA_INTENT);
            if (u == null || u.quiet || ask == null) { // niet storen: de knop in de app blijft staan
                try {
                    c.getPackageManager().getPackageInstaller()
                        .abandonSession(i.getIntExtra(PackageInstaller.EXTRA_SESSION_ID, 0));
                } catch (RuntimeException e) {
                    Log.i("LAB160TV", "update sessie: " + e);
                }
                if (u != null) u.done(false);
                return;
            }
            u.busy = false;
            c.startActivity(ask.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        }
    }
}
