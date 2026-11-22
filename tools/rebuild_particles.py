"""Compile particle samplers and shaders into the portable WebGL entry point."""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARTICLES = ROOT / "src" / "particles"


def section(text, first, following):
    start = text.index(first)
    return text[start:text.index(following, start)]


def embed(page, name, body):
    begin = f"/* {name} */"
    end = f"/* END_{name} */"
    if page.count(begin) != 1 or page.count(end) != 1:
        raise ValueError(f"Expected one embedded section named {name}")
    before, rest = page.split(begin)
    _, after = rest.split(end)
    return before + begin + "\n" + body.strip() + "\n" + end + after


def main():
    entry = ROOT / "index.html"
    page = entry.read_text(encoding="utf-8")
    shapes = (PARTICLES / "shapes.js").read_text(encoding="utf-8")
    assign = (PARTICLES / "assign-seats.js").read_text(encoding="utf-8")
    # Use exactly the same deterministic needles, lamps and crown as the card.
    # The vertex buffers themselves are unnecessary for this offline matching pass.
    program = "\n".join((
        section(page, "    const tau =", "    function program("),
        "class Packed { push(){} finish(){} }",
        section(page, "    const mesh=new Packed", "    const treeVertexCount="),
        shapes, assign,
        "const cloud=treeForms.makeCloud(needleOrigins,lampOrigins,starSeat);",
        "const seats=assignSeatMaps(treeForms,cloud);",
        "process.stdout.write(Buffer.from(seats.buffer).toString('base64'));",
    ))
    result = subprocess.run(["node", "-"], input=program, encoding="utf-8", capture_output=True)
    if result.returncode:
        raise SystemExit(result.stderr)
    marker = "/* PARTICLE_SEAT_MAPS */"
    if shapes.count(marker) != 1:
        raise ValueError("Seat-map marker missing or duplicated")
    page = embed(page, "SHARED_PARTICLE_FORMS", shapes.replace(marker, result.stdout))
    for name, file in (("SHARED_PARTICLE_FLIGHT", "flight.glsl"), ("SHARED_POINT_FRAGMENT", "points.glsl")):
        page = embed(page, name, (PARTICLES / file).read_text(encoding="utf-8"))
    entry.write_bytes(page.encode("utf-8"))


if __name__ == "__main__":
    main()
