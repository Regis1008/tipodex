#!/bin/sh
# Compila android/Tipodex.apk con las herramientas de Ubuntu/Debian:
#   sudo apt install aapt apksigner zipalign dalvik-exchange android-sdk-platform-23 openjdk-17-jdk
# Uso: sh android/build.sh   (KEYSTORE=... KS_PASS=... para firmar con tu clave)
set -e
cd "$(dirname "$0")"
SDK=/usr/lib/android-sdk
JAR=$SDK/platforms/android-23/android.jar
OUT=build
rm -rf $OUT && mkdir -p $OUT/assets/www $OUT/classes $OUT/gen
# 1. Copia de la web dentro del APK (sin service worker: ya va todo dentro)
cp ../index.html ../data.json ../items.json ../maps.json ../manifest.webmanifest ../icon-192.png ../icon-512.png $OUT/assets/www/
cp -r ../dex $OUT/assets/www/dex
sed -i "s#navigator.serviceWorker.register('sw.js')#Promise.resolve()#" $OUT/assets/www/index.html
# 2. Recursos + manifiesto
aapt package -f -m -J $OUT/gen -M AndroidManifest.xml -S res -I $JAR
# 3. Java -> dex
javac -source 8 -target 8 -bootclasspath $JAR -classpath $JAR -d $OUT/classes -Xlint:-options \
  $(find src $OUT/gen -name '*.java')
dalvik-exchange --dex --output=$OUT/classes.dex $OUT/classes
# 4. Empaquetar, alinear y firmar
aapt package -f -M AndroidManifest.xml -S res -A $OUT/assets -I $JAR -F $OUT/unsigned.apk
(cd $OUT && aapt add unsigned.apk classes.dex >/dev/null)
zipalign -f -p 4 $OUT/unsigned.apk $OUT/aligned.apk
KEYSTORE=${KEYSTORE:-tipodex.keystore}
KS_PASS=${KS_PASS:-tipodex}
if [ ! -f "$KEYSTORE" ]; then
  keytool -genkeypair -keystore "$KEYSTORE" -alias tipodex -keyalg RSA -keysize 2048 -validity 10000 \
    -storepass "$KS_PASS" -keypass "$KS_PASS" -dname "CN=Tipodex"
fi
apksigner sign --ks "$KEYSTORE" --ks-pass pass:"$KS_PASS" --ks-key-alias tipodex --out Tipodex.apk $OUT/aligned.apk
apksigner verify --print-certs Tipodex.apk | head -2
ls -l Tipodex.apk
