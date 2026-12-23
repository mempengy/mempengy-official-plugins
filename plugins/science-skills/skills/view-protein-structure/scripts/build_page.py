#!/usr/bin/env python3
"""Build one self-contained HTML page that shows a protein structure in Mol*.

Usage: build_page.py STRUCTURE -o OUTPUT.html [--title TITLE]

STRUCTURE is a .cif, .mmcif, .bcif, .pdb, .ent, .pdbqt, .sdf, .mol, .mol2,
.xyz or .gro file, optionally gzipped.

Standard library only. Makes no network requests.
"""
import argparse
import base64
import gzip
import html
import json
import re
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
# File extension -> (Mol* format, whether the file is binary).
FORMATS = {
    ".cif": ("mmcif", False), ".mmcif": ("mmcif", False), ".bcif": ("mmcif", True),
    ".pdb": ("pdb", False), ".ent": ("pdb", False), ".pdbqt": ("pdbqt", False),
    ".sdf": ("sdf", False), ".mol": ("mol", False), ".mol2": ("mol2", False),
    ".xyz": ("xyz", False), ".gro": ("gro", False),
}
# show_frame refuses anything larger.
MAX_PAGE_BYTES = 25 * 1024 * 1024


def fail(message):
    sys.exit(f"error: {message}")


def read_structure(path):
    """Return (raw bytes, Mol* format, is binary)."""
    suffixes = [s.lower() for s in path.suffixes]
    zipped = bool(suffixes) and suffixes[-1] == ".gz"
    if zipped:
        suffixes.pop()
    extension = suffixes[-1] if suffixes else ""
    if extension not in FORMATS:
        fail(f"unsupported file type '{extension}'; use one of {', '.join(FORMATS)}")
    try:
        data = path.read_bytes()
        if zipped:
            data = gzip.decompress(data)
    except (OSError, EOFError) as e:
        fail(f"cannot read {path}: {e}")
    if not data.strip():
        fail(f"{path} is empty")
    fmt, binary = FORMATS[extension]
    return data, fmt, binary


def inline_script(code):
    """Keep the viewer from closing or confusing its own <script> element."""
    return re.sub(r"<(?=/script|script|!--)", r"\\x3C", code, flags=re.IGNORECASE)


def page(title, label, data, fmt, binary, script, style):
    structure = json.dumps({
        "data": base64.b64encode(data).decode("ascii"),
        "format": fmt,
        "binary": binary,
        "label": label,
    }).replace("<", "\\u003c")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>{style}</style>
<style>
html, body {{ margin: 0; height: 100%; overflow: hidden; background: #fff; }}
#viewer {{ position: relative; width: 100%; height: 100%; }}
#viewer .msp-layout-standard {{ border: none; }}
#error {{ position: absolute; z-index: 1000; top: 8px; left: 8px; color: #b00020; font: 14px system-ui, sans-serif; }}
</style>
</head>
<body>
<div id="error" role="alert"></div>
<div id="viewer"></div>
<script type="application/json" id="structure">{structure}</script>
<script>{script}</script>
<script>
(async () => {{
  const input = JSON.parse(document.getElementById('structure').textContent);
  const bytes = Uint8Array.from(atob(input.data), (c) => c.charCodeAt(0));
  const viewer = await molstar.Viewer.create('viewer', {{
    layoutIsExpanded: false,
    layoutShowControls: false,
    layoutShowLog: false,
    viewportShowExpand: false,
    volumeStreamingDisabled: true,
  }});
  await viewer.loadStructureFromData(input.binary ? bytes : new TextDecoder().decode(bytes), input.format, {{ dataLabel: input.label }});
  // Mol* logs a parse failure rather than throwing it.
  if (!viewer.plugin.managers.structure.hierarchy.current.structures.length) {{
    throw new Error('no structure was found in ' + input.label);
  }}
}})().catch((e) => {{
  document.getElementById('error').textContent = 'The structure could not be shown: ' + e.message;
}});
</script>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("structure", type=Path)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("--title")
    args = parser.parse_args()

    data, fmt, binary = read_structure(args.structure)
    title = args.title or f"Protein structure: {args.structure.name}"
    result = page(title, args.structure.name, data, fmt, binary,
                  inline_script((ASSETS / "molstar.js").read_text(encoding="utf-8")),
                  (ASSETS / "molstar.css").read_text(encoding="utf-8")).encode("utf-8")
    if len(result) > MAX_PAGE_BYTES:
        fail(f"the page would be {len(result) / 1024 / 1024:.1f} MB, over show_frame's 25 MB limit; "
             "use the BinaryCIF (.bcif) file or keep fewer chains")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(result)
    print(f"wrote {args.output}: {fmt}{' (binary)' if binary else ''}, {len(result) / 1024 / 1024:.1f} MB")


if __name__ == "__main__":
    main()
