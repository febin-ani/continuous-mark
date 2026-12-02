"""Generate ContinuousMark application icon (.ico) and PyInstaller Windows version info."""

import os
import sys
from PIL import Image, ImageDraw

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT_DIR)

from version import (  # noqa: E402
    APP_AUTHOR,
    APP_DESCRIPTION,
    APP_DISPLAY_NAME,
    APP_NAME,
    APP_VERSION,
    APP_VERSION_TUPLE,
)


def build_icon(output_ico: str) -> None:
    """Render a crisp 256x256 icon and save multi-resolution ICO."""
    size = 512
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Rounded dark slate background
    pad = 24
    draw.rounded_rectangle(
        [pad, pad, size - pad, size - pad],
        radius=96,
        fill=(13, 17, 23, 255),
        outline=(48, 54, 61, 255),
        width=8,
    )

    # Accent top-right glow bar / header accent
    draw.rounded_rectangle(
        [96, 86, 416, 426],
        radius=36,
        fill=(22, 27, 34, 255),
        outline=(56, 139, 253, 255),
        width=14,
    )

    # Folded corner accent
    draw.polygon([(332, 86), (416, 170), (332, 170)], fill=(56, 139, 253, 255))

    # Continuous lines representing zero-break document
    line_specs = [
        (144, 152, 296, 174, (88, 166, 255, 255)),
        (144, 212, 368, 232, (230, 237, 243, 255)),
        (144, 266, 368, 286, (230, 237, 243, 255)),
        (144, 320, 320, 340, (139, 148, 158, 255)),
        (144, 366, 280, 384, (63, 185, 80, 255)),
    ]
    for x1, y1, x2, y2, color in line_specs:
        draw.rounded_rectangle([x1, y1, x2, y2], radius=8, fill=color)

    os.makedirs(os.path.dirname(output_ico), exist_ok=True)
    sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    img.save(output_ico, format="ICO", sizes=sizes)


def write_version_info(output_path: str, original_filename: str, internal_name: str) -> None:
    """Write PyInstaller VSVersionInfo file for Windows executable metadata."""
    v = APP_VERSION_TUPLE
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
          StringStruct(u'FileVersion', u'{APP_VERSION}.0'),
          StringStruct(u'InternalName', u'{internal_name}'),
          StringStruct(u'LegalCopyright', u'Copyright (c) 2026 {APP_AUTHOR}. MIT License.'),
          StringStruct(u'OriginalFilename', u'{original_filename}'),
          StringStruct(u'ProductName', u'{APP_DISPLAY_NAME}'),
          StringStruct(u'ProductVersion', u'{APP_VERSION}.0')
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
    build_icon(os.path.join(ROOT_DIR, "assets", "icon.ico"))
    write_version_info(
        os.path.join(ROOT_DIR, "packaging", "version_info_gui.txt"),
        f"{APP_NAME}.exe",
        APP_NAME,
    )
    write_version_info(
        os.path.join(ROOT_DIR, "packaging", "version_info_cli.txt"),
        "continuousmark-cli.exe",
        "continuousmark-cli",
    )
    print("Generated assets/icon.ico and packaging/version_info_*.txt")
