# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all

datas = []
binaries = []
hiddenimports = [
    'tkinter', 'tkinter.ttk', 'tkinter.filedialog',
    'tkinter.messagebox', 'tkinter.scrolledtext',
    'dxf_ramconcept_gui_v13', 'dxf_to_ramconcept', 'dxf_pointline_load', 'shared_paths',
]
tmp_ret = collect_all('ezdxf')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('shapely')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
# 'requests' KHONG duoc import truc tiep trong code nay nen PyInstaller khong tu
# thay: no la dependency cua ram_concept.concept (setup.py cua Bentley ghi
# install_requires=["requests>=2.23"]). ram_concept duoc nap luc chay tu
# RAM_API_PATH nen khong nam trong pham vi quet cua Analysis -> phai khai bao tay,
# neu khong exe bao "No module named 'requests'" ngay sau khi qua duoc ram_concept.
tmp_ret = collect_all('requests')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]


a = Analysis(
    ['launcher.py'],
    pathex=['D:\\combined'],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    # pymupdf/fitz: backend PDF tuy chon cua ezdxf (ezdxf.addons.drawing.pymupdf);
    # collect_all('ezdxf') keo vao neu may co cai pymupdf (+18MB). Tool khong xuat PDF.
    excludes=['PIL', 'pandas', 'matplotlib', 'scipy', 'pytest', 'IPython', 'notebook',
              'pymupdf', 'fitz'],
    noarchive=False,
    optimize=1,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='DXF_RAMConcept_Suite',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
