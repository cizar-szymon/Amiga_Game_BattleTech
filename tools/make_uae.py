"""Zrób plik .uae dla WinUAE (BattleTech) na podstawie konfiguracji SoR2.
Woluminy: BTECH: = port/amiga/native/build (gra), BTROM: = private/rom (ROM, tylko odczyt)."""
from pathlib import Path

src = Path(r"C:/amiga-dev/winuae/SoR2_A1200_OS32_net.uae")
dst = Path(r"C:/amiga-dev/winuae/BattleTech_A1200_OS32_net.uae")
root = r"C:\Workprojects\AmigaGAMES\Battletech"

out = []
for line in src.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True):
    if line.startswith("config_description="):
        line = "config_description=BattleTech - A1200 68060 OS3.2 RTG + AmiAgent\n"
    elif line.startswith("filesystem2=rw,SOR2:"):
        line = "filesystem2=rw,BTECH:BTech:" + root + r"\port\amiga\native\build,-128" + "\n"
    elif line.startswith("filesystem2=ro,SOR2ROM:"):
        line = "filesystem2=ro,BTROM:BTRom:" + root + r"\private\rom,-128" + "\n"
    elif line.startswith("uaehf") and ("SOR2" in line or "SoR2" in line):
        continue
    out.append(line)
dst.write_text("".join(out), encoding="utf-8")
print("Napisano", dst)
for l in out:
    if "filesystem2" in l or "uaehf" in l or "config_description" in l:
        print(" ", l.rstrip())
