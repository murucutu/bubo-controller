"""Synchronize embedded SVG templates; check by default, write explicitly."""
import argparse
import re
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "index.html"
LAYOUTS = ("xbox", "arcade")

def normalize(s):
    return re.sub(r">\s+<", "><", re.sub(r"<!--[\s\S]*?-->", "", s)).strip()

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    html = HTML.read_text(encoding="utf-8")
    updated = html
    mismatches = []
    for name in LAYOUTS:
        raw = (ROOT / "masks" / "controllers" / (name + ".svg")).read_text(encoding="utf-8")
        svg = raw[raw.index("<svg"):].strip()
        root = ET.fromstring(svg)
        if root.attrib.get("viewBox") != "0 0 640 216":
            raise ValueError(f"{name}: unexpected canvas")
        pattern = rf'(<template id="svg-{name}">)([\s\S]*?)(</template>)'
        matches = list(re.finditer(pattern, updated))
        if len(matches) != 1:
            raise ValueError(f"{name}: expected one template")
        match = matches[0]
        if normalize(match[2]) != normalize(svg):
            mismatches.append(name)
            updated = updated[:match.start(2)] + svg + updated[match.end(2):]
    if mismatches and a.write:
        HTML.write_text(updated, encoding="utf-8")
    elif mismatches:
        raise SystemExit("SVG drift: " + ", ".join(mismatches) + "; review before --write")
    print("SVG check:", ", ".join(mismatches) if mismatches else "OK")

if __name__ == "__main__":
    main()
