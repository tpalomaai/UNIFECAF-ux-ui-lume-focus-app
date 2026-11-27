"""Gera a imagem da tabela "Etapas e objetivos em cada interacao"
(docs/01-teorico.md, secao 1.2) pra embutir no documento teorico.
Largura impressa fixa: 14,5cm. Altura livre (natural) - some com
jornada_usuario.py pra no maximo 26cm de altura total.

Uso: python jornada_etapas_tabela.py
Saida: docs/screenshots/jornada-etapas-objetivos.png
"""
from playwright.sync_api import sync_playwright
from PIL import Image

import build as b

ROOT = b.ROOT
PROJ = b.PROJ
OUT = PROJ / "docs" / "screenshots" / "jornada-etapas-objetivos.png"

DPI = 300


def pt(p):
    return round(p * DPI / 72)


W = round(14.5 / 2.54 * DPI)  # 14,5cm de largura a 300dpi

INDIGO = "#3730A3"
TEXTO = "#1d3a8b"
TEXTO_SEC = "#5A5784"
FAIXA = "#EEEDFE"

COLS = [
    ("Etapa", 10),
    ("Objetivo da usuária", 17),
    ("Ação no app", 27),
    ("Sentimento", 14),
    ("Oportunidade de design", 26),
]
COL_PCT_SUM = sum(p for _, p in COLS)

# Tela foi removida desta tabela: ja aparece na imagem jornada-usuario.png
# (cada etapa com o celular correspondente), evitando repetir a informacao.
ROWS = [
    ("1. Primeiro acesso", "Entender que o app não é mais um timer de pressão",
     "Lê “Foque no seu ritmo, sem contagem regressiva” e toca em “Começar”",
     "Desconfiada 😐", "Deixar claro o “sem pressão” logo na primeira frase"),
    ("2. Decidir o que fazer", "Lembrar onde parou",
     "Lê o card “Continuar daqui” (onde parei + próximo passo)",
     "Aliviada 🙂", "Retomada em 1 toque: botão “Retomar”"),
    ("3. Escolher a tarefa", "Definir o objetivo da sessão",
     "Escreve uma tarefa nova ou escolhe uma recente (com o último tempo)",
     "Decidida 🙂", "Tarefas recentes evitam redigitar e criam histórico"),
    ("4. Focar", "Trabalhar no próprio ritmo",
     "Acompanha o cronômetro subindo; pode pausar",
     "Tranquila 😌", "Cronômetro progressivo, sem alarme nem cor de alerta"),
    ("5. Lembrar de outra coisa", "Não esquecer a tarefa paralela sem largar a atual",
     "Toca em “Lembrar depois”, anota e volta",
     "Preocupada → aliviada 😟🙂", "A tarefa paralela fica guardada, sem culpa"),
    ("6. Concluir", "Ver quanto levou e registrar onde parou",
     "Toca em “Concluir”, vê o tempo e a comparação com a última vez, e preenche “Onde parei” e “Próximo passo”",
     "Orgulhosa 😄", "Comparação gentil: celebra quando melhora e acolhe quando não melhora"),
    ("7. Voltar outro dia", "Retomar sem esforço",
     "Abre o app e toca em “Retomar”",
     "Confiante 🙂", "O ciclo recomeça com contexto, não do zero"),
]

header_html = "".join(
    f'<th style="width:{pct / COL_PCT_SUM * 100}%;">{label}</th>' for label, pct in COLS
)
rows_html = ""
for row in ROWS:
    cells = "".join(
        f'<td class="{"etapa" if c == 0 else ""}">{val}</td>' for c, val in enumerate(row)
    )
    rows_html += f"<tr>{cells}</tr>"

html = f"""<!doctype html>
<html><head><meta charset="utf-8">
<style>
{b.STYLE_CSS}
* {{ box-sizing: border-box; }}
html, body {{ width: {W}px !important; height: auto !important; overflow: visible !important;
  background: #FFFFFF; margin:0; padding:0; }}
.wrap {{ width:{W}px; padding: {pt(7)}px {pt(8)}px {pt(7)}px {pt(8)}px; background:#FFFFFF; }}
h1 {{ font-family:'Lexend'; font-weight:700; font-size:{pt(11)}px; color:{INDIGO}; margin:0 0 {pt(3)}px 0; }}
table {{ width:100%; border-collapse:collapse; table-layout:fixed; }}
th {{ background:{INDIGO}; color:#FFFFFF; font-family:'Lexend'; font-weight:700; font-size:{pt(8.5)}px;
  text-align:left; padding:{pt(3)}px {pt(5)}px; line-height:1.15; }}
td {{ font-family:'Lexend'; font-weight:400; font-size:{pt(8.5)}px; color:{TEXTO}; line-height:1.1;
  padding:{pt(1.5)}px {pt(5)}px; border-bottom:1px solid #D9D6FF; vertical-align:top; }}
td.etapa {{ font-weight:700; color:{INDIGO}; }}
tr:nth-child(even) td {{ background:{FAIXA}; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Etapas e Objetivos em Cada Interação</h1>
  <table>
    <thead><tr>{header_html}</tr></thead>
    <tbody>{rows_html}</tbody>
  </table>
</div>
</body></html>"""

html_path = ROOT / "_tmp_etapas_tabela.html"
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
