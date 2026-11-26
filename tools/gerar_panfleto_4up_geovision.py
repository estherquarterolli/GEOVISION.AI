from pathlib import Path

from PIL import Image
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "pdf" / "panfleto-geovision-4-por-folha-a4.pdf"
ASSETS = ROOT / "quiz-totem"
QR_SOURCE = Path(r"C:\Users\Usuário\Downloads\Design sem nome.png")
TEMP = ROOT / "tmp" / "pdfs" / "panfleto-geovision"

W, H = A4
BLUE = HexColor("#075B7A")
BLUE_DARK = HexColor("#063C52")
TEAL = HexColor("#13B8AA")
ORANGE = HexColor("#FF6B00")
INK = HexColor("#16313B")
MUTED = HexColor("#55717B")
PAPER = HexColor("#F7FBFA")
PALE = HexColor("#E8F6F4")
LINE = HexColor("#B9CDCF")


def register_fonts():
    pdfmetrics.registerFont(TTFont("Arial", r"C:\Windows\Fonts\arial.ttf"))
    pdfmetrics.registerFont(TTFont("Arial-Bold", r"C:\Windows\Fonts\arialbd.ttf"))


def prepare_images():
    TEMP.mkdir(parents=True, exist_ok=True)
    qr_out = TEMP / "qr-recortado.png"
    with Image.open(QR_SOURCE) as im:
        rgba = im.convert("RGBA")
        bbox = rgba.getchannel("A").getbbox()
        if not bbox:
            raise ValueError("O QR Code anexado não possui conteúdo visível.")
        rgba.crop(bbox).save(qr_out)

    logo_out = TEMP / "logo-geovision-crop.png"
    with Image.open(ASSETS / "logo.jpg") as logo:
        logo.crop((45, 175, 975, 875)).save(logo_out)
    return qr_out, logo_out


def rounded(c, x, y, w, h, radius, fill, stroke=None, width=1):
    c.setFillColor(fill)
    c.setStrokeColor(stroke or fill)
    c.setLineWidth(width)
    c.roundRect(x, y, w, h, radius, fill=1, stroke=1 if stroke else 0)


def text(c, x, y, value, size, color=INK, font="Arial", align="left"):
    c.setFont(font, size)
    c.setFillColor(color)
    if align == "center":
        c.drawCentredString(x, y, value)
    elif align == "right":
        c.drawRightString(x, y, value)
    else:
        c.drawString(x, y, value)


def fit_image(c, path, x, y, w, h):
    img = ImageReader(str(path))
    iw, ih = img.getSize()
    scale = min(w / iw, h / ih)
    dw, dh = iw * scale, ih * scale
    c.drawImage(img, x + (w - dw) / 2, y + (h - dh) / 2, dw, dh, mask="auto")


def crop_mark(c, x, y, horizontal=True):
    c.setStrokeColor(HexColor("#789195"))
    c.setLineWidth(0.45)
    length = 4 * mm
    gap = 1.2 * mm
    if horizontal:
        c.line(x - gap - length, y, x - gap, y)
        c.line(x + gap, y, x + gap + length, y)
    else:
        c.line(x, y - gap - length, x, y - gap)
        c.line(x, y + gap, x, y + gap + length)


def draw_step(c, x, y, number, label):
    c.setFillColor(ORANGE)
    c.circle(x, y, 6.2, fill=1, stroke=0)
    text(c, x, y - 2.7, str(number), 7.2, white, "Arial-Bold", "center")
    text(c, x + 9, y - 2.4, label, 6.8, BLUE_DARK, "Arial-Bold")


def icon_instagram(c, cx, cy):
    c.setLineWidth(2.2)
    c.setStrokeColor(HexColor("#C13584"))
    c.roundRect(cx - 9, cy - 9, 18, 18, 5, fill=0, stroke=1)
    c.setStrokeColor(HexColor("#F56040"))
    c.circle(cx, cy, 4.2, fill=0, stroke=1)
    c.setFillColor(HexColor("#FCAF45"))
    c.circle(cx + 5, cy + 5, 1.5, fill=1, stroke=0)


