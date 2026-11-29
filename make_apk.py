import struct, zipfile
from pathlib import Path
BASE = Path.home() / "r36s-bridge"
OUT_APK = BASE / "build" / "unsigned.apk"
DEX_FILE = BASE / "build" / "dex" / "classes.dex"
NS_ANDROID = "http://schemas.android.com/apk/res/android"
ATTR_IDS = {
    "label": 0x01010001, "name": 0x01010003, "versionCode": 0x0101021B,
    "versionName": 0x0101021C, "permission": 0x01010006, "exported": 0x01010010,
    "resource": 0x01010025, "minSdkVersion": 0x0101020C, "targetSdkVersion": 0x01010270,
    "description": 0x01010020, "accessibilityEventTypes": 0x010102A3,
    "accessibilityFeedbackType": 0x010102A5, "notificationTimeout": 0x010102A7,
    "canPerformGestures": 0x0101050E,
}
TYPE_REF, TYPE_STR, TYPE_INT, TYPE_BOOL = 0x01, 0x03, 0x10, 0x12
p4 = lambda b: b if len(b) % 4 == 0 else b + b"\x00" * (4 - len(b) % 4)
def c_str16(s: str) -> bytes:
    enc, n = s.encode("utf-16-le"), len(s)
    if n >= 0x8000:
        v = 0x80000000 | n
        return struct.pack("<HH", v & 0xFFFF, (v >> 16) & 0xFFFF) + enc + b"\x00\x00"
    return struct.pack("<H", n) + enc + b"\x00\x00"
def pool(strings: list[str]) -> bytes:
    ents = [c_str16(s) for s in strings]
    offs, cur = [], 0
    for e in ents: offs.append(cur); cur += len(e)
    ob = b"".join(struct.pack("<I", o) for o in offs)
    sb = p4(b"".join(ents))
    body = ob + sb
    return p4(struct.pack("<HHIIIIIII", 1, 28, 28 + len(body), len(strings), 0, 0x0100, 28 + len(ob), 0, 0) + body)
    def st(self, ns, nm, attrs):
        enc = []
        for ans, anm, (k, val, rs) in attrs:
            if k == TYPE_STR: vt, vd = TYPE_STR, self.s(str(val))
            elif k == TYPE_BOOL: vt, vd = TYPE_BOOL, 0xFFFFFFFF if val else 0
            elif k == TYPE_REF: vt, vd = TYPE_REF, int(val) & 0xFFFFFFFF
            else: vt, vd = TYPE_INT, int(val) & 0xFFFFFFFF
            enc.append((self.s(ans) if ans else -1, self.s(anm), self.s(rs) if rs is not None else -1, vt, vd))
        enc = []
        for ans, anm, (k, val, rs) in attrs:
            if k == TYPE_STR: vt, vd = TYPE_STR, self.s(str(val))
            elif k == TYPE_BOOL: vt, vd = TYPE_BOOL, 0xFFFFFFFF if val else 0
            elif k == TYPE_REF: vt, vd = TYPE_REF, int(val) & 0xFFFFFFFF
            else: vt, vd = TYPE_INT, int(val) & 0xFFFFFFFF
        enc.append((self.s(ans) if ans else -1, self.s(anm), self.s(rs) if rs is not None else -1, vt, vd))
        self.nodes.append(("st", self.s(ns) if ns else -1, self.s(nm), enc))
    def en(self, ns, nm): self.nodes.append(("en", self.s(ns) if ns else -1, self.s(nm)))
class Axml:
    def __init__(self):
        self.s_list, self.s_map, self.nodes = [], {}, []

    def s(self, v: str) -> int:
        if v not in self.s_map:
            self.s_map[v] = len(self.s_list)
            self.s_list.append(v)
        return self.s_map[v]

    def ns_start(self, prefix, uri):
        self.nodes.append(("ns_start", self.s(prefix), self.s(uri), 0))

    def ns_end(self, prefix, uri):
        self.nodes.append(("ns_end", self.s(prefix), self.s(uri), 0))
    def ns_end(self, prefix, uri):
        self.nodes.append(("ns_end", self.s(prefix), self.s(uri), 0))


    def st(self, ns, nm, attrs):
        enc = []
        for ans, anm, (k, val, rs) in attrs:
            if k == TYPE_STR:
                vt, vd = TYPE_STR, self.s(str(val))
            elif k == TYPE_BOOL:
                vt, vd = TYPE_BOOL, 0xFFFFFFFF if val else 0
            elif k == TYPE_REF:
                vt, vd = TYPE_REF, int(val) & 0xFFFFFFFF
            else:
                vt, vd = TYPE_INT, int(val) & 0xFFFFFFFF
            enc.append((self.s(ans) if ans else -1, self.s(anm), self.s(rs) if rs is not None else -1, vt, vd))
        self.nodes.append(("st", self.s(ns) if ns else -1, self.s(nm), enc))

    def en(self, ns, nm):
        self.nodes.append(("en", self.s(ns) if ns else -1, self.s(nm)))

    def build(self) -> bytes:
        sp = pool(self.s_list)
        rids = [ATTR_IDS.get(sv, 0) for sv in self.s_list]
        rb = p4(b"".join(struct.pack("<I", r) for r in rids))
        body = bytearray(sp + struct.pack("<HHI", 0x0180, 8, 8 + len(rb)) + rb)
        for n in self.nodes:
            if n[0] == "ns_start":
            if n[0] == "ns_start":
                body += p4(struct.pack("<HHiiii", 0x0100, 16, 24, 1, n[1], n[2]))
            elif n[0] == "ns_end":
                body += p4(struct.pack("<HHiiii", 0x0101, 16, 24, 1, n[1], n[2]))
                ab = b"".join(struct.pack("<iiiHBBI", a[0], a[1], a[2], 8, 0, a[3], a[4]) for a in n[3])
                body += p4(struct.pack("<HHiiiiiHHHHHH", 0x0102, 16, 36 + len(ab), 1, -1, n[1], n[2], 20, 20, len(n[3]), 0, 0, 0) + ab)
            else:
                body += p4(struct.pack("<HHiiiii", 0x0103, 16, 24, 1, -1, n[1], n[2]))
        b = p4(bytes(body)); return struct.pack("<HHI", 3, 8, 8 + len(b)) + b

