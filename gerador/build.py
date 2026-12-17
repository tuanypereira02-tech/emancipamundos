import urllib.parse
#!/usr/bin/env python3
"""Gera o site estático emancipamundos a partir da exportação WXR do WordPress.

Uso: python3 build.py <arquivo.xml> <pasta_saida> [base]
  base: prefixo de caminho ("" para o domínio próprio, "/emancipamundos" para o teste no github.io)
"""
import sys, os, re, html, shutil, json
import xml.etree.ElementTree as ET
from datetime import datetime
from email.utils import format_datetime

SRC, OUT = sys.argv[1], sys.argv[2]
BASE = sys.argv[3] if len(sys.argv) > 3 else ""
SITE = "https://emancipamundos.com"
HERE = os.path.dirname(os.path.abspath(__file__))

NS = {"wp": "http://wordpress.org/export/1.2/",
      "content": "http://purl.org/rss/1.0/modules/content/",
      "excerpt": "http://wordpress.org/export/1.2/excerpt/"}
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]

root = ET.parse(SRC).getroot()
chan = root.find("channel")

def t(el, path):
    x = el.find(path, NS)
    return (x.text or "") if x is not None else ""

cats = {}
for c in chan.findall("wp:category", NS):
    cats[t(c, "wp:category_nicename")] = {"name": t(c, "wp:cat_name"),
                                          "desc": t(c, "wp:category_description")}

items = []
for it in chan.findall("item"):
    meta = {}
    for m in it.findall("wp:postmeta", NS):
        meta[t(m, "wp:meta_key")] = t(m, "wp:meta_value")
    items.append({
        "id": int(t(it, "wp:post_id")), "title": t(it, "title"), "link": t(it, "link"),
        "type": t(it, "wp:post_type"), "status": t(it, "wp:status"), "slug": t(it, "wp:post_name"),
        "date": t(it, "wp:post_date"), "date_gmt": t(it, "wp:post_date_gmt"),
        "modified_gmt": t(it, "wp:post_modified_gmt"),
        "content": t(it, "content:encoded"), "excerpt": t(it, "excerpt:encoded"),
        "url": t(it, "wp:attachment_url"), "meta": meta,
        "cats": [c.get("nicename") for c in it.findall("category") if c.get("domain") == "category"],
        "tags": [(c.get("nicename"), c.text) for c in it.findall("category") if c.get("domain") == "post_tag"],
    })
by_id = {i["id"]: i for i in items}
posts = sorted([i for i in items if i["type"] == "post" and i["status"] == "publish"],
               key=lambda p: p["date"], reverse=True)
pages = {i["slug"]: i for i in items if i["type"] == "page" and i["status"] == "publish"}
parts = {i["slug"]: i for i in items if i["type"] in ("wp_template_part", "wp_template")}

def esc(s): return html.escape(s, quote=True)
def url(path): return BASE + path

def post_path(p):
    d = p["date"][:10].split("-")
    return f"/{d[0]}/{d[1]}/{d[2]}/{p['slug']}/"

def data_br(p):
    d = datetime.strptime(p["date"][:10], "%Y-%m-%d")
    return f"{d.day} de {MESES[d.month-1]} de {d.year}"

def upload_path(u):
    """URL absoluta de mídia -> caminho local /wp-content/uploads/..."""
    return re.sub(r"^https?://emancipamundos\.com", "", u)

# Capas criadas depois da migração (slug -> (arquivo em gerador/capas, caminho publicado, texto alternativo))
CAPAS = {
    "rap-letramento-critico-formacao-saude": ("rap-que-ensina.webp", "/wp-content/uploads/2026/12/rap-que-ensina.webp",
        "Ilustração em traço fino sobre fundo verde-escuro: microfone com ondas sonoras cujo cabo vira um estetoscópio, ao lado de um caderno e de um ramo de folhas, com pontos terracota"),
}
# Posts que já têm imagem própria no topo do texto: a capa aparece só nas listas
SEM_CAPA_NA_PAGINA = {"entre-portas-cuidado-saude-relacoes-humanas"}

def thumb(p):
    if p.get("slug") in CAPAS:
        return CAPAS[p["slug"]][1], CAPAS[p["slug"]][2]
    tid = p["meta"].get("_thumbnail_id")
    if tid and int(tid) in by_id:
        a = by_id[int(tid)]
        return upload_path(a["url"]), a["meta"].get("_wp_attachment_image_alt", "")
    return None, ""