def icon_gmail(c, cx, cy):
    c.setStrokeColor(HexColor("#EA4335"))
    c.setLineWidth(2.2)
    c.line(cx - 9, cy + 7, cx, cy)
    c.line(cx, cy, cx + 9, cy + 7)
    c.line(cx - 9, cy + 7, cx - 9, cy - 7)
    c.line(cx + 9, cy + 7, cx + 9, cy - 7)
    c.setStrokeColor(HexColor("#4285F4"))
    c.line(cx - 9, cy - 7, cx - 2, cy - 1)
    c.setStrokeColor(HexColor("#34A853"))
    c.line(cx + 9, cy - 7, cx + 2, cy - 1)


def icon_whatsapp(c, cx, cy):
    green = HexColor("#25D366")
    c.setFillColor(green)
    c.circle(cx, cy + 1, 10, fill=1, stroke=0)
    p = c.beginPath()
    p.moveTo(cx - 6, cy - 6)
    p.lineTo(cx - 9, cy - 12)
    p.lineTo(cx - 2, cy - 8)
    p.close()
    c.drawPath(p, fill=1, stroke=0)
    c.setStrokeColor(white)
    c.setLineWidth(2)
    p = c.beginPath()
    p.moveTo(cx - 4, cy + 5)
    p.curveTo(cx - 2, cy - 1, cx + 1, cy - 4, cx + 6, cy - 5)
    c.drawPath(p, fill=0, stroke=1)


def draw_flyer(c, x, y, w, h, qr_path, logo_path):
    c.saveState()
    c.setFillColor(white)
    c.setStrokeColor(LINE)
    c.setLineWidth(0.55)
    c.roundRect(x, y, w, h, 10, fill=1, stroke=1)

    # Cabeçalho escuro e identidade do projeto em destaque
    rounded(c, x, y + h - 67, w, 67, 10, BLUE_DARK)
    rounded(c, x + 12, y + h - 56, 42, 42, 12, white)
    fit_image(c, logo_path, x + 16, y + h - 51, 34, 32)
    text(c, x + 63, y + h - 31, "GEOVISION.AI", 14.2, white, "Arial-Bold")
    text(c, x + 64, y + h - 46, "Tecnologia que ajuda a enxergar riscos", 5.6, HexColor("#99E5DE"))
    rounded(c, x + w - 72, y + h - 53, 60, 36, 10, white)
    fit_image(c, ASSETS / "jcc-logo.webp", x + w - 68, y + h - 49, 52, 28)

    # Apresentação editorial
    c.setFillColor(ORANGE)
    c.rect(x + 12, y + h - 104, 4, 25, fill=1, stroke=0)
    text(c, x + 25, y + h - 87, "UMA FOTO PODE", 13.4, BLUE_DARK, "Arial-Bold")
    text(c, x + 25, y + h - 101, "REVELAR MUITO.", 13.4, BLUE_DARK, "Arial-Bold")
    text(c, x + 12, y + h - 122, "O GeoVision.AI usa inteligência artificial para analisar", 6.2, MUTED)
    text(c, x + 12, y + h - 131, "fotos de rachaduras, indicar o nível de atenção e", 6.2, MUTED)
    text(c, x + 12, y + h - 140, "organizar os registros em um mapa.", 6.2, MUTED)

    # Fluxo compacto do sistema
    rounded(c, x + 10, y + h - 181, w - 20, 29, 8, PALE)
    labels = [(x + 48, "FOTO"), (x + w / 2, "ANÁLISE"), (x + w - 48, "MAPA")]
    for cx, label in labels:
        c.setFillColor(ORANGE if label == "ANÁLISE" else TEAL)
        c.circle(cx, y + h - 166, 5, fill=1, stroke=0)
        text(c, cx, y + h - 176, label, 5.8, BLUE_DARK, "Arial-Bold", "center")
    c.setStrokeColor(LINE)
    c.setLineWidth(1.2)
    c.line(x + 58, y + h - 166, x + w / 2 - 10, y + h - 166)
    c.line(x + w / 2 + 10, y + h - 166, x + w - 58, y + h - 166)

    # Área de contato, em composição assimétrica
    qr_size = 84
    qr_x = x + 12
    qr_y = y + 83
    rounded(c, qr_x - 4, qr_y - 4, qr_size + 8, qr_size + 8, 10, PAPER)
    c.drawImage(ImageReader(str(qr_path)), qr_x, qr_y, qr_size, qr_size, mask="auto")
    text(c, qr_x + qr_size / 2, qr_y - 12, "APONTE A CÂMERA", 6.2, BLUE_DARK, "Arial-Bold", "center")

    # WhatsApp logo e número imediatamente sob o QR
    icon_whatsapp(c, qr_x + 10, y + 58)
    text(c, qr_x + 25, y + 57, "(21) 98077-2320", 7.4, BLUE_DARK, "Arial-Bold")

    contact_x = x + 114
    text(c, contact_x, y + 170, "FALE COMIGO", 8.8, TEAL, "Arial-Bold")
    icon_instagram(c, contact_x + 9, y + 143)
    text(c, contact_x + 25, y + 146, "Instagram", 5.5, MUTED, "Arial-Bold")
    text(c, contact_x + 25, y + 135, "@ESTHERQUARTEROLLI.S", 6.7, BLUE_DARK, "Arial-Bold")
    icon_gmail(c, contact_x + 9, y + 105)
    text(c, contact_x + 25, y + 108, "Gmail", 5.5, MUTED, "Arial-Bold")
    text(c, contact_x + 25, y + 97, "ESTHERQUARTEROLLII", 6.4, BLUE_DARK, "Arial-Bold")
    text(c, contact_x + 25, y + 87, "@GMAIL.COM", 6.4, BLUE_DARK, "Arial-Bold")
    text(c, contact_x, y + 65, "Em emergência, ligue 199", 5.7, ORANGE, "Arial-Bold")

    # Assinaturas institucionais
    fit_image(c, ASSETS / "parceiros.png", x + 27, y + 11, w - 54, 29)
    c.restoreState()


