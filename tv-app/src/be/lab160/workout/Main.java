package be.lab160.workout;

import android.app.Activity;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.util.Log;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.View;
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

/** Toont de LAB160-workoutapp op tv en vertaalt de afstandsbediening naar tv.js. */
public class Main extends Activity {
    private static final String HOST = "lab160-workout.pages.dev";
    private static final String URL = "https://" + HOST + "/";

    private WebView web;
    private TextView msg;
    private boolean ready, failed;

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        FrameLayout root = new FrameLayout(this);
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
                    v.evaluateJavascript(asset("tv.js"), null);
                    ready = true;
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
                msg.setText("Geen verbinding.\nDruk op OK om opnieuw te proberen.");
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
        if (!ready || !ours()) return super.dispatchKeyEvent(e);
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

    private void back() {
        if (!ready) {
            finish();
        } else if (!ours()) {
            load();
        } else {
            web.evaluateJavascript("LTV.back()", new ValueCallback<String>() {
                public void onReceiveValue(String r) {
                    if (!"true".equals(r)) finish();
                }
            });
        }
    }

    @Override
    protected void onPause() {
        if (ready && ours()) web.evaluateJavascript("LTV.hold()", null);
        web.onPause();
        super.onPause();
    }

    @Override
    protected void onResume() {
        super.onResume();
        web.onResume();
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
