import sys, os, subprocess

PDFTOTEXT = r"C:\Users\tukum\AppData\Local\Microsoft\WinGet\Packages\oschwartz10612.Poppler_Microsoft.Winget.Source_8wekyb3d8bbwe\poppler-25.07.0\Library\bin\pdftotext.exe"


def text(path):
    out = path + ".lay.txt"
    if not os.path.exists(out):
        subprocess.run([PDFTOTEXT, "-layout", "-enc", "UTF-8", path, out], check=True)
    return open(out, encoding="utf-8").read()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    path = sys.argv[1]
    if sys.argv[2] == "grep":
        import re
        rx = re.compile("|".join(sys.argv[3:]), re.I)
        for i, l in enumerate(l for l in text(path).splitlines() if l.strip()):
            if rx.search(l):
                print(f"{i}: {l.strip()[:170]}")
    else:
        a, b = int(sys.argv[2]), int(sys.argv[3])
        for i, l in enumerate(text(path).splitlines()[a:b], start=a):
            if l.strip():
                print(f"{i}: {l.rstrip()[:170]}")
