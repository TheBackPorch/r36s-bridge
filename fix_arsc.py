from pathlib import Path

p = Path.home() / "r36s-bridge" / "make_apk.py"
src = p.read_text()

# 1. Set UTF-16 flag (0x0100) in StringPool header
old_pool = 'return p4(struct.pack("<HHIIIIIII", 1, 28, 28 + len(body), len(strings), 0, 0, 28 + len(ob), 0) + body)'
new_pool = 'return p4(struct.pack("<HHIIIIIII", 1, 28, 28 + len(body), len(strings), 0, 0x0100, 28 + len(ob), 0) + body)'
assert old_pool in src, "pool() pack line not found"
src = src.replace(old_pool, new_pool, 1)

# 2. Fix ResTable_entry (8 bytes: size=8, flags=0, key=0) + Res_value (8 bytes: size=8, res0=0, type=vt, data=vd)
old_tb = 'tb = struct.pack("<I", 0) + struct.pack("<HBBI", 8, 0, vt, vd)'
new_tb = 'tb = struct.pack("<IHHIIBBi", 0, 8, 0, 0, 8, 0, vt, vd)'
assert old_tb in src, "tb pack line not found"
src = src.replace(old_tb, new_tb, 1)

p.write_text(src)
print("Patched StringPool UTF-16 flag and ResTable_entry/Res_value layout")
