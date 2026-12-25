package de.facettenlicht.huelle;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.VibrationEffect;
import android.os.Vibrator;
import android.view.View;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.ValueCallback;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.ByteArrayInputStream;
import java.io.IOException;

/** Gemeinsame Hülle der Werkzeug-Apps: zeigt die mitgelieferte Seite im Vollbild. Die Apps haben kein Internet-Recht. */
public class Werkzeug extends Activity {
  // Reservierte Adresse: Die Seite gilt als sicher (Module, AudioWorklet), geladen wird aber nur aus der App
  private static final String HOST = "appassets.androidplatform.net";
  private WebView web;

  @Override protected void onCreate(Bundle alt) {
    super.onCreate(alt);
    getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
    baue();
  }

  private void baue() {
    web = new WebView(this);
    web.setBackgroundColor(0xff0b0d12);
    web.setOverScrollMode(View.OVER_SCROLL_NEVER);
    WebSettings s = web.getSettings();
    s.setJavaScriptEnabled(true);
    s.setDomStorageEnabled(true);
    s.setMediaPlaybackRequiresUserGesture(false);
    s.setTextZoom(100);
    s.setUseWideViewPort(true);
    s.setAllowFileAccess(false);
    s.setAllowContentAccess(false);
    web.addJavascriptInterface(new Bruecke(), "WerkzeugApp");
    web.setWebViewClient(new WebViewClient() {
      @Override public WebResourceResponse shouldInterceptRequest(WebView w, WebResourceRequest r) { return datei(r.getUrl()); }
      @Override public boolean shouldOverrideUrlLoading(WebView w, WebResourceRequest r) {
        if (HOST.equals(r.getUrl().getHost())) return false;
        try { startActivity(new Intent(Intent.ACTION_VIEW, r.getUrl())); } catch (Exception e) { /* kein Browser da */ }
        return true;
      }
      @Override public boolean onRenderProcessGone(WebView w, RenderProcessGoneDetail d) { w.destroy(); baue(); return true; }   // Speicher knapp: neu laden statt abstürzen
    });
    setContentView(web);
    vollbild();
    web.loadUrl("https://" + HOST + "/index.html");
  }

  private WebResourceResponse datei(Uri u) {
    if (!HOST.equals(u.getHost())) return leer();
    String p = u.getPath() == null ? "" : u.getPath().substring(1);
    if (p.isEmpty()) p = "index.html";
    String art = p.endsWith(".html") ? "text/html" : p.endsWith(".js") ? "text/javascript" : p.endsWith(".css") ? "text/css" : p.endsWith(".json") ? "application/json" : p.endsWith(".woff2") ? "font/woff2" : "application/octet-stream";
    try { return new WebResourceResponse(art, "utf-8", getAssets().open("web/" + p)); } catch (IOException e) { return leer(); }
  }

  private static WebResourceResponse leer() {
    WebResourceResponse r = new WebResourceResponse("text/plain", "utf-8", new ByteArrayInputStream(new byte[0]));
    r.setStatusCodeAndReasonPhrase(404, "Not Found");
    return r;
  }

  @SuppressWarnings("deprecation")
  private void vollbild() {
    getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
      | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
  }

  @Override public void onWindowFocusChanged(boolean da) { super.onWindowFocusChanged(da); if (da) vollbild(); }

  /** Zurück: schließt erst Einstellungen oder Vollbildansicht der Seite, dann die App. */
  @SuppressWarnings("deprecation")
  @Override public void onBackPressed() {
    web.evaluateJavascript("window.appZurueck ? appZurueck() : false", new ValueCallback<String>() {
      @Override public void onReceiveValue(String v) { if (!"true".equals(v)) moveTaskToBack(true); }
    });
  }

  @Override protected void onPause() { web.evaluateJavascript("window.appPause && appPause()", null); web.onPause(); super.onPause(); }
  @Override protected void onResume() { super.onResume(); web.onResume(); web.evaluateJavascript("window.appWeiter && appWeiter()", null); vollbild(); }
  @Override protected void onDestroy() { web.destroy(); super.onDestroy(); }

  private class Bruecke {
    /** Kurzer Tastenimpuls. */
    @SuppressWarnings("deprecation")
    @JavascriptInterface public void tick() {
      Vibrator v = (Vibrator) getSystemService(Context.VIBRATOR_SERVICE);
      if (v == null || !v.hasVibrator()) return;
      if (Build.VERSION.SDK_INT >= 29) v.vibrate(VibrationEffect.createPredefined(VibrationEffect.EFFECT_CLICK));
      else v.vibrate(VibrationEffect.createOneShot(15, VibrationEffect.DEFAULT_AMPLITUDE));
    }
  }
}
