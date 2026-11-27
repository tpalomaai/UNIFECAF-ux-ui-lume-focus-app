"""Gera a imagem da Jornada do Usuario (docs/01-teorico.md, secao 1.2) pra
embutir no documento teorico. Largura impressa fixa: 14,5cm. Altura livre
(natural, conforme o conteudo) - some com jornada_etapas_tabela.py pra no
maximo 26cm de altura total.

Layout em 2 linhas (4 + 3) pra caber texto em tamanho legivel de impressao
sem estourar a largura das colunas.

Uso: python jornada_usuario.py
Saida: docs/screenshots/jornada-usuario.png
"""
from playwright.sync_api import sync_playwright
from PIL import Image

import build as b

ROOT = b.ROOT
PROJ = b.PROJ
FIGMA = b.FIGMA
SCREENSHOTS = b.SCREENSHOTS
OUT = PROJ / "docs" / "screenshots" / "jornada-usuario.png"

DPI = 300


def pt(p):
    return round(p * DPI / 72)


W = round(14.5 / 2.54 * DPI)  # 14,5cm de largura a 300dpi

INDIGO = "#3730A3"
TEXTO = "#1d3a8b"
TEXTO_SEC = "#5A5784"

STEPS = [
    ("1", "Primeiro\nacesso", SCREENSHOTS / "tela-01-boas-vindas.png", "😐"),
    ("2", "Decidir o\nque fazer", SCREENSHOTS / "tela-02-inicio.png", "🙂"),
    ("3", "Escolher a\ntarefa", FIGMA / "tela-03-escolher-tarefa.png", "🙂"),
    ("4", "Focar", SCREENSHOTS / "tela-04-sessao.png", "😌"),
    ("5", "Lembrar de\noutra coisa", FIGMA / "tela-05-lembrar-depois.png", "😟🙂"),
    ("6", "Concluir", SCREENSHOTS / "tela-06-concluida.png", "😄"),
    ("7", "Voltar outro\ndia", SCREENSHOTS / "tela-02-inicio.png", "🙂"),
]
# Objetivo/ação/sentimento completos de cada etapa estão na imagem
# jornada-etapas-objetivos.png (tabela) - aqui so o essencial, pra caber
# num tamanho de texto legivel de impressao sem estourar o limite de altura.
ROW_LAYOUT = [4, 3]

SIDE_PAD = 24
GAP = pt(7)
PHONE_W = 150
PHONE_H = int(PHONE_W * 844 / 390)
BADGE = pt(11)


def col_html(num, title, src, emoji):
    return f'''
    <div class="col" style="width:{PHONE_W}px;">
      <div class="badge">{num}</div>
      <div class="jphone" style="width:{PHONE_W}px; height:{PHONE_H}px;"><img src="{b.img_src(src)}" /></div>
      <div class="step-title">{title.replace(chr(10), "<br>")}</div>
      <div class="step-emoji">{emoji}</div>
    </div>'''


def arrow_html():
    return f'''<div class="arrow" style="margin-top:{BADGE + 8 + PHONE_H / 2 - pt(5)}px;">
      {b.icon("arrow-right", INDIGO, pt(10))}</div>'''


rows_html = ""
idx = 0
for n_cols in ROW_LAYOUT:
    items = []
    for j in range(n_cols):
        items.append(col_html(*STEPS[idx]))
        idx += 1
    # junta colunas com setas entre elas
    parts = []
    for j, item in enumerate(items):
        parts.append(item)
        if j < len(items) - 1:
            parts.append(arrow_html())
    rows_html += f'<div class="row">{"".join(parts)}</div>'
    if n_cols != ROW_LAYOUT[-1]:
        rows_html += f'<div class="row-connector">{b.icon("arrow-right", INDIGO, pt(14))}</div>'

html = f"""<!doctype html>
<html><head><meta charset="utf-8">
<style>
{b.STYLE_CSS}
* {{ box-sizing: border-box; }}
html, body {{ width: {W}px !important; height: auto !important; overflow: visible !important;
  background: #FFFFFF; margin:0; padding:0; }}
.wrap {{ width:{W}px; padding: {pt(8)}px {SIDE_PAD}px {pt(10)}px {SIDE_PAD}px; background:#FFFFFF; }}
.jsubtitle {{ text-align:center; font-family:'Lexend'; font-weight:500; font-size:{pt(10)}px;
  color:{TEXTO_SEC}; margin-bottom:{pt(6)}px; line-height:1.2; }}
.row {{ display:flex; align-items:flex-start; justify-content:center; gap:{GAP}px; margin-bottom:{pt(3)}px; }}
.col {{ display:flex; flex-direction:column; align-items:center; flex-shrink:0; }}
.badge {{ width:{BADGE}px; height:{BADGE}px; border-radius:50%; background:{INDIGO}; color:#FFFFFF;
  font-family:'Lexend'; font-weight:700; font-size:{pt(7.5)}px; display:flex; align-items:center;
  justify-content:center; margin-bottom:{pt(3)}px; }}
.jphone {{ border-radius:22px; border:6px solid #0F0D2E; overflow:hidden;
  background:#000; box-shadow:0 10px 20px -6px rgba(27,24,70,.3); }}
.jphone img {{ width:100%; height:100%; object-fit:cover; display:block; }}
.step-title {{ margin-top:{pt(4)}px; text-align:center; font-family:'Lexend'; font-weight:700;
  font-size:{pt(9.5)}px; color:{TEXTO}; line-height:1.15; width:{PHONE_W + 50}px; }}
.step-emoji {{ margin-top:{pt(2)}px; font-size:{pt(11)}px; line-height:1; }}
.arrow {{ display:flex; align-items:center; justify-content:center; flex-shrink:0; }}
.row-connector {{ display:flex; align-items:center; justify-content:center; transform:rotate(90deg);
  margin: {pt(1)}px auto {pt(2)}px auto; width:{pt(12)}px; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="jsubtitle">Sete etapas, da desconfiança do primeiro acesso à confiança de quem volta no dia seguinte.</div>
  {rows_html}
</div>
</body></html>"""

html_path = ROOT / "_tmp_jornada.html"
html_path.write_text(html, encoding="utf-8")

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": W, "height": 2000})
    page.goto(b.img_src(html_path))
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(150)
    content_h = int(page.evaluate("document.querySelector('.wrap').scrollHeight"))
    page.set_viewport_size({"width": W, "height": content_h})
    page.wait_for_timeout(50)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(OUT))
    browser.close()
html_path.unlink()

im = Image.open(OUT)
w_cm = im.width / DPI * 2.54
h_cm = im.height / DPI * 2.54
print(f"Gerado: {OUT}  ({im.width}x{im.height}px = {w_cm:.2f} x {h_cm:.2f} cm)")
