# App Size Generator

Turns one artwork into every iOS and Android launcher icon, and any pt/dp asset into all its densities. It runs in two
places with the same page:

- the Claude artifact: https://claude.ai/artifact/8g2dyfeboAaHjMKVoSN8EV
- this GitHub Pages copy: https://ryan-dammay.github.io/artifacts/app-size-generator/

Everything runs in the browser; nothing is uploaded. ZIPs are built with JSZip 3.10.1 (cdnjs).

## App icons

- **iOS:** the full `AppIcon.appiconset` (iPhone, iPad, App Store 1024) with `Contents.json`, or the single 1024 px set
  for Xcode 14+. Icons are flattened onto the background colour, because App Store icons can't have transparency.
- **Android:** `ic_launcher`, `ic_launcher_round` and the adaptive `ic_launcher_foreground` for mdpi to xxxhdpi,
  `mipmap-anydpi-v26` XML, `values/ic_launcher_background.xml` and the 512 px Play Store icon.
- Live preview on the iOS squircle and the Android circle, squircle, rounded and teardrop masks, with the 66 dp safe zone.
- "Flutter project paths" writes files to `ios/Runner/Assets.xcassets/…` and `android/app/src/main/res/…`.

Not generated: iOS 18 dark and tinted variants, and the Android 13 monochrome layer.

## Asset densities

Enter a size in pt/dp (or px at @2x, @3x, 4x) to get iOS @1x–@3x, Android mdpi–xxxhdpi and Flutter 1.0x–4.0x sizes and
paths. Densities that land on a fraction of a pixel are flagged. Drop an SVG or large PNG to export them all as a ZIP,
including an iOS `.imageset` with `Contents.json`.
