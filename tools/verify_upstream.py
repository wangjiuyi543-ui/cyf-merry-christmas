"""Verify the distributed models and embedded MediaPipe files against pinned upstream downloads."""
import base64
import hashlib
import io
import re
import tarfile
from http.client import IncompleteRead
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.10.22-rc.20250304"


def download(url, expected):
    request = Request(url, headers={"User-Agent": "starlit-christmas-tree/1.0", "Accept-Encoding": "identity"})
    for attempt in range(3):
        try:
            with urlopen(request, timeout=60) as response:
                data = response.read()
            break
        except (IncompleteRead, TimeoutError, URLError):
            if attempt == 2:
                raise
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Unexpected upstream digest: {url}")
    return data


def compare(label, local, upstream):
    if local != upstream:
        raise ValueError(f"{label} differs from the upstream file")
    print(f"OK  {label}")


def field(script, name):
    match = re.search(rb'\b' + name + rb':"([A-Za-z0-9+/=]+)"', script)
    if not match:
        raise ValueError(f"Missing encoded field {name!r}")
    return base64.b64decode(match[1], validate=True)


def main():
    for model, digest in (
        ("santa", "1fc8fed311e13e6617b52a6e3f3a8d499fa1ab9049c0d6c47b8146c11ce3c6f9"),
        ("reindeer", "81530c28c8328400d00a6a9a870eee2645c040b603d99c10610841af93e37f8c"),
    ):
        data = download(f"https://tevy.dev/models/{model}/v1/lod1.glb", digest)
        compare(model, (ROOT / "src" / "convoy" / "models" / f"{model}.glb").read_bytes(), data)
    files = ROOT / "hand-tracking"
    vision = (files / "vision.js").read_bytes().replace(b"\r\n", b"\n")
    weights = download("https://storage.googleapis.com/mediapipe-models/gesture_recognizer/"
                       "gesture_recognizer/float16/1/gesture_recognizer.task",
                       "97952348cf6a6a4915c2ea1496b4b37ebabc50cbbf80571435643c455f2b0482")
    compare("gesture_recognizer.task", field(vision, b"model"), weights)
    tar = download(f"https://registry.npmjs.org/@mediapipe/tasks-vision/-/tasks-vision-{VERSION}.tgz",
                   "22394f64b4ad92d1e97a586ea08002d73735a390b726af40beac9bb3b0cc6563")
    with tarfile.open(fileobj=io.BytesIO(tar), mode="r:gz") as package:
        core = package.extractfile("package/vision_bundle.cjs").read().partition(b"//# sourceMappingURL")[0].strip()
        if not core or vision.count(core) != 1:
            raise ValueError("Unexpected MediaPipe JS core")
        print("OK  MediaPipe JS core")
        for variant, upstream in (("simd", "wasm_internal"), ("basic", "wasm_nosimd_internal")):
            script = (files / f"{variant}.js").read_bytes()
            for key, ext in ((b"loader", "js"), (b"binary", "wasm")):
                name = f"package/wasm/vision_{upstream}.{ext}"
                compare(name, field(script, key), package.extractfile(name).read())


if __name__ == "__main__":
    main()