# ---------- limpeza do conteúdo dos blocos ----------
SUBSCRIBE = """<div class="tfp-assinar">
<form class="tfp-assinar-form" action="https://api.follow.it/subscription-form/dE5LUzIrUUFPYVBieGZ2dVlzMVE2eGFaZjJMYzEza2FReWtKUndnWDJDVG0vV245UGUwT1ZaNWt5QjhBcWtJdkZDVGYvTytSQ1Q5UnpnQktza3hkQWNMVU5MbGZIdEFTSmE2SVl5NHVvTjE4NU1QWTlzSzYzWnNNaUlmb2t1VWV8Qi9pb29adi9wclNpNHM3anRKR2s1dVVwTmVlSG5sU1ROdmJ6NmU5ZldIRT0=/8" method="post" target="_blank" aria-label="Assinar por e-mail">
<label for="tfp-email-{n}">Seu e-mail</label>
<div class="tfp-assinar-linha"><input id="tfp-email-{n}" type="email" name="email" placeholder="voce@exemplo.com" required>
<button type="submit">Assinar</button></div>
<p class="tfp-aviso">Gratuito e sem spam: um e-mail só quando houver texto novo. Cancele quando quiser.</p>
</form></div>"""

CONTACT = """<div class="tfp-contato">
<p>Envie a proposta por e-mail, com o assunto, o público e a data:</p>
<p><a class="wp-block-button__link wp-element-button" href="mailto:contato@emancipamundos.com?subject=Proposta%20de%20palestra%2Fparceria%20pelo%20site">Enviar proposta por e-mail</a></p>
</div>"""

DONATIONS = """<div class="tfp-pix">
<h3>Apoie com PIX</h3>
<p>Qualquer valor ajuda. Você escolhe quanto quer apoiar: o link abre o QR Code e o código PIX "copia e cola" no Nubank, em nome de Tuany Flesch Pereira.</p>
<p><a class="wp-block-button__link wp-element-button" href="https://nubank.com.br/cobrar/cexjj2/6b14242e-3a75-4c08-a969-0abc41de0f00" target="_blank" rel="noopener">Apoiar com PIX</a></p>
</div>"""

