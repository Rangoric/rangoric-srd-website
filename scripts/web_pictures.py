#!/usr/bin/env python3
"""Make the website's copies of the card pictures.

    python3 scripts/web_pictures.py <rangoric-art checkout> <content folder>

Each picture listed in the art's pictures.yaml whose license allows the website is copied to
<content folder>/rangoric-art/pictures/, the path the SRD's notes use. The copy is 300 pixels at most on its long side
(the size the notes show it at) and marked 72 ppi, the most the licenses allow on a web page. The picture's text fields
(Copyright, Title, Source) are kept, since the licenses ask for it. Nothing else from the art repository is copied.
"""

import sys
from pathlib import Path

import yaml
from PIL import Image
from PIL.PngImagePlugin import PngInfo

LONG_SIDE = 300
PPI = 71.98  # PNG stores whole pixels per meter; 72 would be stored as 72.009


def main() -> int:
    art, content = Path(sys.argv[1]), Path(sys.argv[2])
    listing = yaml.safe_load((art / "pictures" / "pictures.yaml").read_text(encoding="utf-8"))
    out = content / "rangoric-art" / "pictures"
    out.mkdir(parents=True, exist_ok=True)
    made = 0
    for entry in listing["pictures"]:
        name = entry["picture"]
        if Path(name).name != name or not name.endswith(".png"):
            sys.exit(f"not a bare PNG file name: {name}")
        if "website" not in listing["licenses"][entry["license"]]["allowed"]:
            print(f"left out, its license doesn't allow the website: {name}")
            continue
        with Image.open(art / "pictures" / name) as picture:
            fields = PngInfo()
            for key, value in picture.text.items():
                fields.add_itxt(key, value)
            if "Copyright" not in picture.text:
                sys.exit(f"no Copyright field: {name}")
            copy = picture.convert("RGBA")
            copy.thumbnail((LONG_SIDE, LONG_SIDE), Image.Resampling.LANCZOS)
            copy.save(out / name, pnginfo=fields, dpi=(PPI, PPI), optimize=True)
        made += 1
    print(f"{made} pictures for the website")
    return 0


if __name__ == "__main__":
    sys.exit(main())
