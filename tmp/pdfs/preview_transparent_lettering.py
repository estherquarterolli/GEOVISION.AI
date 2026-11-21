from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parents[2]
source = root / "output" / "png"
target = root / "tmp" / "pdfs" / "transparent-previews"
target.mkdir(parents=True, exist_ok=True)

for path in sorted(source.glob("lettering_bone_*_branco_300dpi.png")):
    lettering = Image.open(path)
    background = Image.new("RGB", lettering.size, "#102A49")
    background.paste(lettering, mask=lettering.getchannel("A"))
    background.save(target / f"{path.stem}_preview.jpg", quality=92)
