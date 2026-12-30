package be.lab160.workout;

import android.Manifest;
import android.app.Activity;
import android.app.UiModeManager;
import android.content.pm.PackageManager;
import android.content.res.Configuration;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.provider.Settings;
import android.util.Log;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowManager;
import android.webkit.ConsoleMessage;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.TextView;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.HashMap;
import org.json.JSONObject;

/** Toont de LAB160-workoutapp op tv (afstandsbediening via tv.js) of op een tablet (aanraken, touch.js). */
public class Main extends Activity implements HeartRate.Listener, Updater.Listener {
    private static final String HOST = "lab160-workout.pages.dev";
    private static final String URL = "https://" + HOST + "/";

    private WebView web;
    private TextView msg;
    private boolean ready, failed, hrWanted, resumed, tv, idle, leaving;
    private static boolean stopped; // gedeeld: na heropenen is er een nieuwe Main, en mag de vorige niets meer installeren
    private HeartRate hr;
    private Updater upd;
    private final Handler main = new Handler(Looper.getMainLooper());

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        hr = new HeartRate(this, this);
        upd = new Updater(this, this);
        // Tv: bediening met de afstandsbediening. Tablet of telefoon: gewoon aanraken.
        tv = ((UiModeManager) getSystemService(UI_MODE_SERVICE)).getCurrentModeType() == Configuration.UI_MODE_TYPE_TELEVISION
            || !getPackageManager().hasSystemFeature(PackageManager.FEATURE_TOUCHSCREEN);
        final FrameLayout root = new FrameLayout(this);
        root.setBackgroundColor(0xFF0A1D21);
        // Vanaf Android 15 tekent een app achter de systeembalken: houd die randen vrij.
        root.setOnApplyWindowInsetsListener(new View.OnApplyWindowInsetsListener() {
            public WindowInsets onApplyWindowInsets(View v, WindowInsets i) {
                v.setPadding(Math.max(i.getSystemWindowInsetLeft(), cutout(i, "Left")),
                    Math.max(i.getSystemWindowInsetTop(), cutout(i, "Top")),
                    Math.max(i.getSystemWindowInsetRight(), cutout(i, "Right")),
                    Math.max(i.getSystemWindowInsetBottom(), cutout(i, "Bottom")));
                return i.consumeSystemWindowInsets();
            }
        });
        web = new WebView(this);
        web.setBackgroundColor(0xFF0A1D21);
        web.setVisibility(View.INVISIBLE);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setUseWideViewPort(true);
        s.setLoadWithOverviewMode(true);
        s.setAllowFileAccess(false);
        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onConsoleMessage(ConsoleMessage m) {
                Log.i("LAB160TV", m.message());
                return true;
            }
        });
        web.setWebViewClient(new WebViewClient() {
            /** De filmpjes van Claire komen uit de app zelf, niet van internet. */
            @Override
            public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
                Uri u = r.getUrl();
                String p = u.getPath();
                if (!HOST.equals(u.getHost()) || p == null || !p.startsWith("/__tv/")) return null;
                if (p.startsWith("/__tv/hr/")) {
                    final boolean start = p.endsWith("start");
                    runOnUiThread(new Runnable() {
                        public void run() {
                            if (start) hrStart(); else hrStop();
                        }
                    });
                    return new WebResourceResponse("text/plain", "utf-8", new ByteArrayInputStream(new byte[0]));
                }
                if (p.equals("/__tv/update")) {
                    runOnUiThread(new Runnable() {
                        public void run() {
                            if (ours()) upd.install(false);
                        }
                    });
                    return new WebResourceResponse("text/plain", "utf-8", new ByteArrayInputStream(new byte[0]));
                }
                try {
                    return new WebResourceResponse("video/mp4", null, getAssets().open(p.substring(6)));
                } catch (IOException e) {
                    return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found",
                        new HashMap<String, String>(), new ByteArrayInputStream(new byte[0]));
                }
            }

            @Override
            public void onPageFinished(WebView v, String url) {
                if (failed) return;
                if (ours()) {
                    v.evaluateJavascript(asset(tv ? "tv.js" : "touch.js"), null);
                    v.evaluateJavascript(asset("hr.js"), null);
                    ready = true;
                    if (upd.ready() != null) update("ready", upd.ready());
                }
                msg.setVisibility(View.GONE);
                v.setVisibility(View.VISIBLE);
                v.requestFocus();
            }

            @Override
            public void onReceivedError(WebView v, WebResourceRequest r, WebResourceError e) {
                if (!r.isForMainFrame()) return;
                failed = true;
                ready = false;
                v.setVisibility(View.INVISIBLE);
                msg.setText(tv ? "Geen verbinding.\nDruk op OK om opnieuw te proberen." : "Geen verbinding.\nTik om opnieuw te proberen.");
                msg.setVisibility(View.VISIBLE);
            }

            // Bestaat sinds Android 7; geen @Override omdat we tegen Android 6 bouwen.
            public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                return !"https".equals(r.getUrl().getScheme());
            }
        });
        root.addView(web, new FrameLayout.LayoutParams(-1, -1));
        msg = new TextView(this);
        msg.setTextColor(Color.WHITE);
        msg.setTextSize(24);
        msg.setGravity(Gravity.CENTER);
        msg.setOnClickListener(new View.OnClickListener() {
            public void onClick(View v) {
                if (failed) load();
            }
        });
        root.addView(msg, new FrameLayout.LayoutParams(-1, -1));
        setContentView(root);
        load();
    }

    private void load() {
        failed = false;
        ready = false;
        msg.setText("Claire warmt op…");
        web.loadUrl(URL);
    }

    private boolean ours() {
        String u = web.getUrl();
        return u != null && HOST.equals(Uri.parse(u).getHost());
    }

    @Override
    public boolean dispatchKeyEvent(KeyEvent e) {
        int c = e.getKeyCode();
        boolean down = e.getAction() == KeyEvent.ACTION_DOWN;
        boolean ok = c == KeyEvent.KEYCODE_DPAD_CENTER || c == KeyEvent.KEYCODE_ENTER
            || c == KeyEvent.KEYCODE_NUMPAD_ENTER;
        if (c == KeyEvent.KEYCODE_BACK) {
            if (!down && !e.isCanceled()) back();
            return true;
        }
        if (failed && ok) {
            if (down && e.getRepeatCount() == 0) load();
            return true;
        }
        // Op een andere site (aanmelden bij Strava) gaan de toetsen gewoon naar de pagina.
        if (!tv || !ready || !ours()) return super.dispatchKeyEvent(e);
        String k = ok ? "ok"
            : c == KeyEvent.KEYCODE_DPAD_LEFT ? "left"
            : c == KeyEvent.KEYCODE_DPAD_RIGHT ? "right"
            : c == KeyEvent.KEYCODE_DPAD_UP ? "up"
            : c == KeyEvent.KEYCODE_DPAD_DOWN ? "down"
            : c == KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE || c == KeyEvent.KEYCODE_MEDIA_PLAY
                || c == KeyEvent.KEYCODE_MEDIA_PAUSE ? "play" : null;
        if (k == null) return super.dispatchKeyEvent(e);
        if (down && (e.getRepeatCount() == 0 || k.equals("up") || k.equals("down"))) {
            web.evaluateJavascript("LTV.key('" + k + "')", null);
        }
        return true;
    }

    /** Rand voor de camera-uitsparing. Bestaat sinds Android 9, wij bouwen tegen Android 6. */
    private static int cutout(WindowInsets i, String side) {
        if (Build.VERSION.SDK_INT < 28) return 0;
        try {
            Object c = WindowInsets.class.getMethod("getDisplayCutout").invoke(i);
            return c == null ? 0 : (Integer) c.getClass().getMethod("getSafeInset" + side).invoke(c);
        } catch (Exception e) {
            return 0;
        }
    }

    // ---------- hartslag ----------
    /** Android 12 en hoger vraagt "Apparaten in de buurt", oudere versies de locatietoestemming. */
    private static String[] rights() {
        return Build.VERSION.SDK_INT >= 31
            ? new String[] {"android.permission.BLUETOOTH_SCAN", "android.permission.BLUETOOTH_CONNECT"}
            : new String[] {Manifest.permission.ACCESS_FINE_LOCATION};
    }

    private boolean allowed() {
        for (String p : rights()) if (checkSelfPermission(p) != PackageManager.PERMISSION_GRANTED) return false;
        return true;
    }

    private void hrStart() {
        if (!ours()) return;
        hrWanted = true;
        if (!allowed()) {
            requestPermissions(rights(), 1);
        } else if (Build.VERSION.SDK_INT < 31 && Settings.Secure.getInt(getContentResolver(),
                Settings.Secure.LOCATION_MODE, 0) == 0) {
            hrWanted = false;
            state("noloc", "");
        } else {
            hr.start();
        }
    }

    private void hrStop() {
        hrWanted = false;
        hr.stop();
    }

    @Override
    public void onRequestPermissionsResult(int code, String[] p, int[] res) {
        if (allowed()) {
            hrStart();
        } else {
            hrWanted = false;
            state("noperm", "");
        }
    }

    @Override
    public void state(String st, String name) {
        Log.i("LAB160TV", "hartslag " + st + " " + name);
        if (ready && ours()) {
            web.evaluateJavascript("LTV.hr('" + st + "'," + JSONObject.quote(name) + ")", null);
        }
    }

    @Override
    public void bpm(int n) {
        if (ready && ours()) web.evaluateJavascript("LTV.bpm(" + n + ")", null);
    }

    // ---------- updates ----------
    @Override
    public void update(String st, String version) {
        if (ready && ours()) {
            web.evaluateJavascript("window.appUpdate&&appUpdate('" + st + "'," + JSONObject.quote(version) + ")", null);
        }
    }

    /** Even na het verlaten van de app, en nooit met een workout of upload bezig: dan mag de app vervangen worden. */
    private final Runnable quietly = new Runnable() {
        public void run() {
            if (stopped && idle) upd.install(true);
        }
    };

    private void maybeQuietly() {
        main.removeCallbacks(quietly);
        if (stopped && idle && upd.ready() != null) main.postDelayed(quietly, 3000);
    }

    @Override
    protected void onStart() {
        super.onStart();
        stopped = false;
        leaving = false;
        main.removeCallbacks(quietly);
        upd.check();
        if (hrWanted && ready && ours() && allowed()) hr.start();
    }

    @Override
    protected void onStop() {
        hr.stop();
        super.onStop();
        stopped = true;
        maybeQuietly();
    }

    private void back() {
        if (!ready) {
            finish();
        } else if (!ours()) {
            load();
        } else {
            web.evaluateJavascript("LTV.back()", new ValueCallback<String>() {
                public void onReceiveValue(String r) {
                    if ("true".equals(r)) return;
                    leaving = true; // Terug op het beginscherm: er is niets meer bezig
                    finish();
                }
            });
        }
    }

    @Override
    protected void onPause() {
        resumed = false;
        idle = leaving && ready && ours();
        // Eerst de workout pauzeren en de video loslaten, dan pas de pagina stilleggen.
        if (ready && ours()) {
            web.evaluateJavascript("LTV.hold();!(W.on||!document.getElementById('wend').hidden||SV.busy)", new ValueCallback<String>() {
                public void onReceiveValue(String r) {
                    if (resumed || isDestroyed()) return;
                    idle = "true".equals(r);
                    maybeQuietly();
                    web.onPause();
                }
            });
        } else {
            web.onPause();
        }
        super.onPause();
    }

    @Override
    protected void onResume() {
        super.onResume();
        resumed = true;
        web.onResume();
        if (ready && ours()) web.evaluateJavascript("LTV.wake()", null);
    }

    @Override
    protected void onDestroy() {
        web.destroy();
        super.onDestroy();
    }

    private String asset(String name) {
        try {
            InputStream in = getAssets().open(name);
            byte[] b = new byte[in.available()];
            int n = 0, r;
            while (n < b.length && (r = in.read(b, n, b.length - n)) > 0) n += r;
            in.close();
            return new String(b, 0, n, "UTF-8");
        } catch (IOException e) {
            throw new RuntimeException(e);
        }
    }
}
