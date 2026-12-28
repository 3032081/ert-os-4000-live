# ERT OS 4000 — Android Capacitor Shell

- **Source:** Copied at build time from the single source (`index.html`, `manuals/`, `vendor/`, `sw.js`, `manifest.webmanifest`, `icon.svg`, `LICENSE`) via `node ../shared/copy-app.mjs www`. Never edit `index.html` here.
- **Capabilities included (Band 4):**
  - Capacitor Android shell (`com.ert4000.mobile`) running on `https://localhost`.
  - GPS / Geolocation permissions (`ACCESS_FINE_LOCATION`, `ACCESS_COARSE_LOCATION`, `@capacitor/geolocation`, plus WebView `GeolocationPermissions` handler).
  - File save & share support (`@capacitor/filesystem`, `@capacitor/share`).
  - Android hardware back-button handling (`@capacitor/app` + `OnBackPressedCallback` navigating WebView history before exiting).
- **Important limitation:** Android WebView does **not** support Web Serial (`navigator.serial`). Direct USB or Bluetooth `READ_ONLY` instrument connection is a separate native plugin task (Band 6).
