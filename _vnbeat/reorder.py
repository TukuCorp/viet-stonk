p = "_vnbeat/build_quant.py"
src = open(p, encoding="utf-8").read()
lines = src.split(chr(10))

# 1-indexed slices converted to 0-indexed
head = lines[:55]            # lines 1-55: imports, U dict, print
tailblock = lines[55:116]    # lines 56-116: sections 6-8 and the write
t3block = lines[117:189]     # lines 118-189: table 3, csv, cost arithmetic
rest = lines[189:]           # lines 190 onward: header, sections 1-3, table 1, table 2

new = head + rest + [""] + t3block + [""] + tailblock
open(p, "w", encoding="utf-8", newline=chr(10)).write(chr(10).join(new))
print("reordered", len(new))
