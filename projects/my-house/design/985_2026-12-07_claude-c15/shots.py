"""3d.html, and still pictures of the 3D model taken from it with headless Chrome.

3d.html is ONE file that opens offline (from file:// and inside the <iframe> of index.html): the viewer template with the model
and the three.js library written into it. The library files are in vendor/ (see vendor/README.md); write_page checks each
against the sha256 below before it writes them into the page.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CHROME = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
# three.js 0.187.0 (MIT): file -> sha256. The same table is in vendor/README.md.
VENDOR = {
    "three.core.min.js": "60880f0fd017e6ad08a80c2f0f7015c336ba0a5b6dbdde733b9272ca89eb95e2",
    "three.module.min.js": "49bfc58c4097915b4fcf08ed1ee245c0da687f02d35908f38266dbd3d5324ac2",
    "OrbitControls.js": "e7fca2fe9e7670a828af9b28084669a5909445b7f36f1f26cee9bf8f2961c32c",
    "LineSegmentsGeometry.js": "471f0a954a0c9c59d3d151392f424142a9164a722802f63b371971378a84a1b1",
    "LineMaterial.js": "5f4ba22891c54d50a51e8bab6c648399e919e6832c0d03060fbe1ec7c771a93f",
    "LineSegments2.js": "fcbc20f576e88343cea12131f49b7003d7ab44ede422fcb694e567456022f7a0",
}
SHOTS = [
    ("house-se", "mode=house&view=se"),
    ("house-south", "mode=house&view=south&names=0"),
    ("house-east", "mode=house&view=east&names=0"),
    ("house-road", "mode=house&view=road&names=0"),
    ("field", "mode=field&view=se"),
    ("field-top", "mode=field&view=top"),
    ("dig", "mode=dig&view=high"),
    # C15 (stmt-066): what stands on what, one floor at a time; "structure" is the default floor (the main floor)
    ("structure", "mode=structure&view=sup"),
    ("structure-road", "mode=structure&floor=road&view=sup"),
    ("structure-main", "mode=structure&floor=main&view=sup"),
    ("structure-lower", "mode=structure&floor=lower&view=sup"),
    # C14 (stmt-056): each floor alone, close, with nothing above it; and the stair and lift through all floors
    ("open-road", "mode=road&view=floor"),
    ("open-main", "mode=main&view=floor"),
    ("open-lower", "mode=lower&view=floor"),
    ("stair", "mode=stair&view=core"),
    ("stair-nw", "mode=stair&view=core2"),
    ("stair-road", "mode=road&view=stairtop"),
    ("stair-main", "mode=main&view=stairtop"),
    ("stair-lower", "mode=lower&view=stairtop"),
    # C15: standing in the model, eye 1.6 m above the floor
    ("eye-road-stair", "mode=house&view=eye-road-stair&names=0"),
    ("eye-garden-stair", "mode=house&view=eye-garden-stair&names=0"),
    ("eye-stair-foot", "mode=lower&view=eye-stair-foot&names=0"),
    ("eye-porch", "mode=house&view=eye-porch&names=0"),
]


def _inline(text: str) -> str:
    """JSON that is safe inside a <script> block: no "<" can close the block or open a comment."""
    return text.replace("<", "\\u003c")


def vendor_sources(here: Path) -> dict[str, str]:
    """The library files, each checked against its recorded sha256."""
    out = {}
    for name, sha in VENDOR.items():
        data = (here / "vendor" / name).read_bytes()
        got = hashlib.sha256(data).hexdigest()
        if got != sha:
            raise ValueError(f"vendor/{name}: sha256 {got} is not the recorded {sha}")
        out[name] = data.decode("utf-8")
    return out


def write_page(here: Path, model: dict) -> None:
    """3d.html = the viewer template with the model and the library inlined, so it opens offline from one file."""
    page = (here / "viewer_template.html").read_text()
    for token in ("/*MODEL*/", "/*VENDOR*/"):
        if page.count(token) != 1:
            raise ValueError(f"viewer_template.html must hold the token {token} exactly once")
    page = page.replace("/*VENDOR*/", _inline(json.dumps(vendor_sources(here), separators=(",", ":"))))
    page = page.replace("/*MODEL*/", _inline(json.dumps(model, separators=(",", ":"), ensure_ascii=False)))
    (here / "3d.html").write_text(page)


def _shot(here: Path, name: str, args: str, gpu: bool) -> bool:
    png = here / "views" / f"{name}.png"
    png.unlink(missing_ok=True)
    flags = [] if gpu else ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
    try:
        subprocess.run([str(CHROME), "--headless=new", *flags, "--hide-scrollbars", "--window-size=1600,1000",
                        "--virtual-time-budget=9000", f"--screenshot={png}", f"file://{here / '3d.html'}#{args}&shot=1"],
                       check=False, capture_output=True, timeout=180)
    except subprocess.TimeoutExpired:
        return False
    return png.exists() and png.stat().st_size > 20_000


def take(here: Path, only: list[str] | None = None) -> list[str]:
    """Write views/<name>.png for every shot; returns the names written ([] without Chrome).

    Each picture is its own headless Chrome, four at a time, drawn by the graphics card; a picture that fails that way is
    taken again in software (SwiftShader).
    """
    if not CHROME.exists():
        return []
    (here / "views").mkdir(exist_ok=True)
    todo = [(name, args) for name, args in SHOTS if not only or name in only]

    def one(item) -> str | None:
        name, args = item
        return name if (_shot(here, name, args, gpu=True) or _shot(here, name, args, gpu=False)) else None

    with ThreadPoolExecutor(max_workers=4) as pool:
        return [name for name in pool.map(one, todo) if name]


if __name__ == "__main__":
    import sys

    print(take(Path(__file__).resolve().parent, sys.argv[1:] or None))