_sub_n = [0]
# Correções de texto feitas depois da migração (aplicadas sobre a exportação do WordPress)
import hashlib
CSSV = hashlib.md5(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"site.css"),"rb").read()).hexdigest()[:8]
CORRECOES = [
    ('<p class="has-medium-font-size">Notas sobre rap nacional, historiografia, resistência e ensino decolonial na formação superior em saúde no Brasil.</p>', ''),
    ('<h2 class="wp-block-heading alignwide has-large-font-size">Por onde começar</h2>',''),
    # 05/12/2026 — linguagem antirracista: evitar "claro/clara" como sinônimo de positivo/evidente
    ("No papel, a proposta é clara.", "No papel, a proposta está explícita."),
    ("uma continuidade bastante clara", "uma continuidade bastante evidente"),
    # 05/12/2026 — "O rap que ensina": tom de quem levanta ideias, não de quem traz respostas ou verdades
    ("dizem algo que a formação em saúde, em geral, ainda não escuta.", "talvez digam algo que a formação em saúde ainda escuta pouco."),
    ("Este texto desdobra esse mapa: por que o rap, por que letramento, por que história, por que resistência e por que decolonial. E, sobretudo, por que tudo isso importa para quem vai cuidar de gente.", "Este texto desdobra esse mapa sem pretender respostas definitivas: levanta ideias sobre o rap, o letramento, a história, a resistência e o decolonial, e sobre o que tudo isso pode dizer a quem vai cuidar de gente."),
    (">Por que o rap na formação em saúde<", ">O rap na formação em saúde<"),
    ("Ignorar essa produção é desperdiçar uma das mais ricas fontes de leitura do Brasil real.", "Deixar essa produção de fora talvez signifique abrir mão de uma rica fonte de leitura do Brasil real."),
    ("O rap pratica há décadas aquilo que os manuais descrevem.", "Arrisco pensar que o rap pratica há décadas muito do que os manuais descrevem."),
    (">Ensino decolonial não é trocar um cânone por outro<", ">Ensino decolonial: para além de trocar um cânone por outro<"),
    ("é repetir a colonialidade com outra trilha sonora. Uma abordagem decolonial exige", "pode repetir a colonialidade com outra trilha sonora. Uma abordagem decolonial pede"),
    ("O rap nacional é um caminho concreto para cumprir esses compromissos", "O rap nacional pode ser um caminho concreto para cumprir esses compromissos"),
    ("Um profissional de saúde que aprende a escutar o rap aprende, antes de tudo, a escutar. Aprende que o sofrimento", "Imagino que um profissional de saúde que aprende a escutar o rap aprenda, antes de tudo, a escutar. Pode aprender que o sofrimento"),
    ("Aprende que cuidado sem leitura de mundo vira prescrição, e que prescrição sem diálogo vira controle.", "E que cuidado sem leitura de mundo corre o risco de virar prescrição, assim como prescrição sem diálogo corre o risco de virar controle."),
    ("precisa abrir espaço para quem narra o Brasil", "talvez precise abrir espaço para quem narra o Brasil"),
    # 05/12/2026 — "O rap que ensina": inclusão da questão 10 da P2 de Farmácia/UFSC (2023.1). A letra é descrita, não transcrita.
    ('<h2 class="wp-block-heading">Perguntas que ficam</h2>', '<h3 class="wp-block-heading">Uma questão de prova</h3>\n<p>Uma dessas experiências aconteceu na avaliação individual (P2) que apliquei no semestre 2023.1 a estudantes do curso de Farmácia da UFSC, pelo Departamento de Saúde Pública. A última questão partia de um trecho da canção <em>A mão que assalta o berço</em>, do rapper e advogado Eduardo Taddeo.</p>\n<p>Na cena narrada, um casal acorda de madrugada com o início do trabalho de parto. Sem previsão de ambulância, os dois percorrem a pé o caminho até o hospital. A família não teve como pagar uma ultrassonografia, não sabe o sexo do bebê nem se há alguma anomalia, e o menino nasce visivelmente desnutrido, apresentado ao pai apenas pelo vidro do berçário.</p>\n<p>A partir desse trecho, a prova propunha três perguntas:</p>\n<ol class="wp-block-list" type="A">\n<li>Quais princípios do SUS estão sendo negligenciados a essa família?</li>\n<li>Qual a influência do território na condição de saúde e acesso ao serviço de saúde da família do texto?</li>\n<li>Como o planejamento e avaliação em saúde poderiam contribuir para a atuação da Equipe de Saúde da Família da APS que presta serviço para essa família?</li>\n</ol>\n<p>Não havia uma única resposta a encontrar. A intenção era que a canção funcionasse como caso, a partir do qual estudantes pudessem ler princípios como universalidade, integralidade e equidade, o território como lugar que produz saúde e também barreiras de acesso, e o planejamento como ferramenta de uma equipe que conhece aquela família. Fica, para mim, a pergunta sobre o que muda quando a avaliação parte de uma narrativa que nasce do próprio território.</p>\n<h2 class="wp-block-heading">Perguntas que ficam</h2>'),
]

def clean(h):
    for a, b in CORRECOES:
        h = h.replace(a, b)
    h = h.replace("Deixar essa produção de fora talvez signifique abrir mão de uma rica fonte de leitura do Brasil real.</p>", "Deixar essa produção de fora talvez signifique abrir mão de uma rica fonte de leitura do Brasil real e da promoção da saúde que não vamos fazer com ele.</p>\n\n<p>Uma vez ouvi de uma trabalhadora:</p>\n<blockquote><p>“Passo o dia de pé na faxina, pego dois ônibus. Tu acha que eu quero andar na esteira? Descascar uma laranja, um abacaxi? É um pão com ovo, o que tem por ali, e deitar.”</p></blockquote>")
    def sub(_):
        _sub_n[0] += 1
        return SUBSCRIBE.replace("{n}", str(_sub_n[0]))
    h = re.sub(r"<!-- wp:jetpack/subscriptions[^>]*/-->", sub, h)
    h = re.sub(r"<!-- wp:jetpack/contact-form.*?<!-- /wp:jetpack/contact-form -->", CONTACT, h, flags=re.S)
    h = re.sub(r"<!-- wp:jetpack/donations.*?<!-- /wp:jetpack/donations -->", DONATIONS, h, flags=re.S)
    h = re.sub(r"<!-- /?wp:[^>]*?-->", "", h)        # comentários de bloco
    h = rewrite(h)
    return h

