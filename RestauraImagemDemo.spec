# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path
from PyInstaller.utils.hooks import collect_all


project_root = Path(SPECPATH)
cv2_datas, cv2_binaries, cv2_hiddenimports = collect_all("cv2")

project_datas = [
    (str(project_root / "dataset" / "originais"), "dataset/originais"),
    (str(project_root / "dataset" / "mascaras"), "dataset/mascaras"),
]

a = Analysis(
    [str(project_root / "demo.py")],
    pathex=[str(project_root)],
    binaries=cv2_binaries,
    datas=project_datas + cv2_datas,
    hiddenimports=cv2_hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="RestauraImagemDemo",
    debug=False,
    strip=False,
    upx=False,
    console=False,
)
