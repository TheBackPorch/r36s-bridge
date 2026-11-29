#!/data/data/com.termux/files/usr/bin/bash
set -e
cd ~/r36s-bridge
rm -rf build/*
mkdir -p build/gen build/obj build/dex

python3 make_apk.py

javac --release 11 \
  -classpath android.jar \
  -d build/obj \
  src/com/r36s/bridge/R36SBridgeService.java \
  build/gen/com/r36s/bridge/R.java

d8 --lib android.jar --output build/dex $(find build/obj -name "*.class")

python3 make_apk.py

apksigner sign --ks debug.keystore \
  --ks-pass pass:android \
  --key-pass pass:android \
  --out /sdcard/Download/r36s-bridge.apk \
  build/unsigned.apk

echo "SUCCESS: /sdcard/Download/r36s-bridge.apk is ready!"
