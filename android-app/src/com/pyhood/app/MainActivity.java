package com.pyhood.app;

import android.app.Activity;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
import android.content.res.Configuration;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.Window;
import android.view.WindowInsetsController;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.Iterator;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.regex.Pattern;

public class MainActivity extends Activity {

    private static final int BG_DARK = 0xFF0B0F14;
    private static final int BG_LIGHT = 0xFFF4F6FA;
    private static final int REQ_FILE_CHOOSER = 1001;
    private static final int REQ_EXPORT_JSON = 1002;
    private static final int MAX_HTTP_BYTES = 5 * 1024 * 1024;
    private static final Pattern SAFE_KEY_RE = Pattern.compile("^[a-zA-Z0-9_-]{1,64}$");

    private WebView webView;
    private ExecutorService executor;
    private ValueCallback<Uri[]> filePathCallback;
    private String pendingExportContent;
    private String pendingExportFilename;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        boolean initialLight = readInitialIsLight();
        executor = Executors.newCachedThreadPool();

        webView = new WebView(this);
        webView.setOverScrollMode(View.OVER_SCROLL_NEVER);
        applySystemBarTheme(initialLight);

        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setDatabaseEnabled(true);
        settings.setAllowFileAccess(true);
        settings.setAllowContentAccess(true);
        settings.setAllowFileAccessFromFileURLs(false);
        settings.setAllowUniversalAccessFromFileURLs(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setBuiltInZoomControls(false);
        settings.setDisplayZoomControls(false);
        settings.setTextZoom(100);

        webView.addJavascriptInterface(new NativeBridge(), "PyHoodNative");

        webView.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri uri = request.getUrl();
                String scheme = uri.getScheme();
                if ("file".equalsIgnoreCase(scheme)) {
                    return false;
                }
                if ("https".equalsIgnoreCase(scheme) || "http".equalsIgnoreCase(scheme)) {
                    try {
                        startActivity(new Intent(Intent.ACTION_VIEW, uri));
                    } catch (Exception ignored) { }
                    return true;
                }
                return true;
            }
        });

        webView.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback, FileChooserParams params) {
                if (filePathCallback != null) {
                    filePathCallback.onReceiveValue(null);
                }
                filePathCallback = callback;
                Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT);
                intent.addCategory(Intent.CATEGORY_OPENABLE);
                intent.setType("*/*");
                String[] mimeTypes = new String[]{"application/json", "text/plain"};
                intent.putExtra(Intent.EXTRA_MIME_TYPES, mimeTypes);
                try {
                    startActivityForResult(intent, REQ_FILE_CHOOSER);
                    return true;
                } catch (Exception e) {
                    filePathCallback = null;
                    return false;
                }
            }
        });

        setContentView(webView);
        applySystemBarTheme(initialLight);
        webView.loadUrl("file:///android_asset/www/index.html");
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);

        if (requestCode == REQ_FILE_CHOOSER) {
            if (filePathCallback != null) {
                Uri[] results = null;
                if (resultCode == RESULT_OK && data != null && data.getData() != null) {
                    results = new Uri[]{data.getData()};
                }
                filePathCallback.onReceiveValue(results);
                filePathCallback = null;
            }
            return;
        }

        if (requestCode == REQ_EXPORT_JSON) {
            boolean saved = false;
            String name = pendingExportFilename != null ? pendingExportFilename : "export.json";
            if (resultCode == RESULT_OK && data != null && data.getData() != null && pendingExportContent != null) {
                Uri target = data.getData();
                try (OutputStream os = getContentResolver().openOutputStream(target)) {
                    if (os != null) {
                        os.write(pendingExportContent.getBytes(StandardCharsets.UTF_8));
                        os.flush();
                        saved = true;
                    }
                } catch (Exception ignored) {
                    saved = false;
                }
            }
            pendingExportContent = null;
            pendingExportFilename = null;
            final boolean ok = saved;
            final String finalName = name;
            runOnUiThread(() -> {
                if (webView != null) {
                    String js = "window.__pyhoodExportDone && window.__pyhoodExportDone(" + ok + "," + JSONObject.quote(finalName) + ");";
                    webView.evaluateJavascript(js, null);
                }
            });
        }
    }

    @Override
    @SuppressWarnings("deprecation")
    public void onBackPressed() {
        if (webView != null) {
            webView.evaluateJavascript(
                    "window.__pyhoodHandleBack ? window.__pyhoodHandleBack() : false",
                    value -> {
                        if (!"true".equals(value)) {
                            MainActivity.super.onBackPressed();
                        }
                    }
            );
        } else {
            super.onBackPressed();
        }
    }

    @Override
    protected void onDestroy() {
        if (executor != null) {
            executor.shutdownNow();
            executor = null;
        }
        if (webView != null) {
            webView.destroy();
            webView = null;
        }
        super.onDestroy();
    }

    private File resolveStorageFile(String key) {
        if (key == null || !SAFE_KEY_RE.matcher(key).matches()) {
            return null;
        }
        return new File(getFilesDir(), key + ".json");
    }

    private static String readStreamUtf8(InputStream is, int maxBytes) throws Exception {
        if (is == null) return "";
        ByteArrayOutputStream bos = new ByteArrayOutputStream();
        byte[] buf = new byte[8192];
        int total = 0;
        int n;
        while ((n = is.read(buf)) != -1) {
            total += n;
            if (total > maxBytes) {
                throw new Exception("Ответ превышает допустимый размер (5 МБ)");
            }
            bos.write(buf, 0, n);
        }
        return new String(bos.toByteArray(), StandardCharsets.UTF_8);
    }

    private boolean isSystemLightMode() {
        int uiMode = getResources().getConfiguration().uiMode;
        return (uiMode & Configuration.UI_MODE_NIGHT_MASK) != Configuration.UI_MODE_NIGHT_YES;
    }

    private String readSavedThemePref() {
        File file = resolveStorageFile("pyhood_v1_settings");
        if (file == null || !file.exists() || !file.isFile()) {
            return "light";
        }
        try (FileInputStream fis = new FileInputStream(file)) {
            String raw = readStreamUtf8(fis, 65536);
            if (raw == null || raw.isEmpty()) {
                return "light";
            }
            JSONObject obj = new JSONObject(raw);
            return obj.optString("theme", "light");
        } catch (Exception e) {
            return "light";
        }
    }

    private boolean readInitialIsLight() {
        String pref = readSavedThemePref();
        if ("auto".equalsIgnoreCase(pref)) {
            return isSystemLightMode();
        }
        return !"dark".equalsIgnoreCase(pref);
    }

    @Override
    public void onConfigurationChanged(Configuration newConfig) {
        super.onConfigurationChanged(newConfig);
        if ("auto".equalsIgnoreCase(readSavedThemePref())) {
            boolean isLight = (newConfig.uiMode & Configuration.UI_MODE_NIGHT_MASK) != Configuration.UI_MODE_NIGHT_YES;
            applySystemBarTheme(isLight);
            if (webView != null) {
                webView.evaluateJavascript("window.__pyhoodSystemThemeChanged && window.__pyhoodSystemThemeChanged();", null);
            }
        }
    }

    @SuppressWarnings("deprecation")
    private void applySystemBarTheme(boolean isLight) {
        int bg = isLight ? BG_LIGHT : BG_DARK;
        Window window = getWindow();
        if (window != null) {
            window.setStatusBarColor(bg);
            window.setNavigationBarColor(bg);
            View decor = window.getDecorView();
            if (decor != null) {
                decor.setBackgroundColor(bg);
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
                    WindowInsetsController wic = decor.getWindowInsetsController();
                    if (wic != null) {
                        int mask = WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS
                                | WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS;
                        wic.setSystemBarsAppearance(isLight ? mask : 0, mask);
                    }
                } else {
                    int flags = decor.getSystemUiVisibility();
                    int lightFlags = View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR
                            | View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
                    if (isLight) {
                        flags |= lightFlags;
                    } else {
                        flags &= ~lightFlags;
                    }
                    decor.setSystemUiVisibility(flags);
                }
            }
        }
        if (webView != null) {
            webView.setBackgroundColor(bg);
        }
    }

    private class NativeBridge {

        @JavascriptInterface
        public boolean isNativeApp() {
            return true;
        }

        @JavascriptInterface
        public void setTheme(final boolean isLight) {
            runOnUiThread(() -> applySystemBarTheme(isLight));
        }

        @JavascriptInterface
        public String readStorage(String key) {
            File file = resolveStorageFile(key);
            if (file == null || !file.exists() || !file.isFile()) {
                return "";
            }
            try (FileInputStream fis = new FileInputStream(file)) {
                return readStreamUtf8(fis, MAX_HTTP_BYTES);
            } catch (Exception e) {
                return "";
            }
        }

        @JavascriptInterface
        public boolean writeStorage(String key, String value) {
            File file = resolveStorageFile(key);
            if (file == null || value == null) {
                return false;
            }
            File tmp = new File(getFilesDir(), key + ".json.tmp");
            try (FileOutputStream fos = new FileOutputStream(tmp)) {
                fos.write(value.getBytes(StandardCharsets.UTF_8));
                fos.getFD().sync();
            } catch (Exception e) {
                return false;
            }
            if (!tmp.renameTo(file)) {
                try (FileOutputStream fos = new FileOutputStream(file)) {
                    fos.write(value.getBytes(StandardCharsets.UTF_8));
                    fos.getFD().sync();
                    return true;
                } catch (Exception e) {
                    return false;
                } finally {
                    tmp.delete();
                }
            }
            return true;
        }

        @JavascriptInterface
        public boolean removeStorage(String key) {
            File file = resolveStorageFile(key);
            return file != null && (!file.exists() || file.delete());
        }

        @JavascriptInterface
        public void copyToClipboard(final String text) {
            runOnUiThread(() -> {
                ClipboardManager cm = (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
                if (cm != null) {
                    cm.setPrimaryClip(ClipData.newPlainText("PyHood", text != null ? text : ""));
                }
            });
        }

        @JavascriptInterface
        public void exportJsonFile(final String filename, final String content) {
            runOnUiThread(() -> {
                pendingExportFilename = (filename != null && !filename.isEmpty()) ? filename : "pyhood-export.json";
                pendingExportContent = content != null ? content : "{}";
                Intent intent = new Intent(Intent.ACTION_CREATE_DOCUMENT);
                intent.addCategory(Intent.CATEGORY_OPENABLE);
                intent.setType("application/json");
                intent.putExtra(Intent.EXTRA_TITLE, pendingExportFilename);
                try {
                    startActivityForResult(intent, REQ_EXPORT_JSON);
                } catch (Exception e) {
                    if (webView != null) {
                        webView.evaluateJavascript("window.__pyhoodExportDone && window.__pyhoodExportDone(false,'');", null);
                    }
                }
            });
        }

        @JavascriptInterface
        public void httpRequest(final String reqId, final String method, final String urlStr, final String headersJson, final String body) {
            if (executor == null || executor.isShutdown()) {
                return;
            }
            executor.execute(() -> {
                boolean ok = false;
                int status = 0;
                String responseText = "";
                HttpURLConnection conn = null;
                try {
                    if (urlStr == null || !urlStr.toLowerCase().startsWith("https://")) {
                        throw new Exception("В Android-приложении разрешены только HTTPS-ссылки.");
                    }
                    URL url = new URL(urlStr);
                    conn = (HttpURLConnection) url.openConnection();
                    conn.setConnectTimeout(15000);
                    conn.setReadTimeout(60000);
                    conn.setRequestMethod(method != null ? method.toUpperCase() : "GET");
                    conn.setUseCaches(false);
                    conn.setInstanceFollowRedirects(true);

                    if (headersJson != null && !headersJson.isEmpty()) {
                        JSONObject headers = new JSONObject(headersJson);
                        Iterator<String> keys = headers.keys();
                        while (keys.hasNext()) {
                            String k = keys.next();
                            conn.setRequestProperty(k, headers.optString(k, ""));
                        }
                    }

                    if (body != null && !body.isEmpty() && !"GET".equalsIgnoreCase(conn.getRequestMethod())) {
                        conn.setDoOutput(true);
                        byte[] bytes = body.getBytes(StandardCharsets.UTF_8);
                        conn.setFixedLengthStreamingMode(bytes.length);
                        try (OutputStream os = conn.getOutputStream()) {
                            os.write(bytes);
                            os.flush();
                        }
                    }

                    status = conn.getResponseCode();
                    InputStream is = (status >= 200 && status < 400) ? conn.getInputStream() : conn.getErrorStream();
                    responseText = readStreamUtf8(is, MAX_HTTP_BYTES);
                    ok = true;
                } catch (Exception e) {
                    ok = false;
                    responseText = e.getMessage() != null ? e.getMessage() : "Ошибка соединения";
                } finally {
                    if (conn != null) conn.disconnect();
                }

                final boolean finalOk = ok;
                final int finalStatus = status;
                final String finalResp = responseText;
                runOnUiThread(() -> {
                    if (webView != null) {
                        String js = "window.__pyhoodHttpCallback && window.__pyhoodHttpCallback("
                                + JSONObject.quote(reqId != null ? reqId : "") + ","
                                + finalOk + ","
                                + finalStatus + ","
                                + JSONObject.quote(finalResp) + ");";
                        webView.evaluateJavascript(js, null);
                    }
                });
            });
        }
    }
}
