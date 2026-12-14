package com.ironkingdom.game;
import android.app.Activity;
import android.os.Bundle;
import android.view.View;
import android.webkit.WebView;
import android.webkit.WebViewClient;
public class MainActivity extends Activity {
 private WebView game;
 @Override public void onCreate(Bundle state) { super.onCreate(state); game=new WebView(this); game.getSettings().setJavaScriptEnabled(true); game.getSettings().setDomStorageEnabled(true); game.getSettings().setAllowFileAccess(true); game.getSettings().setAllowFileAccessFromFileURLs(false); game.getSettings().setAllowUniversalAccessFromFileURLs(false); game.setWebViewClient(new WebViewClient()); setContentView(game); immersive(); game.loadUrl("file:///android_asset/index.html"); }
 private void immersive(){getWindow().getDecorView().setSystemUiVisibility(5894);}
 @Override public void onWindowFocusChanged(boolean focus){super.onWindowFocusChanged(focus);if(focus) immersive();}
 @Override protected void onPause(){game.onPause();super.onPause();}
 @Override protected void onResume(){super.onResume();if(game!=null)game.onResume();}
}
