from pathlib import Path

from reportlab.lib.colors import Color, HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "pdf" / "cartaz-a4-geovision.pdf"
ASSETS = ROOT / "quiz-totem"

W, H = A4
BLUE = HexColor("#075B7A")
BLUE_DARK = HexColor("#063C52")
TEAL = HexColor("#13B8AA")
ORANGE = HexColor("#FF6B00")
ORANGE_LIGHT = HexColor("#FFF0E5")
INK = HexColor("#16313B")
MUTED = HexColor("#55717B")
PAPER = HexColor("#F7FBFA")
PALE = HexColor("#E8F6F4")


def register_fonts():
    pdfmetrics.registerFont(TTFont("Arial", r"C:\Windows\Fonts\arial.ttf"))
    pdfmetrics.registerFont(TTFont("Arial-Bold", r"C:\Windows\Fonts\arialbd.ttf"))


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


def fit_image(c, path, x, y, w, h, pad=0):
    img = ImageReader(str(path))
    iw, ih = img.getSize()
    scale = min((w - 2 * pad) / iw, (h - 2 * pad) / ih)
    dw, dh = iw * scale, ih * scale
    c.drawImage(img, x + (w - dw) / 2, y + (h - dh) / 2, dw, dh, mask="auto")


def icon_camera(c, cx, cy):
    c.setStrokeColor(BLUE)
    c.setLineWidth(2.4)
    c.roundRect(cx - 15, cy - 10, 30, 21, 4, fill=0, stroke=1)
    c.roundRect(cx - 8, cy + 9, 12, 5, 2, fill=0, stroke=1)
    c.circle(cx, cy, 6.5, fill=0, stroke=1)
    c.circle(cx + 10, cy + 5, 1.5, fill=1, stroke=0)


def icon_scan(c, cx, cy):
    c.setStrokeColor(BLUE)
    c.setLineWidth(2.3)
    for sx, sy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        x = cx + sx * 14
        y = cy + sy * 12
        c.line(x, y, x - sx * 8, y)
        c.line(x, y, x, y - sy * 7)
    c.setStrokeColor(ORANGE)
    c.setLineWidth(2.8)
    p = c.beginPath()
    p.moveTo(cx - 2, cy + 8)
    p.lineTo(cx + 3, cy + 2)
    p.lineTo(cx - 2, cy - 2)
    p.lineTo(cx + 4, cy - 9)
    c.drawPath(p, stroke=1, fill=0)


def icon_map(c, cx, cy):
    c.setStrokeColor(BLUE)
    c.setLineWidth(2.2)
    p = c.beginPath()
    p.moveTo(cx - 17, cy + 10)
    p.lineTo(cx - 6, cy + 14)
    p.lineTo(cx + 5, cy + 9)
    p.lineTo(cx + 17, cy + 13)
    p.lineTo(cx + 17, cy - 11)
    p.lineTo(cx + 5, cy - 15)
    p.lineTo(cx - 6, cy - 10)
    p.lineTo(cx - 17, cy - 14)
    p.close()
    c.drawPath(p, stroke=1, fill=0)
    c.line(cx - 6, cy + 14, cx - 6, cy - 10)
    c.line(cx + 5, cy + 9, cx + 5, cy - 15)
    c.setFillColor(ORANGE)
    c.circle(cx + 7, cy + 2, 5, fill=1, stroke=0)
    c.setFillColor(white)
    c.circle(cx + 7, cy + 3, 1.7, fill=1, stroke=0)
    p = c.beginPath()
    p.moveTo(cx + 3, cy)
    p.lineTo(cx + 7, cy - 7)
    p.lineTo(cx + 11, cy)
    p.close()
    c.setFillColor(ORANGE)
    c.drawPath(p, fill=1, stroke=0)


def flow_item(c, cx, cy, icon_fn, title, subtitle):
    c.setFillColor(white)
    c.circle(cx, cy + 20, 28, fill=1, stroke=0)
    icon_fn(c, cx, cy + 20)
    text(c, cx, cy - 19, title, 11.5, BLUE_DARK, "Arial-Bold", "center")
    text(c, cx, cy - 34, subtitle, 7.7, MUTED, "Arial", "center")


def step(c, x, y, n, title, subtitle):
    c.setFillColor(ORANGE)
    c.circle(x + 16, y + 18, 16, fill=1, stroke=0)
    text(c, x + 16, y + 12.5, str(n), 14, white, "Arial-Bold", "center")
    text(c, x + 41, y + 23, title, 12.4, BLUE_DARK, "Arial-Bold")
    text(c, x + 41, y + 8, subtitle, 8.1, MUTED)


