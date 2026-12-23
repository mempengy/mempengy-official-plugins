#!/usr/bin/env python3
"""Build one self-contained HTML page that shows protein features in ProtVista.

Usage: build_page.py INPUT.json -o OUTPUT.html [--title TITLE]

INPUT.json is either an EBI Proteins API /features/{accession} response, or
{"title": ..., "accession": ..., "sequence": "MKT...",
 "features": [{"type", "start", "end", "description", "score", "category", "color"}]}

Standard library only. Makes no network requests.
"""
import argparse
import html
import json
import re
import sys
from pathlib import Path

BUNDLE = Path(__file__).resolve().parent.parent / "assets" / "protvista.bundle.js"

# Proteins API category -> row label, in the order rows are drawn.
CATEGORIES = {
    "MOLECULE_PROCESSING": "Molecule processing",
    "DOMAINS_AND_SITES": "Domains and sites",
    "PTM": "Post-translational modifications",
    "STRUCTURAL": "Structural features",
    "TOPOLOGY": "Topology",
    "SEQUENCE_INFORMATION": "Sequence information",
    "MUTAGENESIS": "Mutagenesis",
    "VARIANTS": "Variants",
}

# Type codes that do not read well as words.
TYPE_LABELS = {
    "SIGNAL": "Signal peptide", "TRANSIT": "Transit peptide", "PROPEP": "Propeptide",
    "INIT_MET": "Initiator methionine", "TOPO_DOM": "Topological domain", "TRANSMEM": "Transmembrane",
    "INTRAMEM": "Intramembrane", "DNA_BIND": "DNA binding", "ZN_FING": "Zinc finger",
    "COILED": "Coiled coil", "COMPBIAS": "Compositional bias", "MOD_RES": "Modified residue",
    "CARBOHYD": "Glycosylation", "DISULFID": "Disulfide bond", "CROSSLNK": "Cross-link",
    "LIPID": "Lipidation", "BINDING": "Binding site", "ACT_SITE": "Active site", "SITE": "Other site",
    "METAL": "Metal binding", "NP_BIND": "Nucleotide binding", "CA_BIND": "Calcium binding",
    "STRAND": "Beta strand", "VAR_SEQ": "Alternative sequence", "VARIANT": "Variant",
    "MUTAGEN": "Mutagenesis", "NON_CONS": "Non-adjacent residues", "NON_TER": "Non-terminal residue",
}


def type_label(kind):
    if kind in TYPE_LABELS:
        return TYPE_LABELS[kind]
    words = kind.replace("_", " ")
    return plain(words.capitalize() if words.isupper() else words)


def fail(message):
    sys.exit(f"error: {message}")


def slug(text):
    return re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_") or "other"


def plain(text):
    """ProtVista reads labels as Markdoc, so strip the characters that start markup."""
    return re.sub(r"[{}<>\[\]*`#|\\]", "", str(text)).strip()


def position(value):
    try:
        return int(str(value))
    except ValueError:
        return None


def read_features(data, length):
    """Return (features, number skipped). Positions are 1-based and inclusive."""
    kept, skipped = [], 0
    for raw in data:
        if not isinstance(raw, dict) or not raw.get("type"):
            fail("every feature needs a 'type'")
        start = position(raw.get("start", raw.get("begin")))
        end = position(raw.get("end"))
        # Unknown positions ("?", "~", "<1") cannot be drawn.
        if start is None or end is None or not 1 <= start <= end <= length:
            skipped += 1
            continue
        feature = {"type": str(raw["type"]), "start": start, "end": end}
        for key in ("description", "color"):
            if raw.get(key):
                feature[key] = str(raw[key])
        if isinstance(raw.get("score"), (int, float)):
            feature["score"] = raw["score"]
        kept.append((str(raw.get("category") or "FEATURES"), feature))
    return kept, skipped


def build_config(sequence, name, features):
    groups = {}
    for category, feature in features:
        groups.setdefault(category, {}).setdefault(feature["type"], []).append(feature)
    order = list(CATEGORIES)
    rows = []
    for category in sorted(groups, key=lambda c: order.index(c) if c in order else len(order)):
        row_id = slug(category).upper()
        tracks = [
            {
                "id": f"{row_id.lower()}_{slug(kind).lower()}",
                "label": type_label(kind),
                "kind": "features",
                "data": {"from": "inline", "format": "json", "inlineData": items},
            }
            for kind, items in groups[category].items()
        ]
        label = CATEGORIES.get(category) or plain(category.replace("_", " ").capitalize())
        rows.append({"id": row_id, "label": label, "tracks": tracks})
    header = re.sub(r"\s+", " ", name)
    return {"version": "1.0", "sequence": f">{header}\n{sequence}", "rows": rows}


def inline_script(code):
    """Keep the bundle from closing or confusing its own <script> element."""
    return re.sub(r"<(?=/script|script|!--)", r"\\x3C", code, flags=re.IGNORECASE)


def page(title, config, bundle):
    data = json.dumps(config).replace("<", "\\u003c")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
body {{ margin: 0; padding: 8px; background: #fff; color: #222; font: 14px system-ui, sans-serif; }}
</style>
</head>
<body>
<div id="viewer"></div>
<script type="application/json" id="config">{data}</script>
<script>{bundle}</script>
<script>
const viewer = document.createElement('protvista-uniprot');
viewer.setAttribute('no-persist-layout', '');
viewer.setAttribute('nostructure', '');
viewer.viewerConfig = JSON.parse(document.getElementById('config').textContent);
document.getElementById('viewer').append(viewer);
</script>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("--title")
    args = parser.parse_args()

    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        fail(f"cannot read {args.input}: {e}")
    if not isinstance(data, dict):
        fail("the input must be a JSON object")
    sequence = re.sub(r"\s+", "", str(data.get("sequence") or "")).upper()
    if not re.fullmatch(r"[A-Z]+", sequence):
        fail("'sequence' must hold the protein's residues as letters")
    if not isinstance(data.get("features"), list):
        fail("'features' must be a list")

    features, skipped = read_features(data["features"], len(sequence))
    if not features:
        fail("no feature has a position inside the sequence")
    name = str(data.get("accession") or data.get("entryName") or "protein")
    title = args.title or str(data.get("title") or f"Protein features: {name}")

    bundle = inline_script(BUNDLE.read_text(encoding="utf-8"))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(page(title, build_config(sequence, name, features), bundle), encoding="utf-8")
    print(f"wrote {args.output}: {len(features)} features, {len(sequence)} residues, "
          f"{skipped} skipped (unknown or out-of-range position)")


if __name__ == "__main__":
    main()
