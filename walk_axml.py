import importlib.util, struct
from pathlib import Path

p = Path.home() / "r36s-bridge" / "make_apk.py"
spec = importlib.util.spec_from_file_location("m", str(p))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

data = mod.manifest_xml()
print("Total manifest_xml bytes:", len(data))
off = 0
idx = 0
while off + 8 <= len(data):
    ctype, chdr, csize = struct.unpack_from("<HHI", data, off)
    print(f"#{idx} off={off}: type=0x{ctype:04x} hdr={chdr} size={csize}")
    if csize < 8 or off + csize > len(data):
        print(f"  -> STOP at off={off} (type=0x{ctype:04x} hdr={chdr} size={csize} rem={len(data)-off})")
        break
    if ctype == 0x0003 and chdr >= 8:
        off += chdr
    else:
        off += csize
    idx += 1
print(f"Ended at off={off} of {len(data)}")
