from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import CMYKColor, HexColor, white
from reportlab.lib.utils import ImageReader
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output" / "pdf"
OUT.mkdir(parents=True, exist_ok=True)

TEMPLATE = Path(r"C:\Users\Usuário\Downloads\20250704_BonéPersonalizadoemTecido_v1_1.pdf")
TEMPLATE_PNG = ROOT / "tmp" / "pdfs" / "bone-template" / "page-1.png"

PAGE_W, PAGE_H = (float(v) for v in PdfReader(str(TEMPLATE)).pages[0].mediabox[2:])

# Coordenadas da área de segurança frontal, medidas no gabarito enviado.
SAFE_X, SAFE_Y, SAFE_W, SAFE_H = 691.2, 470.5, 337.8, 171.0

FONT_SCRIPT = "SegoeScriptBold"
FONT_SANS = "SegoeUIBold"
pdfmetrics.registerFont(TTFont(FONT_SCRIPT, r"C:\Windows\Fonts\segoescb.ttf"))
pdfmetrics.registerFont(TTFont(FONT_SANS, r"C:\Windows\Fonts\segoeuib.ttf"))

CREAM = CMYKColor(0, 0.055, 0.16, 0.035, alpha=1)
NAVY = HexColor("#102A49")
HANDLE = "@geovision.a1"

DESIGNS = [
    {
        "slug": "olhar_atento",
        "lines": ["olhar atento."],
        "max_size": 43,
    },
    {
        "slug": "pega_a_visao",
        "lines": ["pega a visão."],
        "max_size": 43,
    },
    {
        "slug": "consciencia_tambem_e_tendencia",
        "lines": ["consciência também", "é tendência."],
        "max_size": 35,
    },
]


def fitted_size(lines, max_width, max_size):
    size = float(max_size)
    while size > 15:
        if max(pdfmetrics.stringWidth(line, FONT_SCRIPT, size) for line in lines) <= max_width:
            return size
        size -= 0.25
    return size


def draw_lockup(c, design, x, y, w, h, dark_background=False):
    color = CREAM
    c.setFillColor(color)

    lines = design["lines"]
    scale = w / SAFE_W
    phrase_size = fitted_size(lines, w * 0.91, design["max_size"] * scale)
    line_gap = phrase_size * 1.02
    handle_size = 13.5 * scale
    handle_gap = 12 * scale
    handle_h = handle_size
    phrase_h = phrase_size + (len(lines) - 1) * line_gap
    total_h = phrase_h + handle_gap + handle_h
    top_y = y + (h + total_h) / 2 - phrase_size * 0.79

    c.setFont(FONT_SCRIPT, phrase_size)
    for i, line in enumerate(lines):
        c.drawCentredString(x + w / 2, top_y - i * line_gap, line)

    handle_y = top_y - (len(lines) - 1) * line_gap - handle_gap - handle_size
    c.setFont(FONT_SANS, handle_size)
    c.drawCentredString(x + w / 2, handle_y, HANDLE)


def make_production(design):
    target = OUT / f"arte_bone_{design['slug']}.pdf"
    c = canvas.Canvas(str(target), pagesize=(PAGE_W, PAGE_H), pageCompression=1)
    c.setTitle(f"GeoVision.AI - {design['slug'].replace('_', ' ')}")
    c.setAuthor("GeoVision.AI")
    draw_lockup(c, design, SAFE_X, SAFE_Y, SAFE_W, SAFE_H)
    c.showPage()
    c.save()
    return target


def draw_cap_proof(c, design, page_no):
    c.setFillColor(HexColor("#F4F1EA"))
    c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)

    # Cabeçalho da prova, fora da área de produção.
    c.setFillColor(NAVY)
    c.setFont(FONT_SANS, 30)
    c.drawString(90, PAGE_H - 100, f"GEOVISION.AI  |  OPÇÃO {page_no}")
    c.setFont(FONT_SANS, 15)
    c.drawString(90, PAGE_H - 132, "Prova visual - bordado creme sobre boné azul-marinho")

    # Silhueta frontal simplificada do boné.
    cap_x, cap_y, cap_w, cap_h = 465, 205, 1180, 560
    c.setFillColor(NAVY)
    p = c.beginPath()
    p.moveTo(cap_x + 155, cap_y + 145)
    p.curveTo(cap_x + 165, cap_y + 440, cap_x + 350, cap_y + 550, cap_x + cap_w / 2, cap_y + 550)
    p.curveTo(cap_x + cap_w - 350, cap_y + 550, cap_x + cap_w - 165, cap_y + 440, cap_x + cap_w - 155, cap_y + 145)
    p.curveTo(cap_x + cap_w - 390, cap_y + 105, cap_x + 390, cap_y + 105, cap_x + 155, cap_y + 145)
    p.close()
    c.drawPath(p, fill=1, stroke=0)

    # Aba.
    p = c.beginPath()
    p.moveTo(cap_x + 120, cap_y + 160)
    p.curveTo(cap_x + 335, cap_y + 70, cap_x + 800, cap_y + 45, cap_x + cap_w - 30, cap_y + 150)
    p.curveTo(cap_x + 820, cap_y + 30, cap_x + 340, cap_y + 15, cap_x + 120, cap_y + 160)
    p.close()
    c.setFillColor(HexColor("#0C223D"))
    c.drawPath(p, fill=1, stroke=0)

    # Costuras discretas.
    c.setStrokeColor(HexColor("#294766"))
    c.setLineWidth(4)
    c.line(cap_x + cap_w / 2, cap_y + 540, cap_x + cap_w / 2, cap_y + 150)
    c.circle(cap_x + cap_w / 2, cap_y + 555, 17, fill=0, stroke=1)

    art_w, art_h = 560, 225
    art_x = cap_x + (cap_w - art_w) / 2
    art_y = cap_y + 230
    draw_lockup(c, design, art_x, art_y, art_w, art_h, dark_background=True)

    c.setFillColor(NAVY)
    c.setFont(FONT_SANS, 13)
    c.drawRightString(PAGE_W - 90, 65, "Arte vetorial em CMYK | gabarito removido nos arquivos de produção")


def make_proof():
    target = OUT / "prova_visual_bones_geovision.pdf"
    c = canvas.Canvas(str(target), pagesize=(PAGE_W, PAGE_H), pageCompression=1)
    c.setTitle("Prova visual - bonés GeoVision.AI")
    c.setAuthor("GeoVision.AI")
    for idx, design in enumerate(DESIGNS, 1):
        draw_cap_proof(c, design, idx)
        c.showPage()
    c.save()
    return target


if __name__ == "__main__":
    outputs = [make_production(d) for d in DESIGNS]
    outputs.append(make_proof())
    for output in outputs:
        print(output)