def make_pdf():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    temp_dir = ROOT / "tmp" / "pdfs" / "cartaz-geovision"
    temp_dir.mkdir(parents=True, exist_ok=True)
    logo_crop = temp_dir / "logo-geovision-crop.png"
    with Image.open(ASSETS / "logo.jpg") as logo:
        logo.crop((45, 175, 975, 875)).save(logo_crop)
    register_fonts()
    c = canvas.Canvas(str(OUT), pagesize=A4)
    c.setTitle("Cartaz A4 - GeoVision")
    c.setAuthor("GeoVision")

    c.setFillColor(PAPER)
    c.rect(0, 0, W, H, fill=1, stroke=0)

    # Faixa de marca
    rounded(c, 26, H - 96, W - 52, 70, 18, white)
    fit_image(c, logo_crop, 38, H - 86, 55, 50)
    text(c, 104, H - 58, "GEOVISION", 20, BLUE_DARK, "Arial-Bold")
    text(c, 105, H - 76, "Tecnologia para olhar com mais atenção", 8.5, MUTED)
    fit_image(c, ASSETS / "jcc-logo.webp", W - 165, H - 86, 125, 50)

    # Chamada principal
    text(c, 34, H - 139, "VIU UMA", 18, ORANGE, "Arial-Bold")
    text(c, 34, H - 181, "RACHADURA?", 34, BLUE_DARK, "Arial-Bold")
    text(c, 34, H - 207, "Antes de cobrir, entenda o sinal.", 15.5, INK, "Arial-Bold")
    text(c, 34, H - 229, "Uma foto pode ajudar a mostrar o nível de atenção", 11.2, MUTED)
    text(c, 34, H - 244, "e onde outros casos estão acontecendo.", 11.2, MUTED)

    # Motivo gráfico de rachadura
    c.setStrokeColor(ORANGE)
    c.setLineWidth(5)
    p = c.beginPath()
    p.moveTo(W - 92, H - 122)
    p.lineTo(W - 111, H - 151)
    p.lineTo(W - 96, H - 169)
    p.lineTo(W - 119, H - 198)
    p.lineTo(W - 105, H - 227)
    p.lineTo(W - 126, H - 252)
    c.drawPath(p, fill=0, stroke=1)
    c.setStrokeColor(TEAL)
    c.setLineWidth(2.3)
    c.line(W - 111, H - 151, W - 139, H - 161)
    c.line(W - 96, H - 169, W - 76, H - 187)
    c.line(W - 119, H - 198, W - 149, H - 211)
    c.line(W - 105, H - 227, W - 79, H - 239)

    # Como funciona
    rounded(c, 26, H - 406, W - 52, 132, 20, PALE)
    text(c, W / 2, H - 300, "COMO FUNCIONA", 10, BLUE, "Arial-Bold", "center")
    yflow = H - 345
    xs = [126, W / 2, W - 126]
    flow_item(c, xs[0], yflow, icon_camera, "VOCÊ FOTOGRAFA", "uma imagem da rachadura")
    flow_item(c, xs[1], yflow, icon_scan, "A IA ANALISA", "e indica o nível de atenção")
    flow_item(c, xs[2], yflow, icon_map, "O MAPA CONECTA", "os casos registrados")
    c.setStrokeColor(TEAL)
    c.setLineWidth(2)
    c.setDash(3, 4)
    c.line(xs[0] + 33, yflow + 20, xs[1] - 33, yflow + 20)
    c.line(xs[1] + 33, yflow + 20, xs[2] - 33, yflow + 20)
    c.setDash()

    # O que fazer
    text(c, 34, H - 445, "SE ENCONTRAR UMA RACHADURA", 12, BLUE_DARK, "Arial-Bold")
    step(c, 34, H - 505, 1, "Fotografe", "Anote a data e use uma régua como escala.")
    step(c, 298, H - 505, 2, "Acompanhe", "Observe se ela aumenta ou muda com o tempo.")
    step(c, 34, H - 563, 3, "Procure ajuda", "Um engenheiro ou arquiteto pode avaliar.")
    rounded(c, 298, H - 567, W - 332, 50, 13, ORANGE_LIGHT)
    text(c, 316, H - 538, "RISCO URGENTE?", 9.5, ORANGE, "Arial-Bold")
    text(c, 316, H - 554, "Defesa Civil: 199", 12.5, BLUE_DARK, "Arial-Bold")

    # CTA do quiz: uma grade única, com leitura da esquerda para a direita
    rounded(c, 26, 122, W - 52, 132, 22, BLUE_DARK)
    c.setFillColor(ORANGE)
    c.roundRect(26, 122, 11, 132, 5, fill=1, stroke=0)

    # Selo numérico sobreposto
    c.setFillColor(ORANGE)
    c.circle(82, 188, 34, fill=1, stroke=0)
    text(c, 82, 181, "4", 29, white, "Arial-Bold", "center")
    text(c, 82, 168, "PERGUNTAS", 6.6, white, "Arial-Bold", "center")

    # Mensagem principal
    text(c, 128, 218, "VOCÊ ACEITA UM", 15.5, white, "Arial-Bold")
    text(c, 128, 188, "DESAFIO?", 24, white, "Arial-Bold")
    text(c, 128, 161, "GANHE UM BRINDE!", 13.5, ORANGE, "Arial-Bold")

    # Ação integrada ao painel, sem caixa branca
    rounded(c, W - 191, 170, 150, 42, 17, ORANGE)
    text(c, W - 116, 184, "TOQUE NA TELA", 11.5, white, "Arial-Bold", "center")
    text(c, W - 116, 151, "Escolha seu nível e comece", 8.2, white, "Arial", "center")

    # Rodapé
    text(c, 30, 101, "O GeoVision é uma ferramenta de orientação e não substitui a avaliação de um profissional.", 7.5, MUTED)
    fit_image(c, ASSETS / "parceiros.png", 44, 28, W - 88, 60)

    c.showPage()
    c.save()


if __name__ == "__main__":
    make_pdf()
    print(OUT)
