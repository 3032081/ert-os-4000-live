import fs from 'node:fs';
import path from 'node:path';

const androidDir = path.resolve('android');
const manifestPath = path.join(androidDir, 'app', 'src', 'main', 'AndroidManifest.xml');
const mainActivityPath = path.join(
  androidDir,
  'app',
  'src',
  'main',
  'java',
  'com',
  'ert4000',
  'mobile',
  'MainActivity.java'
);

if (!fs.existsSync(manifestPath)) {
  throw new Error(`AndroidManifest.xml not found at ${manifestPath}`);
}

let manifest = fs.readFileSync(manifestPath, 'utf8');
const permissions = [
  '<uses-permission android:name="android.permission.INTERNET" />',
  '<uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION" />',
  '<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />',
  '<uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE" android:maxSdkVersion="32" />',
  '<uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE" android:maxSdkVersion="29" />',
  '<uses-feature android:name="android.hardware.location.gps" android:required="false" />'
];

const missing = permissions.filter((line) => {
  const match = line.match(/android:name="([^"]+)"/);
  return match && !manifest.includes(match[1]);
});

let manifestChanged = false;
if (missing.length > 0) {
  manifest = manifest.replace(
    '<application',
    `    ${missing.join('\n    ')}\n\n    <application`
  );
  manifestChanged = true;
  console.log(`Added ${missing.length} permissions/features to AndroidManifest.xml`);
}

if (!/android:hardwareAccelerated\s*=/.test(manifest)) {
  manifest = manifest.replace(
    /<application(\s|>|\/)/,
    '<application android:hardwareAccelerated="true"$1'
  );
  manifestChanged = true;
  console.log('Enabled android:hardwareAccelerated="true" on <application> in AndroidManifest.xml');
}

if (manifestChanged) {
  fs.writeFileSync(manifestPath, manifest, 'utf8');
}

const mainActivityJava = `package com.ert4000.mobile;

import android.Manifest;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.WebSettings;
import android.webkit.WebView;
import androidx.activity.OnBackPressedCallback;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    private static final int LOCATION_PERMISSION_REQUEST = 4001;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        // Keep soft keyboard resize working reliably alongside immersive fullscreen.
        getWindow().setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
        enableImmersiveFullscreen();

        if (ContextCompat.checkSelfPermission(this, Manifest.permission.ACCESS_FINE_LOCATION)
                != PackageManager.PERMISSION_GRANTED) {
            ActivityCompat.requestPermissions(
                    this,
                    new String[] {
                            Manifest.permission.ACCESS_FINE_LOCATION,
                            Manifest.permission.ACCESS_COARSE_LOCATION
                    },
                    LOCATION_PERMISSION_REQUEST
            );
        }

        if (getBridge() != null && getBridge().getWebView() != null) {
            WebView webView = getBridge().getWebView();
            webView.setLayerType(View.LAYER_TYPE_HARDWARE, null);
            WebSettings settings = webView.getSettings();
            settings.setGeolocationEnabled(true);
            settings.setDomStorageEnabled(true);
            settings.setDatabaseEnabled(true);
            settings.setCacheMode(WebSettings.LOAD_DEFAULT);
            // Keep Capacitor's client for file selection and geolocation prompts.
        }

        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override
            public void handleOnBackPressed() {
                if (getBridge() != null && getBridge().getWebView() != null && getBridge().getWebView().canGoBack()) {
                    getBridge().getWebView().goBack();
                } else {
                    setEnabled(false);
                    getOnBackPressedDispatcher().onBackPressed();
                }
            }
        });
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) {
            enableImmersiveFullscreen();
        }
    }

    @SuppressWarnings("deprecation")
    private void enableImmersiveFullscreen() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            WindowInsetsController controller = getWindow().getInsetsController();
            if (controller != null) {
                controller.hide(WindowInsets.Type.statusBars() | WindowInsets.Type.navigationBars());
                controller.setSystemBarsBehavior(
                        WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
                );
            }
        } else {
            View decorView = getWindow().getDecorView();
            if (decorView != null) {
                decorView.setSystemUiVisibility(
                        View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                                | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                                | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                                | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                                | View.SYSTEM_UI_FLAG_FULLSCREEN
                );
            }
        }
    }
}
`;

fs.mkdirSync(path.dirname(mainActivityPath), { recursive: true });
fs.writeFileSync(mainActivityPath, mainActivityJava, 'utf8');
console.log('Configured MainActivity.java with immersive fullscreen, hardware acceleration, GPS, file selection & back-button navigation');

const resDir = path.join(androidDir, 'app', 'src', 'main', 'res');
const srcIconsDir = path.resolve('res-icons');
if (fs.existsSync(srcIconsDir)) {
  for (const density of ['mdpi', 'hdpi', 'xhdpi', 'xxhdpi', 'xxxhdpi']) {
    const srcPng = path.join(srcIconsDir, `${density}.png`);
    const mipDir = path.join(resDir, `mipmap-${density}`);
    if (fs.existsSync(srcPng) && fs.existsSync(mipDir)) {
      fs.copyFileSync(srcPng, path.join(mipDir, 'ic_launcher.png'));
      fs.copyFileSync(srcPng, path.join(mipDir, 'ic_launcher_round.png'));
      const fgSrc = path.join(srcIconsDir, 'fg.png');
      if (fs.existsSync(fgSrc)) {
        fs.copyFileSync(fgSrc, path.join(mipDir, 'ic_launcher_foreground.png'));
      }
    }
  }
  const bgXml = path.join(resDir, 'values', 'ic_launcher_background.xml');
  if (fs.existsSync(path.dirname(bgXml))) {
    fs.writeFileSync(bgXml, '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#050A14</color>\n</resources>\n', 'utf8');
  }
  console.log('Installed Sun/Earth/Moon E4 launcher icons into Android mipmap resources');
}
