import sys
lines = open("_vnbeat/build_quant.py", encoding="utf-8").read().split(chr(10))
a, b = int(sys.argv[1]), int(sys.argv[2])
for i in range(a - 1, min(b, len(lines))):
    print(i + 1, "|", lines[i][:110])
