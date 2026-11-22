"""Build a self-contained greeting card with offline access to its license notices."""
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    page = (ROOT / "index.html").read_text(encoding="utf-8")
    marker = "<!-- OFFLINE_NOTICES -->"
    if page.count(marker) != 1 or page.count("</body>") != 1:
        raise ValueError("Unexpected page format")
    files = [ROOT / n for n in ("NOTICE", "THIRD_PARTY.md", "LICENSE", "hand-tracking/LICENSE.txt")]
    files.extend(sorted((ROOT / "licenses").glob("*.txt")))
    notes = []
    for source in files:
        title = escape(source.relative_to(ROOT).as_posix())
        body = escape(source.read_text(encoding="utf-8"))
        notes.append(f"<details><summary>{title}</summary><pre style='white-space:pre-wrap;overflow-wrap:anywhere'>{body}</pre></details>")
    page = page.replace(marker, "<details><summary>离线阅读全部许可证</summary>" + "".join(notes) + "</details>")
    scripts = []
    for name in ("vision", "simd", "basic"):
        code = (ROOT / "hand-tracking" / f"{name}.js").read_text(encoding="utf-8")
        if "</script" in code.lower():
            raise ValueError(f"Embedded asset {name} contains an HTML end tag")
        scripts.append(f'<script type="text/plain" id="hand-asset-{name}">\n{code}\n</script>')
    page = page.replace("</body>", "\n".join(scripts) + "\n</body>")
    out = ROOT / "dist" / "starlit-christmas-tree.html"
    out.parent.mkdir(exist_ok=True)
    out.write_bytes(page.encode("utf-8"))
    print(f"{out.name} ({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