def tchunk(tid: int, vt: int, vd: int) -> bytes:
    ts = p4(struct.pack("<HHIBBIII", 0x0202, 16, 20, tid, 0, 0, 1, 0))
    tb = struct.pack("<IHHIIBBi", 0, 8, 0, 0, 8, 0, vt, vd)
    return ts + p4(struct.pack("<HHIBBHII64s", 0x0201, 84, 84 + len(tb), 1, 0, 0, 1, 88, b"\x00" * 64) + tb)

def arsc() -> bytes:
    vp, tp, kp = pool(["R36S Controller Bridge"]), pool(["string", "xml"]), pool(["app_name", "service_config"])
    pnb = bytes("com.r36s.bridge", "utf-16-le").ljust(256, b"\x00")[:256]
    pb = tp + kp + tchunk(1, TYPE_STR, 0) + tchunk(2, TYPE_STR, 0)
    pc = p4(struct.pack("<HHI256sIIIIII", 0x0200, 288, 288 + len(pb), pnb, 0x7F, 288, 2, 288 + len(tp), 2, 0) + pb)
    tb = vp + pc
    return p4(struct.pack("<HHII", 2, 12, 12 + len(tb), 1) + tb)

def manifest_xml() -> bytes:
    a = Axml()
    for k in ATTR_IDS: a.s(k)
    a.ns_start("android", NS_ANDROID)
    a.st(None, "manifest", [(None, "package", (TYPE_STR, "com.r36s.bridge", None)), (NS_ANDROID, "versionCode", (TYPE_INT, 1, None)), (NS_ANDROID, "versionName", (TYPE_STR, "1.0", "1.0"))])
    a.st(None, "uses-sdk", [(NS_ANDROID, "minSdkVersion", (TYPE_INT, 26, None)), (NS_ANDROID, "targetSdkVersion", (TYPE_INT, 34, None))]); a.en(None, "uses-sdk")
    a.st(None, "uses-permission", [(NS_ANDROID, "name", (TYPE_STR, "android.permission.INTERNET", None))]); a.en(None, "uses-permission")
    a.st(None, "application", [(NS_ANDROID, "label", (TYPE_REF, 0x7F010000, None))])
    a.st(None, "service", [(NS_ANDROID, "name", (TYPE_STR, ".R36SBridgeService", None)), (NS_ANDROID, "permission", (TYPE_STR, "android.permission.BIND_ACCESSIBILITY_SERVICE", None)), (NS_ANDROID, "exported", (TYPE_BOOL, True, None))])
    a.st(None, "intent-filter", []); a.st(None, "action", [(NS_ANDROID, "name", (TYPE_STR, "android.accessibilityservice.AccessibilityService", None))]); a.en(None, "action"); a.en(None, "intent-filter")
    a.st(None, "meta-data", [(NS_ANDROID, "name", (TYPE_STR, "android.accessibilityservice", None)), (NS_ANDROID, "resource", (TYPE_REF, 0x7F020000, None))]); a.en(None, "meta-data")
    a.en(None, "service"); a.en(None, "application"); a.en(None, "manifest"); a.ns_end("android", NS_ANDROID)
    return a.build()

def cfg_xml() -> bytes:
    a = Axml()
    for k in ATTR_IDS: a.s(k)
    a.ns_start("android", NS_ANDROID)
    a.st(None, "accessibility-service", [(NS_ANDROID, "description", (TYPE_REF, 0x7F010000, None)), (NS_ANDROID, "accessibilityEventTypes", (TYPE_INT, -1, None)), (NS_ANDROID, "accessibilityFeedbackType", (TYPE_INT, 16, None)), (NS_ANDROID, "canPerformGestures", (TYPE_BOOL, True, None)), (NS_ANDROID, "notificationTimeout", (TYPE_INT, 50, None))])
    a.en(None, "accessibility-service"); a.ns_end("android", NS_ANDROID)
    return a.build()

def main():
    rp = BASE / "build" / "gen" / "com" / "r36s" / "bridge" / "R.java"
    rp.parent.mkdir(parents=True, exist_ok=True)
    rp.write_text("package com.r36s.bridge;\npublic final class R { public static final class string { public static final int app_name = 0x7f010000; } public static final class xml { public static final int service_config = 0x7f020000; } }\n")
    OUT_APK.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT_APK, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("AndroidManifest.xml", manifest_xml())
        zf.writestr("res/xml/service_config.xml", cfg_xml())
        zf.writestr("resources.arsc", arsc(), compress_type=zipfile.ZIP_STORED)
        if DEX_FILE.exists(): zf.write(DEX_FILE, "classes.dex")

if __name__ == "__main__": main()
