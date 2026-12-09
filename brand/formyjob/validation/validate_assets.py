import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image, ImageChops


ROOT = Path(__file__).resolve().parents[1]


def image_is_blank(image: Image.Image) -> bool:
    if image.mode == "RGBA":
        alpha = image.getchannel("A")
        if alpha.getextrema()[1] == 0:
            return True
        rgba = image.convert("RGB")
        return ImageChops.difference(rgba, Image.new("RGB", rgba.size, rgba.getpixel((0, 0)))).getbbox() is None
    return False


failures = []
svg_files = sorted(ROOT.rglob("*.svg"))
for path in svg_files:
    try:
        ET.parse(path)
    except ET.ParseError as exc:
        failures.append(f"SVG XML invalid: {path.relative_to(ROOT)}: {exc}")

png_files = sorted(ROOT.rglob("*.png"))
expected_png = {
    "website/social/formyjob-og-1200x630.png": (1200, 630),
    "website/social/formyjob-social-preview.png": (1200, 630),
    "website/favicon/favicon-512.png": (512, 512),
    "website/favicon/apple-touch-icon.png": (180, 180),
    "website/favicon/icon-16.png": (16, 16),
    "website/favicon/icon-32.png": (32, 32),
    "website/favicon/icon-48.png": (48, 48),
    "website/favicon/icon-192.png": (192, 192),
    "website/favicon/icon-512.png": (512, 512),
    "android/background/background-108.png": (108, 108),
    "android/background/background-512.png": (512, 512),
    "android/monochrome/monochrome-512.png": (512, 512),
}

for path in png_files:
    try:
        with Image.open(path) as image:
            image.load()
            rel = path.relative_to(ROOT).as_posix()
            if rel in expected_png and image.size != expected_png[rel]:
                failures.append(f"Unexpected dimensions: {rel}: {image.size}")
            solid_backgrounds = {
                "android/background/background-108.png",
                "android/background/background-512.png",
            }
            if rel not in solid_backgrounds and image_is_blank(image):
                failures.append(f"Blank image: {rel}")
    except Exception as exc:
        failures.append(f"PNG unreadable: {path.relative_to(ROOT)}: {exc}")

ico_files = sorted(ROOT.rglob("*.ico"))
for path in ico_files:
    try:
        with Image.open(path) as image:
            image.load()
    except Exception as exc:
        failures.append(f"ICO unreadable: {path.relative_to(ROOT)}: {exc}")

transparent_files = [
    "logo/png/formyjob-symbol.png",
    "logo/png/formyjob-horizontal-light.png",
    "logo/png/formyjob-stacked.png",
    "logo/png/formyjob-monochrome.png",
]
for rel in transparent_files:
    path = ROOT / rel
    with Image.open(path) as image:
        if image.mode != "RGBA" or image.getchannel("A").getextrema()[0] == 255:
            failures.append(f"Expected transparency missing: {rel}")

report = []
report.append("# FormyJob Asset Validation Report")
report.append("")
report.append(f"- SVG files parsed: {len(svg_files)}")
report.append(f"- PNG files validated: {len(png_files)}")
report.append(f"- ICO files validated: {len(ico_files)}")
report.append(f"- Failures: {len(failures)}")
report.append("")
if failures:
    report.append("## Failures")
    report.append("")
    for failure in failures:
        report.append(f"- {failure}")
else:
    report.append("## Result")
    report.append("")
    report.append("PASS - all available SVG, PNG and ICO assets passed available structural checks.")

(ROOT/"validation/VALIDATION_REPORT.md").write_text("\n".join(report)+"\n", encoding="utf-8")

print("\n".join(report))
raise SystemExit(1 if failures else 0)
