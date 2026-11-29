# Known Issues & Debugging Notes (`r36s-bridge`)

This document tracks structural, build-order, and resource-encoding issues in the native Termux APK builder (`make_apk.py` and `build.sh`) that cause `PackageInstaller` rejections or malformed binary XML / resource structures.

## 1. `Axmil.build()` Crashes on `ns_end` and `en` Nodes
- **Symptom:** Building binary XML fails with an `IndexError` when handling namespace-end (`0x0101`) or element-end (`0x0103`) nodes.
- **Cause:** Inside `Axmil.build()`, the `elif n[0] == "ns_end":` branch and the `else:` (`"en"`) branch index `n[3]` and pack `0x0102` (`RES_XML_START_ELEMENT_TYPE`) attribute blocks that only exist on start-element (`"st"`) nodes.
- **Fix direction:** Emit only the `0x0101` `ResXMLTree_node` (`24` bytes) for `ns_end` and only the `0x0103` `ResXMLTree_node` (`24` bytes) for `en`.

## 2. Duplicate Attribute Loop in `Axmil.st()`
- **Symptom:** Start-element (`0x0102`) attribute entries are duplicated.
- **Cause:** `enc = []` and the `for ans, anm, (k, val, rs) in attrs:` loop appear twice in a row before appending the `"st"` node.
- **Fix direction:** Keep a single pass over `attrs` so each attribute is encoded once.

## 3. String Pool Header Size, Offset, and Flag Mismatch
- **Symptom:** AXML string pool offsets or string encodings may fail validation in AAPT2 or Android's `PackageInstaller`.
- **Cause:** `pool()` packs 32 bytes (`<HHIIIIIII`) while setting `header_size = 28` and `strings_start = 28 + len(ob)`, and sets flags to `0x0100` while writing UTF-16LE entries via `c_str16`.
- **Fix direction:** Match `header_size` (`32`), `strings_start` (`32 + len(ob)`), and pool flags to the actual UTF-16LE / UTF-8 string encoding format.

## 4. Resource Table (`resources.arsc`) vs. Hardcoded Resource IDs
- **Symptom:** `PackageInstaller` rejects the APK or fails to resolve `0x7f010000` (`string/app_name`) or `0x7f020000` (`xml/service_config`).
- **Cause:** `manifest_xml()`, `cfg_xml()`, and `R.java` hardcode `0x7f010000` and `0x7f020000`, which must match the package (`0x7f`), type IDs, entry indices, and `0x0200` / `0x0201` / `0x0202` chunk sizes and offsets in `arsc()`.
- **Fix direction:** Audit `arsc()` and `tchunk()` chunk lengths, string pool indices, and entry offsets against Android's binary resource table format, and inspect failures via `logcat` during `PackageInstaller` / `pm install`.

## 5. Build Order in `build.sh` and Diagnostic Helpers
- **Symptom:** `build.sh` invokes `python3 make_apk.py` both before `javac`/`d8` and after `d8`, overwriting `build/gen/com/r36s/bridge/R.java` late in the pipeline.
- **Context:** The repository also includes diagnostic and experimental scripts (`check_attrs.py`, `diag.py`, `fix_arsc.py`, `patch.py`, `walk_axml.py`) alongside `make_apk.py` and `build.sh` for inspecting and repairing binary XML / `.arsc` output.