def rewrite(h):
    # imagens redimensionadas (ex.: -1024x747.png) -> original, pois só os originais vêm na exportação de mídia
    h = re.sub(r"(/wp-content/uploads/\d{4}/\d{2}/[^\"'\s]+?)-\d+x\d+(\.(?:png|jpe?g|webp))", r"\1\2", h)
    h = re.sub(r"https?://emancipamundos\.com(?=\"|')", "/", h)
    h = re.sub(r"https?://emancipamundos\.com(?=/)", "", h)
    if BASE:
        h = re.sub(r'(href|src)="/(?!/)', rf'\1="{BASE}/', h)
    return h

# ---------- partes do tema ----------
NAV = [("Início", "/"), ("Escritas", "/escritas/"), ("Sobre", "/sobre/"),
       ("Parcerias", "/parcerias/"), ("Apoie", "/apoie/")]

def nav_html(current, cls):
    li = "".join(f'<li><a href="{url(p)}"{" aria-current=page" if p == current else ""}>{esc(n)}</a></li>' for n, p in NAV)
    btn = "" if cls == "nav-footer" else f'<li class="nav-assinar"><a class="wp-block-button__link wp-element-button" href="#assinar">Assinar</a></li>'
    return f'<nav class="{cls}" aria-label="Navegação principal"><ul>{li}{btn}</ul></nav>'

def header(current):
    return f"""<header class="site-header"><div class="alignwide header-row">
<p class="wp-block-site-title"><a href="{url('/')}" rel="home">Tuany Flesch Pereira</a></p>
<button class="menu-toggle" aria-expanded="false" aria-controls="menu-principal">Menu</button>
<div id="menu-principal">{nav_html(current, 'nav-main')}</div>
</div></header>"""

IG = '<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path fill="currentColor" d="M12 4.6c2.4 0 2.7 0 3.6.1 2.4.1 3.6 1.3 3.7 3.7.1.9.1 1.2.1 3.6s0 2.7-.1 3.6c-.1 2.4-1.3 3.6-3.7 3.7-.9.1-1.2.1-3.6.1s-2.7 0-3.6-.1C6 19.2 4.9 18 4.8 15.6c-.1-.9-.1-1.2-.1-3.6s0-2.7.1-3.6C4.9 6 6 4.8 8.4 4.7c.9-.1 1.2-.1 3.6-.1zM12 3c-2.4 0-2.7 0-3.7.1C5 3.2 3.2 5 3.1 8.3 3 9.3 3 9.6 3 12s0 2.7.1 3.7c.1 3.3 1.9 5.1 5.2 5.2 1 .1 1.3.1 3.7.1s2.7 0 3.7-.1c3.3-.1 5.1-1.9 5.2-5.2.1-1 .1-1.3.1-3.7s0-2.7-.1-3.7C20.8 5 19 3.2 15.7 3.1 14.7 3 14.4 3 12 3zm0 4.4a4.6 4.6 0 100 9.2 4.6 4.6 0 000-9.2zM12 15a3 3 0 110-6 3 3 0 010 6zm4.8-8.9a1.1 1.1 0 100 2.2 1.1 1.1 0 000-2.2z"/></svg>'
RSS = '<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path fill="currentColor" d="M2 8.7V11c5.5 0 10 4.5 10 10h2.3C14.3 14.2 8.8 8.7 2 8.7zM2 4v2.3C10.1 6.3 16.7 12.9 16.7 21H19C19 11.6 11.4 4 2 4zm2.2 12.6a2.2 2.2 0 100 4.4 2.2 2.2 0 000-4.4z"/></svg>'

def footer():
    return f"""<footer class="site-footer is-style-section-1"><div class="footer-inner">
<div class="footer-assinar" id="assinar"><div class="footer-titulo"><h4>Receba as próximas escritas por e‑mail</h4><ul class="social"><li><a href="https://www.instagram.com/tuanyfp/" aria-label="Instagram @tuanyfp">{IG}</a></li><li><a href="{url('/feed/')}" aria-label="RSS">{RSS}</a></li></ul></div>
{SUBSCRIBE.replace('{n}', 'rodape')}</div>
<p class="has-text-align-center"><a href="mailto:contato@emancipamundos.com">contato@emancipamundos.com</a></p>
{nav_html(None, 'nav-footer')}
<p class="has-text-align-center has-small-font-size">© Tuany Flesch Pereira</p>
</div></footer>"""

