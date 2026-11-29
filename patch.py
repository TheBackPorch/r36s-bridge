from pathlib import Path

p = Path.home() / "r36s-bridge" / "make_apk.py"
lines = p.read_text().splitlines()
assert "0x0103" in lines[89], f"Unexpected line 90: {lines[89]}"
indent = lines[89][:len(lines[89]) - len(lines[89].lstrip())]
lines[89] = f'{indent}body += p4(struct.pack("<HHiiiii", 0x0103, 16, 24, 1, -1, n[1], n[2]))'
p.write_text("\n".join(lines) + "\n")
print("Restored 0x0103 chunk size to 24 (<HHiiiii)")
