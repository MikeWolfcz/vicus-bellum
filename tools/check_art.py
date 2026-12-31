"""Verify every sprite frame, including directions inside horizontal strips."""
import json
import re
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parents[1]
html = (root / "index.html").read_text()
manifest = json.loads((root / "assets/buildings/manifest.json").read_text())
assert manifest == json.loads(re.search(r"const SPRITE_MANIFEST=(.*?);", html).group(1))
assert set(manifest) == {p.stem for p in (root / "assets/buildings").glob("*.png")}
static = {"tree_oak", "tree_pine", "tree_autumn", "stone", "gold", "berries"}
large = {"cavalry", "barbCavalry", "ballista", "ram", "barbRam"}
frames = 0
for folder, expected in (("buildings", 15), ("nature", 12), ("units", 71)):
    paths = sorted((root / "assets" / folder).glob("*.png"))
    assert len(paths) == expected, (folder, len(paths))
    for path in paths:
        name = path.stem
        size, count = (256 if name.split("_")[0] in large else 192), 5
        if folder == "buildings":
            size, count = 512, 1
        elif name in static:
            size, count = 384, 1
        with Image.open(path) as image:
            assert image.size == (size * count, size), (path, image.size)
            alpha = image.convert("RGBA").getchannel("A")
            for col in range(count):
                frame = alpha.crop((size * col, 0, size * (col + 1), size))
                bounds = frame.getbbox()
                assert bounds and frame.getextrema()[1] == 255, (name, col, "empty")
                x0, y0, x1, y1 = bounds
                assert min(x0, y0, size - x1, size - y1) >= 2, (name, col, bounds)
                frames += 1
    print(folder, len(paths), "OK")
print(frames, "frames OK")