def layout(title, desc, path, body, current=None, og_img=None, body_class="", og_type="website"):
    page_style = """<style>
/* Layout compacto exclusivo de O rap que ensina */
.postid-317 main > .spacer-30{height:8px}
.postid-317 .wp-block-post-title{margin-top:.5rem;margin-bottom:.65rem!important}
.postid-317 .tfp-artigo-meta{margin-bottom:1rem!important}
.postid-317 .tfp-artigo-cabecalho .wp-block-post-featured-image{width:100%;max-width:340px;margin:0 auto 1.25rem}
.postid-317 .tfp-artigo-cabecalho .wp-block-post-featured-image img{display:block;width:100%;height:auto;aspect-ratio:auto;object-fit:contain}
.postid-317 .wp-block-post-content p{margin-bottom:.85em}
.postid-317 .wp-block-post-content h2{margin-top:1.8rem!important;margin-bottom:.75rem!important}
.postid-317 .wp-block-post-content h2::before{margin-bottom:.55rem}
.postid-317 .wp-block-post-content h3{margin-top:1.4rem;margin-bottom:.6rem}
.postid-317 .wp-block-post-content hr.wp-block-separator{margin:1.6rem auto}
.postid-317 .tfp-sobre-autora{margin-top:20px;padding-block:16px}
.postid-317 .tfp-comentarios{margin-bottom:28px;padding-top:1rem}
.postid-317 .tfp-comentarios h3{margin-top:0}
</style>""" if path == "/2026/12/05/rap-letramento-critico-formacao-saude/" else ""
    canon = SITE + path
    img = f'<meta property="og:image" content="{SITE}{og_img}">' if og_img else ""
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="follow.it-verification-code" content="5Z1UwAKR7AZD9BlBSlrW">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:site_name" content="Tuany Flesch Pereira">
<meta property="og:locale" content="pt_BR">
{img}
<link rel="alternate" type="application/rss+xml" title="Tuany Flesch Pereira" href="{url('/feed/')}">
<link rel="icon" href="{url('/wp-content/uploads/2026/09/Gato-negro-emblema.png')}">
<link rel="stylesheet" href="{url('/assets/site.css')}?v={CSSV}">
{page_style}
</head>
<body class="{body_class}">
<a class="skip-link" href="#conteudo">Pular para o conteúdo</a>
{header(current)}
<main id="conteudo">
{body}
</main>
{footer()}
<script src="{url('/assets/site.js')}" defer></script>
</body>
</html>
"""

def write(path, content):
    fp = os.path.join(OUT, path.strip("/"), "index.html") if path.endswith("/") else os.path.join(OUT, path.strip("/"))
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    with open(fp, "w", encoding="utf-8") as f:
        f.write(content)

# ---------- componentes de listagem ----------
def card_grid(ps):
    lis = []
    for p in ps:
        src, alt = thumb(p)
        img = f'<figure class="wp-block-post-featured-image"><a href="{url(post_path(p))}" tabindex="-1"><img src="{url(src)}" alt="{esc(alt)}" loading="lazy"></a></figure>' if src else ""
        lis.append(f"""<li class="wp-block-post">{img}
<h3 class="wp-block-post-title"><a href="{url(post_path(p))}">{esc(p['title'])}</a></h3>
<div class="wp-block-post-excerpt"><p class="wp-block-post-excerpt__excerpt">{esc(p['excerpt'])}</p>
<p class="wp-block-post-excerpt__more-text"><a class="wp-block-post-excerpt__more-link" href="{url(post_path(p))}">Continuar lendo →</a></p></div>
<div class="wp-block-post-date"><time datetime="{p['date'][:10]}">{data_br(p)}</time></div></li>""")
    return '<ul class="wp-block-post-template is-layout-grid">' + "".join(lis) + "</ul>"

def post_list(ps):
    out = []
    for p in ps:
        out.append(f"""<article class="lista-item"><div class="wp-block-post-date has-small-font-size"><time datetime="{p['date'][:10]}">{data_br(p)}</time></div>
