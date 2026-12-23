#!/usr/bin/env bash
set -euo pipefail

APP_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT_DIR="$(cd "$APP_DIR/.." && pwd)"
SDK="${ANDROID_HOME:-/opt/android-sdk}"
BUILD_TOOLS="$SDK/build-tools/35.0.0"
PLATFORM_JAR="$SDK/platforms/android-35/android.jar"

WORK="$APP_DIR/build"
OUT_APK="$ROOT_DIR/PyHood.apk"
KEYSTORE="$APP_DIR/pyhood.keystore"

rm -rf "$WORK"
mkdir -p "$WORK/res_flat" "$WORK/gen" "$WORK/classes" "$WORK/dex" "$APP_DIR/assets/www"

# Sync latest index.html into APK assets
cp "$ROOT_DIR/index.html" "$APP_DIR/assets/www/index.html"

echo "[1/6] Compiling resources with aapt2..."
"$BUILD_TOOLS/aapt2" compile --dir "$APP_DIR/res" -o "$WORK/res_flat/compiled.zip"

echo "[2/6] Linking resources and manifest..."
"$BUILD_TOOLS/aapt2" link \
  -o "$WORK/unaligned.apk" \
  -I "$PLATFORM_JAR" \
  --manifest "$APP_DIR/AndroidManifest.xml" \
  -A "$APP_DIR/assets" \
  --java "$WORK/gen" \
  --min-sdk-version 26 \
  --target-sdk-version 34 \
  "$WORK/res_flat/compiled.zip"

echo "[3/6] Compiling Java sources..."
javac --release 11 \
  -cp "$PLATFORM_JAR" \
  -d "$WORK/classes" \
  "$WORK/gen/com/pyhood/app/R.java" \
  "$APP_DIR/src/com/pyhood/app/MainActivity.java"

echo "[4/6] Dexing bytecode with d8..."
find "$WORK/classes" -name '*.class' -print0 | xargs -0 "$BUILD_TOOLS/d8" \
  --min-api 26 \
  --lib "$PLATFORM_JAR" \
  --output "$WORK/dex"

echo "[5/6] Packaging classes.dex and aligning APK..."
python3 - "$WORK/unaligned.apk" "$WORK/dex/classes.dex" <<'PY'
import sys, zipfile
apk_path, dex_path = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(apk_path, 'a', compression=zipfile.ZIP_DEFLATED) as zf:
    zf.write(dex_path, arcname='classes.dex')
PY

"$BUILD_TOOLS/zipalign" -f -p 4 "$WORK/unaligned.apk" "$WORK/aligned.apk"

echo "[6/6] Signing APK..."
if [ ! -f "$KEYSTORE" ]; then
  keytool -genkeypair -v \
    -keystore "$KEYSTORE" \
    -alias pyhood \
    -keyalg RSA \
    -keysize 2048 \
    -validity 10000 \
    -storepass pyhood2026 \
    -keypass pyhood2026 \
    -dname "CN=PyHood, O=PyHood, C=RU" >/dev/null 2>&1
fi

"$BUILD_TOOLS/apksigner" sign \
  --ks "$KEYSTORE" \
  --ks-key-alias pyhood \
  --ks-pass pass:pyhood2026 \
  --key-pass pass:pyhood2026 \
  --out "$OUT_APK" \
  "$WORK/aligned.apk"

"$BUILD_TOOLS/apksigner" verify --verbose "$OUT_APK"
echo "SUCCESS: Built $OUT_APK"
ls -lh "$OUT_APK"