def make_pdf():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    register_fonts()
    qr_path, logo_path = prepare_images()

    c = canvas.Canvas(str(OUT), pagesize=A4)
    c.setTitle("Panfleto GeoVision - 4 por folha A4")
    c.setAuthor("GeoVision")
    c.setFillColor(white)
    c.rect(0, 0, W, H, fill=1, stroke=0)

    margin_x = 8 * mm
    margin_y = 8 * mm
    gutter_x = 4 * mm
    gutter_y = 4 * mm
    fw = (W - 2 * margin_x - gutter_x) / 2
    fh = (H - 2 * margin_y - gutter_y) / 2

    positions = [
        (margin_x, H - margin_y - fh),
        (margin_x + fw + gutter_x, H - margin_y - fh),
        (margin_x, margin_y),
        (margin_x + fw + gutter_x, margin_y),
    ]
    for fx, fy in positions:
        draw_flyer(c, fx, fy, fw, fh, qr_path, logo_path)

    # Marcas de corte no centro das canaletas
    mid_x = W / 2
    mid_y = H / 2
    crop_mark(c, mid_x, margin_y - 1.5 * mm, horizontal=False)
    crop_mark(c, mid_x, H - margin_y + 1.5 * mm, horizontal=False)
    crop_mark(c, margin_x - 1.5 * mm, mid_y, horizontal=True)
    crop_mark(c, W - margin_x + 1.5 * mm, mid_y, horizontal=True)
    c.setStrokeColor(HexColor("#D4DFE0"))
    c.setLineWidth(0.35)
    c.setDash(2, 3)
    c.line(mid_x, margin_y, mid_x, H - margin_y)
    c.line(margin_x, mid_y, W - margin_x, mid_y)
    c.setDash()

    c.showPage()
    c.save()


if __name__ == "__main__":
    make_pdf()
    print(OUT)