<h2 class="has-large-font-size"><a href="{url(post_path(p))}">{esc(p['title'])}</a></h2>
<p class="has-small-font-size">{esc(p['excerpt'])} <a href="{url(post_path(p))}">Continuar lendo</a></p></article>""")
    return "".join(out)

# ---------- geração ----------
if os.path.exists(OUT):
    for n in os.listdir(OUT):
        if n in (".git", "wp-content"):
            continue
        fp = os.path.join(OUT, n)
        shutil.rmtree(fp) if os.path.isdir(fp) else os.remove(fp)
os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
for a in ("site.css", "site.js", "giscus.css"):
    shutil.copy(os.path.join(HERE, a), os.path.join(OUT, "assets", a))
shutil.copytree(os.path.join(HERE, "fonts"), os.path.join(OUT, "assets", "fonts"), dirs_exist_ok=True)

# Início
inicio = pages["inicio"]
h = clean(inicio["content"])
# a consulta "Escritas recentes" (query block) é renderizada aqui
h = h.replace('<div class="wp-block-query alignwide">', '<div class="wp-block-query alignwide">' + card_grid(posts[:3]), 1)
h = re.sub(r'(<h2 class="wp-block-heading has-text-align-center has-large-font-size">Receba as próximas escritas por e-mail</h2>\s*<p class="has-text-align-center">Envio apenas quando houver texto novo.</p>)',
           r"\1" + SUBSCRIBE.replace("{n}", "home").replace('<div class="tfp-assinar">','<div class="tfp-assinar" id="assinar">'), h)
h = h.replace("<p></p>", "")
# reorganização da página inicial: recentes primeiro, depois "por onde começar", temas como etiquetas
G = '<div class="wp-block-group alignwide"'
i1 = h.find(G); i2 = h.find(G, i1+1); i3 = h.find(G, i2+1); i4 = h.find('<div class="wp-block-group alignfull', i3)
if min(i1, i2, i3, i4) > 0:
    comecar, temas, recentes = h[i1:i2], h[i2:i3], h[i3:i4]
    temas = temas.replace(G, G.replace('alignwide"', 'alignwide tfp-temas"'), 1)
    h = h[:i1] + recentes + comecar + temas + h[i4:]
h = h.replace('<p class="has-text-align-center">Envio apenas quando houver texto novo.</p>', '')
h = re.sub(r'<div class="wp-block-group alignfull has-theme-2-background-color[^"]*"[^>]*>\s*<h2[^>]*>Receba as próximas escritas por e-mail</h2>.*?</form></div>\s*</div>', '', h, flags=re.S)
write("/", layout("Tuany Flesch Pereira — Escritas em movimento: saúde, território e liberdade",
                  "Ensaios de Tuany Flesch Pereira, enfermeira e mestra em Saúde Coletiva, sobre saúde coletiva, justiça ambiental, território, cuidado e neurodiversidade.",
                  "/", f'<div class="entry-content page-inicio">{h}</div>', current="/", body_class="home"))

# Escritas (todas)
esc_body = f"""<div class="page-hero is-style-section-1"><div class="inner">
<h1 class="has-text-align-center has-x-large-font-size">Escritas</h1>
<p class="has-text-align-center has-medium-font-size">Ensaios, leituras e reflexões sobre saúde, território, ambiente, ciência, cultura e liberdade.</p>
</div></div>
<div class="alignwide lista-wrap">{card_grid(posts)}</div>"""
write("/escritas/", layout("Escritas | Tuany Flesch Pereira", pages["escritas"]["meta"].get("advanced_seo_description", ""),
                           "/escritas/", esc_body, current="/escritas/"))

# Páginas simples
for slug, cur in (("sobre", "/sobre/"), ("parcerias", "/parcerias/"), ("apoie", "/apoie/")):
    pg = pages[slug]
    title = pg["meta"].get("jetpack_seo_html_title") or f"{pg['title']} | Tuany Flesch Pereira"
    body = clean(pg["content"])
    if slug == "apoie":
        body = '<h1 class="screen-reader-text">Apoie</h1>' + body
    src, _ = thumb(pg)
    write(f"/{slug}/", layout(title, pg["meta"].get("advanced_seo_description", ""), f"/{slug}/",
                              f'<div class="entry-content page-{slug}">{body}</div>', current=cur, og_img=src))

# Posts
for p in posts:
    src, alt = thumb(p)
    title_tag = p["meta"].get("jetpack_seo_html_title") or f"{p['title']} | Tuany Flesch Pereira"
    desc = p["meta"].get("advanced_seo_description") or p["excerpt"]
    fig = f'<figure class="wp-block-post-featured-image"><img src="{url(src)}" alt="{esc(alt)}"></figure>' if src and p["slug"] not in SEM_CAPA_NA_PAGINA else ""
    post_content = clean(p['content'])
    if p["slug"] == "rap-letramento-critico-formacao-saude":
        # 17/12/2026 — introdução autobiográfica revisada e aprovada pela autora.
        post_content = re.sub("<p>Há palavras que funcionam como mapas dobrados\\. Cabem em uma linha, mas carregam escolhas teóricas, recusas, alianças e uma ideia de mundo\\. <strong>Letramento crítico, rap nacional, historiografia, resistência, ensino decolonial</strong>: reunidas, essas palavras talvez digam algo que a formação em saúde ainda escuta pouco\\.</p>\\s*<p>A articulação entre essas palavras é minha\\. Ela nasce da minha trajetória na enfermagem, na saúde coletiva e na docência, e da convicção de que o rap tem algo a ensinar a quem cuida\\. Este texto desdobra esse mapa sem pretender respostas definitivas: levanta ideias sobre o rap, o letramento, a história, a resistência e o decolonial, e sobre o que tudo isso pode dizer a quem vai cuidar de gente\\.</p>", "<p>Há palavras que funcionam como mapas dobrados. Cabem em uma linha, mas carregam escolhas teóricas, recusas, alianças e uma ideia de mundo.</p>\n\n<p><strong>Letramento crítico, rap nacional, historiografia, resistência, ensino decolonial.</strong></p>\n\n<p>Reunidas, essas palavras talvez digam algo que a formação em saúde ainda escuta pouco.</p>\n\n<p>A articulação entre elas é minha. Nasce de uma trajetória que atravessou uma brusca saída de casa, num tempo em que o “debaixo do meu teto, minhas regras” já não comportava essa sede de virar mundos que habita em mim.</p>\n\n<p>Passei a morar com uma amiga que me dizia: “Agora você mora longe da universidade. São três ônibus até lá... Viu? Não é fácil.”</p>\n\n<p>E foi assim, entre um terminal, outro e mais um tanto a pé, que fui cursando Enfermagem. Pelo caminho, comecei a perceber uma galera que, à noite, se reunia em rodas. Num bate e volta de rimas, sangue e versos, algumas coisas eu nem entendia. Outras me faziam pensar: peraí, isso eu estudo na faculdade!</p>\n\n<p>A falta de acesso aos serviços de saúde, as filas, a espera por exames, as desigualdades e as tantas maneiras de sobreviver diante da ausência do Estado. Eram temas que eu estudava nas aulas de Saúde Coletiva e de Políticas Públicas, mas que ali ganhavam outras palavras, outros sentidos e outras vozes.</p>\n\n<p>Com o tempo, fui construindo a convicção de que o rap tem muito a ensinar a quem cuida e a quem educa.</p>\n\n<p>Este texto desdobra esse mapa sem pretender oferecer respostas definitivas: levanta ideias sobre o rap, o letramento, a história, a resistência e o pensamento decolonial, e sobre o que tudo isso pode dizer a quem vai cuidar de gente e, especialmente, a quem vai ensinar quem vai cuidar da gente.</p>", post_content, count=1)
    body = f"""<div class="spacer-30"></div>
