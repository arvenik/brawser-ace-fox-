package ru.brayser.acefox;

import android.app.Activity;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.text.InputType;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.ViewGroup;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;

public class MainActivity extends Activity {
    private WebView web;
    private EditText urlBar;
    private static final String HOME = "file:///android_asset/start.html";

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().setStatusBarColor(Color.parseColor("#0f1218"));
        int pad = dp(6);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(Color.parseColor("#0f1218"));

        LinearLayout bar = new LinearLayout(this);
        bar.setOrientation(LinearLayout.HORIZONTAL);
        bar.setBackgroundColor(Color.parseColor("#151a23"));
        bar.setPadding(pad, pad, pad, pad);
        bar.setGravity(Gravity.CENTER_VERTICAL);

        Button back = mkBtn("←");
        Button fwd = mkBtn("→");
        bar.addView(back);

        urlBar = new EditText(this);
        urlBar.setSingleLine(true);
        urlBar.setHint("Поиск или адрес");
        urlBar.setTextColor(Color.parseColor("#eef1f6"));
        urlBar.setHintTextColor(Color.parseColor("#9aa5b8"));
        urlBar.setBackgroundColor(Color.parseColor("#24262c"));
        urlBar.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI);
        urlBar.setPadding(dp(10), dp(8), dp(10), dp(8));
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
        bar.addView(urlBar, lp);

        Button go = mkBtn("▶");
        Button home = mkBtn("🏠");
        bar.addView(fwd);
        bar.addView(go);
        bar.addView(home);
        root.addView(bar);

        web = new WebView(this);
        root.addView(web, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f));
        setContentView(root);

        WebSettings st = web.getSettings();
        st.setJavaScriptEnabled(true);
        st.setDomStorageEnabled(true);
        st.setAllowFileAccess(true);
        st.setAllowContentAccess(true);
        st.setLoadWithOverviewMode(true);
        st.setUseWideViewPort(true);

        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                return false;
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                if (urlBar != null) urlBar.setText(url);
            }
        });
        web.setWebChromeClient(new WebChromeClient());

        back.setOnClickListener(v -> { if (web.canGoBack()) web.goBack(); });
        fwd.setOnClickListener(v -> { if (web.canGoForward()) web.goForward(); });
        home.setOnClickListener(v -> web.loadUrl(HOME));
        go.setOnClickListener(v -> navigate());
        urlBar.setOnEditorActionListener((v, actionId, event) -> { navigate(); return true; });

        web.loadUrl(HOME);
    }

    private void navigate() {
        String q = urlBar.getText().toString().trim();
        if (q.isEmpty()) return;
        String url;
        if (q.startsWith("http://") || q.startsWith("https://") || q.startsWith("file://")) {
            url = q;
        } else if (q.contains(".") && !q.contains(" ")) {
            url = "https://" + q;
        } else {
            url = "https://yandex.ru/search/?text=" + Uri.encode(q);
        }
        web.loadUrl(url);
    }

    private Button mkBtn(String text) {
        Button b = new Button(this);
        b.setText(text);
        b.setTextColor(Color.parseColor("#ff7a1a"));
        b.setBackgroundColor(Color.parseColor("#24262c"));
        b.setAllCaps(false);
        b.setMinimumWidth(dp(36));
        b.setMinWidth(dp(36));
        return b;
    }

    private int dp(int v) {
        return Math.round(getResources().getDisplayMetrics().density * v);
    }

    @Override
    public boolean onKeyDown(int keyCode, KeyEvent event) {
        if (keyCode == KeyEvent.KEYCODE_BACK && web != null && web.canGoBack()) {
            web.goBack();
            return true;
        }
        return super.onKeyDown(keyCode, event);
    }
}
