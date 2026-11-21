from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output" / "png"
OUT.mkdir(parents=True, exist_ok=True)

# Área frontal segura do gabarito: 337,8 x 171 pt = 119,2 x 60,3 mm.
# Em 300 dpi, isso corresponde a 1408 x 713 px.
WIDTH = 1408
HEIGHT = 713
DPI = (300, 300)

SCRIPT_FONT = r"C:\Windows\Fonts\segoescb.ttf"
SANS_FONT = r"C:\Windows\Fonts\segoeuib.ttf"
HANDLE = "@geovision.a1"
WHITE = (255, 255, 255, 255)

DESIGNS = [
    ("olhar_atento", ["olhar atento."], 43),
    ("pega_a_visao", ["pega a visão."], 43),
    ("consciencia_tambem_e_tendencia", ["consciência também", "é tendência."], 35),
]


def font_px(points):
    return round(points * 300 / 72)


def fit_script(draw, lines, max_points, max_width):
    size = font_px(max_points)
    while size > font_px(15):
        font = ImageFont.truetype(SCRIPT_FONT, size=size)
        widths = [draw.textbbox((0, 0), line, font=font)[2] for line in lines]
        if max(widths) <= max_width:
            return font
        size -= 1
    return font


def make_lettering(slug, lines, max_points):
    image = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    script = fit_script(draw, lines, max_points, round(WIDTH * 0.91))
    handle_font = ImageFont.truetype(SANS_FONT, size=font_px(13.5))

    line_boxes = [draw.textbbox((0, 0), line, font=script) for line in lines]
    line_heights = [box[3] - box[1] for box in line_boxes]
    line_gap = max(2, round(script.size * 0.02))
    handle_box = draw.textbbox((0, 0), HANDLE, font=handle_font)
    handle_height = handle_box[3] - handle_box[1]
    handle_gap = font_px(12)
    total_height = sum(line_heights) + line_gap * (len(lines) - 1) + handle_gap + handle_height
    cursor_y = round((HEIGHT - total_height) / 2)

    for line, box, line_height in zip(lines, line_boxes, line_heights):
        # Compensa o offset vertical interno da fonte para centralizar pelo desenho real.
        draw.text((WIDTH / 2, cursor_y - box[1]), line, font=script, fill=WHITE, anchor="ma")
        cursor_y += line_height + line_gap

    cursor_y += handle_gap
    draw.text((WIDTH / 2, cursor_y - handle_box[1]), HANDLE, font=handle_font, fill=WHITE, anchor="ma")

    target = OUT / f"lettering_bone_{slug}_branco_300dpi.png"
    image.save(target, dpi=DPI, optimize=True)
    return target


if __name__ == "__main__":
    for design in DESIGNS:
        print(make_lettering(*design))
