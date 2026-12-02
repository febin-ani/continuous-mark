# -*- mode: python ; coding: utf-8 -*-
import os
from PyInstaller.utils.hooks import collect_all, collect_submodules

ROOT_DIR = os.path.abspath(os.path.join(SPECPATH, ".."))

datas = [
    (os.path.join(ROOT_DIR, "templates"), "templates"),
]
binaries = []
hiddenimports = [
    "markdown.extensions.tables",
    "markdown.extensions.fenced_code",
    "markdown.extensions.codehilite",
    "markdown.extensions.footnotes",
    "markdown.extensions.toc",
    "markdown.extensions.sane_lists",
    "markdown.extensions.def_list",
    "markdown.extensions.attr_list",
]

d, b, h = collect_all("pygments")
datas += d
binaries += b
hiddenimports += h
hiddenimports += collect_submodules("websockets")

a = Analysis(
    [os.path.join(ROOT_DIR, "cli.py")],
    pathex=[ROOT_DIR],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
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
    name="continuousmark-cli",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=os.path.join(ROOT_DIR, "assets", "icon.ico"),
    version=os.path.join(ROOT_DIR, "packaging", "version_info_cli.txt"),
)
