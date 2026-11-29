import importlib.util, struct
from pathlib import Path

p = Path.home() / "r36s-bridge" / "make_apk.py"
spec = importlib.util.spec_from_file_location("m", str(p))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

for name, fn in [("manifest_xml", mod.manifest_xml), ("cfg_xml", mod.cfg_xml), ("arsc", mod.arsc)]:
    b = fn()
    ctype, chdr, csize = struct.unpack_from("<HHI", b, 0)
    print(f"=== {name}: total={len(b)} outer=(type=0x{ctype:04x}, hdr={chdr}, size={csize}) ===")
    if name != "arsc":
        st_type, st_hdr, st_size, str_cnt, style_cnt, flags, str_off, style_off = struct.unpack_from("<HHIIIIII", b, 8)
        print(f"  str_pool: type=0x{st_type:04x} hdr={st_hdr} size={st_size} str_cnt={str_cnt} str_off={str_off}")
        rm_type, rm_hdr, rm_size = struct.unpack_from("<HHI", b, 8 + st_size)
        rm_entries = (rm_size - rm_hdr) // 4
        print(f"  res_map:  type=0x{rm_type:04x} hdr={rm_hdr} size={rm_size} entries={rm_entries}")
