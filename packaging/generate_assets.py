"""Generate ContinuousMark icons (.ico, favicon, web logo, installer image) from the
brand artwork in assets/ and the PyInstaller Windows version info.

Brand sources (created in Canva):
  assets/logo.png        1024x1024 master logo (transparent background)
  assets/logo-small.png  simplified variant (no "M" mark) used for 16/24 px icons
"""

import os
import sys
from PIL import Image, ImageFilter

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT_DIR)

from version import (  # noqa: E402
    APP_AUTHOR,
    APP_DESCRIPTION,
    APP_DISPLAY_NAME,
    APP_NAME,
    APP_VERSION,
    )


LOGO_PATH = os.path.join(ROOT_DIR, "assets", "logo.png")
LOGO_SMALL_PATH = os.path.join(ROOT_DIR, "assets", "logo-small.png")
ICO_SIZES = (16, 20, 24, 32, 40, 48, 64, 128, 256)


def _render(size: int, small_variant: bool = False) -> Image.Image:
    """Downscale the master logo in two steps and lightly sharpen small sizes."""
    src = Image.open(LOGO_SMALL_PATH if small_variant else LOGO_PATH).convert("RGBA")
    if size <= 64:
        img = src.resize((size * 4, size * 4), Image.LANCZOS).resize((size, size), Image.LANCZOS)
        return img.filter(ImageFilter.UnsharpMask(radius=0.6, percent=80, threshold=0))
    return src.resize((size, size), Image.LANCZOS)


def build_icon(output_ico: str) -> None:
    """Save a multi-resolution Windows ICO (simplified artwork at 16-24 px)."""
    frames = [_render(s, small_variant=s <= 24) for s in ICO_SIZES]
    os.makedirs(os.path.dirname(output_ico), exist_ok=True)
    largest = frames[-1]
    largest.save(
        output_ico,
        format="ICO",
        sizes=[(s, s) for s in ICO_SIZES],
        append_images=frames[:-1],
    )


def build_web_assets(static_dir: str) -> None:
    """Favicon + header logo for the web UI."""
    os.makedirs(static_dir, exist_ok=True)
    build_icon_subset(os.path.join(static_dir, "favicon.ico"), (16, 24, 32, 48))
    _render(256).save(os.path.join(static_dir, "logo.png"), optimize=True)


def build_icon_subset(output_ico: str, sizes) -> None:
    frames = [_render(s, small_variant=s <= 24) for s in sizes]
    frames[-1].save(output_ico, format="ICO", sizes=[(s, s) for s in sizes], append_images=frames[:-1])


def build_installer_image(output_bmp: str) -> None:
    """Inno Setup WizardSmallImageFile (138x140 covers 100%-250% DPI scaling)."""
    canvas = Image.new("RGB", (138, 140), (255, 255, 255))
    logo = _render(120)
    canvas.paste(logo, (9, 10), logo)
    canvas.save(output_bmp, format="BMP")


def version_tuple(version: str):
    parts = [int(p) for p in version.split(".")]
    if not 1 <= len(parts) <= 4:
        raise ValueError(f"Invalid version: {version}")
    return tuple(parts + [0] * (4 - len(parts)))


def write_version_info(output_path: str, original_filename: str, internal_name: str,
                       version: str = APP_VERSION) -> None:
    """Write PyInstaller VSVersionInfo file for Windows executable metadata."""
    v = version_tuple(version)
    dotted = ".".join(str(x) for x in v)
    content = f"""# UTF-8
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers={v},
    prodvers={v},
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo([
      StringTable(
        u'040904B0',
        [
          StringStruct(u'CompanyName', u'{APP_AUTHOR}'),
          StringStruct(u'FileDescription', u'{APP_DESCRIPTION}'),
          StringStruct(u'FileVersion', u'{dotted}'),
          StringStruct(u'InternalName', u'{internal_name}'),
          StringStruct(u'LegalCopyright', u'Copyright (c) 2026 {APP_AUTHOR}. MIT License.'),
          StringStruct(u'OriginalFilename', u'{original_filename}'),
          StringStruct(u'ProductName', u'{APP_DISPLAY_NAME}'),
          StringStruct(u'ProductVersion', u'{dotted}')
        ]
      )
    ]),
    VarFileInfo([VarStruct(u'Translation', [1033, 1200])])
  ]
)
"""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--version", default=APP_VERSION, help="Version stamped into the exe (default: version.py)")
    args = parser.parse_args()
    build_icon(os.path.join(ROOT_DIR, "assets", "icon.ico"))
    build_web_assets(os.path.join(ROOT_DIR, "static"))
    build_installer_image(os.path.join(ROOT_DIR, "assets", "installer-small.bmp"))
    write_version_info(
        os.path.join(ROOT_DIR, "packaging", "version_info_gui.txt"),
        f"{APP_NAME}.exe",
        APP_NAME,
        version=args.version,
    )
    print("Generated assets/icon.ico, static/favicon.ico, static/logo.png, assets/installer-small.bmp and packaging/version_info_gui.txt")
