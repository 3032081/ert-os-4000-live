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

if (missing.length > 0) {
  manifest = manifest.replace(
    '<application',
    `    ${missing.join('\n    ')}\n\n    <application`
  );
  fs.writeFileSync(manifestPath, manifest, 'utf8');
  console.log(`Added ${missing.length} permissions/features to AndroidManifest.xml`);
}

const mainActivityJava = `package com.ert4000.mobile;

import android.Manifest;
import android.content.pm.PackageManager;
import android.os.Bundle;
import android.webkit.GeolocationPermissions;
import android.webkit.WebChromeClient;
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
            webView.getSettings().setGeolocationEnabled(true);
            webView.setWebChromeClient(new WebChromeClient() {
                @Override
                public void onGeolocationPermissionsShowPrompt(
                        String origin,
                        GeolocationPermissions.Callback callback
                ) {
                    boolean granted = ContextCompat.checkSelfPermission(
                            MainActivity.this,
                            Manifest.permission.ACCESS_FINE_LOCATION
                    ) == PackageManager.PERMISSION_GRANTED
                            || ContextCompat.checkSelfPermission(
                                    MainActivity.this,
                                    Manifest.permission.ACCESS_COARSE_LOCATION
                            ) == PackageManager.PERMISSION_GRANTED;
                    callback.invoke(origin, granted, false);
                }
            });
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
}
`;

fs.mkdirSync(path.dirname(mainActivityPath), { recursive: true });
fs.writeFileSync(mainActivityPath, mainActivityJava, 'utf8');
console.log('Configured MainActivity.java with GPS WebChromeClient & back-button navigation');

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

// Pin explicit Android version (V1.1.2.0) and secure environment-based release signing (never store secrets in Git)
const appGradlePath = path.join(androidDir, 'app', 'build.gradle');
if (fs.existsSync(appGradlePath)) {
  let gradle = fs.readFileSync(appGradlePath, 'utf8');
  gradle = gradle.replace(/versionCode\s+\d+/, 'versionCode 1010200');
  gradle = gradle.replace(/versionName\s+"[^"]+"/, 'versionName "1.1.2.0"');
  if (!gradle.includes('signingConfigs')) {
    const signingBlock = `
    signingConfigs {
        release {
            def ksPath = System.getenv("ANDROID_KEYSTORE_PATH")
            if (ksPath != null && !ksPath.isEmpty() && file(ksPath).exists()) {
                storeFile file(ksPath)
                storePassword System.getenv("ANDROID_KEYSTORE_PASSWORD")
                keyAlias System.getenv("ANDROID_KEY_ALIAS")
                keyPassword System.getenv("ANDROID_KEY_PASSWORD")
            }
        }
    }
    buildTypes {`;
    gradle = gradle.replace(/\n\s*buildTypes\s*\{/, signingBlock);
    gradle = gradle.replace(
      /(buildTypes\s*\{[\s\S]*?release\s*\{)/,
      `$1\n            if (signingConfigs.release.storeFile != null) { signingConfig signingConfigs.release }`
    );
  }
  fs.writeFileSync(appGradlePath, gradle, 'utf8');
  console.log('Pinned Android versionName=1.1.2.0, versionCode=1010200, and secure env-based release signingConfig');
}
