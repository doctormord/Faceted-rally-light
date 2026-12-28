package de.nachtrally.spiel;

import android.app.Activity;
import android.content.ContentResolver;
import android.content.ContentValues;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.provider.MediaStore;
import android.util.Base64;
import android.view.Display;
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
import java.io.OutputStream;

/** Zeigt das Spiel aus den mitgelieferten Dateien im Vollbild. Die App hat kein Internet-Recht. */
public class Spiel extends Activity {
  // Reservierte Adresse: Die Seite gilt als sicher (Module, Neigungssensor, Speicher), geladen wird aber nur aus der App
  private static final String MUSIK = "de.nachtrally.musik";
  private static final String HOST = "appassets.androidplatform.net";
  private WebView web;

  @Override protected void onCreate(Bundle alt) {
    super.onCreate(alt);
    getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
    schnellstesBild();
    baue();
  }

  private void baue() {
    web = new WebView(this);
    web.setBackgroundColor(0xff07080c);
    web.setOverScrollMode(View.OVER_SCROLL_NEVER);
    WebSettings s = web.getSettings();
    s.setJavaScriptEnabled(true);
    s.setDomStorageEnabled(true);
    s.setMediaPlaybackRequiresUserGesture(false);
    s.setTextZoom(100);
    s.setUseWideViewPort(true);
    s.setAllowFileAccess(false);
    s.setAllowContentAccess(false);
    web.addJavascriptInterface(new Bruecke(), "NachtrallyApp");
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
    String art = p.endsWith(".html") ? "text/html" : p.endsWith(".js") ? "text/javascript" : p.endsWith(".json") ? "application/json" : "application/octet-stream";
    try { return new WebResourceResponse(art, "utf-8", getAssets().open("spiel/" + p)); } catch (IOException e) { return p.startsWith("musik/") ? musik(p, art) : leer(); }
  }

  /** Musik aus dem Zusatzpaket, falls es installiert ist und denselben Schlüssel trägt. */
  private WebResourceResponse musik(String p, String art) {
    try {
      if (getPackageManager().checkSignatures(getPackageName(), MUSIK) != PackageManager.SIGNATURE_MATCH) return leer();
      return new WebResourceResponse(art, "utf-8", createPackageContext(MUSIK, 0).getAssets().open(p));
    } catch (Exception e) { return leer(); }
  }

  private static WebResourceResponse leer() {
    WebResourceResponse r = new WebResourceResponse("text/plain", "utf-8", new ByteArrayInputStream(new byte[0]));
    r.setStatusCodeAndReasonPhrase(404, "Not Found");
    return r;
  }

  /** Höchste Bildrate des Displays bei gleicher Auflösung anfordern. */
  private void schnellstesBild() {
    Display d = getWindowManager().getDefaultDisplay();
    Display.Mode jetzt = d.getMode(), best = jetzt;
    for (Display.Mode m : d.getSupportedModes())
      if (m.getPhysicalWidth() == jetzt.getPhysicalWidth() && m.getPhysicalHeight() == jetzt.getPhysicalHeight() && m.getRefreshRate() > best.getRefreshRate()) best = m;
    WindowManager.LayoutParams a = getWindow().getAttributes();
    a.preferredDisplayModeId = best.getModeId();
    getWindow().setAttributes(a);
  }

  @SuppressWarnings("deprecation")
  private void vollbild() {
    getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
      | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
  }

  @Override public void onWindowFocusChanged(boolean da) { super.onWindowFocusChanged(da); if (da) vollbild(); }

  /** Zurück: aus der Fahrt ins Menü, aus dem Menü hinaus. */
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
    /** Foto in die Galerie legen (Bilder/Nachtrally). */
    @JavascriptInterface public boolean foto(String name, String b64) {
      if (Build.VERSION.SDK_INT < 29) return false;
      ContentResolver c = getContentResolver();
      ContentValues v = new ContentValues();
      v.put(MediaStore.MediaColumns.DISPLAY_NAME, name);
      v.put(MediaStore.MediaColumns.MIME_TYPE, "image/jpeg");
      v.put(MediaStore.MediaColumns.RELATIVE_PATH, "Pictures/Nachtrally");
      Uri u = c.insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, v);
      if (u == null) return false;
      try (OutputStream o = c.openOutputStream(u)) { o.write(Base64.decode(b64, Base64.DEFAULT)); return true; } catch (Exception e) { c.delete(u, null, null); return false; }
    }
  }
}
