import importlib.util, struct
from pathlib import Path

p = Path.home() / "r36s-bridge" / "make_apk.py"
spec = importlib.util.spec_from_file_location("m", str(p))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

# Hook Axml.st or inspect manifest_xml bytes
data = mod.manifest_xml()
st_type, st_hdr, st_size, str_cnt = struct.unpack_from("<HHII", data, 8)
print("manifest str_cnt:", str_cnt)

off = 8 + st_size
rm_type, rm_hdr, rm_size = struct.unpack_from("<HHI", data, off)
off += rm_size

while off + 8 <= len(data):
    ctype, chdr, csize = struct.unpack_from("<HHI", data, off)
    if ctype == 0x0102:
        ns, nm, attr_start, attr_sz, attr_cnt = struct.unpack_from("<iiHHH", data, off + 16)
        print(f"0x0102 at off={off} csize={csize}: ns={ns} nm={nm} attr_start={attr_start} attr_sz={attr_sz} attr_cnt={attr_cnt}")
        a_off = off + 16 + attr_start
        for i in range(attr_cnt):
            ans, anm, arav, asz, az, atype, adata = struct.unpack_from("<iiiHBBi", data, a_off + i * attr_sz)
            print(f"   attr[{i}]: ans={ans} anm={anm} type=0x{atype:02x} data=0x{adata & 0xffffffff:08x}")
    off += csize