<div class="tfp-artigo-cabecalho constrained">
<h1 class="wp-block-post-title">{esc(p['title'])}</h1>
<div class="tfp-artigo-meta"><p class="tfp-autoria">Tuany Flesch Pereira</p><div class="wp-block-post-date"><time datetime="{p['date'][:10]}">{data_br(p)}</time></div></div>
{fig}
</div>
<div class="wp-block-post-content entry-content constrained">{post_content}</div>
<div class="tfp-sobre-autora"><p class="tfp-sa-titulo">Sobre a autora</p>
<p><strong>Tuany Flesch Pereira</strong> é enfermeira há mais de 15 anos, mestra em Saúde Coletiva e especialista em Saúde da Família e em Terapia Intensiva. Escreve sobre saúde, território, ambiente, cuidado e neurodiversidade. <a href="{url('/sobre/')}">Conheça a trajetória</a> · <a href="https://www.instagram.com/tuanyfp/">Instagram</a></p></div>
<section class="tfp-comentarios constrained" aria-label="Comentários"><h3>Comente este texto</h3>
<p>Sua leitura importa. Escreva o que este texto despertou em você, sem cadastro: o comentário chega direto por e-mail.</p>
<p><a class="tfp-comentar-btn" href="mailto:contato@emancipamundos.com?subject={urllib.parse.quote('Comentário: ' + p['title'])}">Enviar comentário por e-mail</a></p>
</section>"""
    write(post_path(p), layout(title_tag, desc, post_path(p), body, og_img=src,
                               body_class=f"single-post postid-{p['id']}", og_type="article"))

# Categorias
for slug, c in cats.items():
    ps = [p for p in posts if slug in p["cats"]]
    if not ps:
        continue
    body = f"""<div class="page-hero is-style-section-1"><div class="inner">
<h1 class="has-text-align-center has-x-large-font-size">{esc(c['name'])}</h1>
<p class="has-text-align-center has-medium-font-size">{esc(c['desc'])}</p></div></div>
<div class="alignwide lista-wrap">{card_grid(ps)}</div>"""
    write(f"/category/{slug}/", layout(f"{c['name']} | Tuany Flesch Pereira", c["desc"] or c["name"], f"/category/{slug}/", body))

# Tags
tags = {}
for p in posts:
    for slug, name in p["tags"]:
        tags.setdefault(slug, [name, []])[1].append(p)
for slug, (name, ps) in tags.items():
    body = f"""<div class="page-hero is-style-section-1"><div class="inner"><h1 class="has-text-align-center has-x-large-font-size">{esc(name)}</h1></div></div>
<div class="alignwide lista-wrap">{card_grid(ps)}</div>"""
    write(f"/tag/{slug}/", layout(f"{name} | Tuany Flesch Pereira", f"Escritas sobre {name}.", f"/tag/{slug}/", body))

# RSS (servido em /feed/ e /feed.xml)
def rss():
    its = []
    for p in posts[:20]:
        d = datetime.strptime(p["date_gmt"], "%Y-%m-%d %H:%M:%S")
        link = SITE + post_path(p)
        its.append(f"""<item><title>{esc(p['title'])}</title><link>{link}</link><guid isPermaLink="true">{link}</guid>
<pubDate>{d.strftime('%a, %d %b %Y %H:%M:%S +0000')}</pubDate><dc:creator>Tuany Flesch Pereira</dc:creator>
<description>{esc(p['excerpt'])}</description></item>""")
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:atom="http://www.w3.org/2005/Atom"><channel>
<title>Tuany Flesch Pereira</title><link>{SITE}</link><atom:link href="{SITE}/feed/" rel="self" type="application/rss+xml"/>
<description>Escritas em movimento: saúde, território e liberdade.</description><language>pt-BR</language>
{''.join(its)}
</channel></rss>
"""
write("/feed/", rss())
write("/feed.xml", rss())

# Sitemap e robots
urls = ["/", "/escritas/", "/sobre/", "/parcerias/", "/apoie/"] + [post_path(p) for p in posts] + \
       [f"/category/{s}/" for s in cats if any(s in p["cats"] for p in posts)]
write("/sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' +
      "".join(f"<url><loc>{SITE}{u}</loc></url>" for u in urls) + "</urlset>\n")
write("/robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")

# 404
write("/404.html", layout("Página não encontrada | Tuany Flesch Pereira", "Página não encontrada.", "/404.html",
      f'<div class="entry-content constrained" style="padding:4rem 0"><h1>Página não encontrada</h1><p>O endereço pode ter mudado. <a href="{url("/escritas/")}">Veja todas as escritas</a>.</p></div>'))

# Lista de imagens esperadas (para conferir a exportação de mídia)
imgs = sorted({upload_path(i["url"]) for i in items if i["type"] == "attachment"})
with open(os.path.join(HERE, "imagens-esperadas.txt"), "w") as f:
    f.write("\n".join(imgs) + "\n")
open(os.path.join(OUT, ".nojekyll"), "w").close()
for arq, destino, _ in CAPAS.values():
    d = os.path.join(OUT, destino.strip("/"))
    os.makedirs(os.path.dirname(d), exist_ok=True)
    shutil.copy(os.path.join(HERE, "capas", arq), d)
if not BASE:
    open(os.path.join(OUT, "CNAME"), "w").write("emancipamundos.com\n")
print(f"{len(posts)} posts, {len(pages)} páginas, {len(cats)} categorias, {len(tags)} tags, {len(imgs)} imagens esperadas")
