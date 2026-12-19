# -*- coding: utf-8 -*-
"""Monta a pagina HTML de um mapa a partir do markdown em dados/.
Uso: python -I ferramentas/gerar.py mirage nuke cache
Gera <id>.html na raiz. Nao e um build: roda quando a estrutura muda."""
import io, json, os, re, sys, unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MAPAS = [
    ("ancient", "Ancient", "de_ancient_radar_psd.png"),
    ("anubis",  "Anubis",  "de_anubis_radar_psd.png"),
    ("cache",   "Cache",   "de_cache_radar_psd.png"),
    ("dust2",   "Dust II", "de_dust2_radar_psd.png"),
    ("inferno", "Inferno", "de_inferno_radar_psd.png"),
    ("mirage",  "Mirage",  "de_mirage_radar_psd.png"),
    ("nuke",    "Nuke",    "de_nuke_radar_psd.png"),
]
NOME = {i: n for i, n, _ in MAPAS}

# -------------------------------------------------- texto

def limpa(t):
    t = t.replace("\u26a0\ufe0f", "").replace("\u26a0", "")
    t = t.replace(" \u2014 ", ": ").replace("\u2014", ",")
    t = t.replace("\u2013", "-").replace("\u00d7", "x")
    t = re.sub(r'"([^"]+)"', "\u201c\\1\u201d", t)
    return re.sub(r"\s{2,}", " ", t).strip()

def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def inline(t):
    t = esc(limpa(t))
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\*(.+?)\*", r"<i>\1</i>", t)
    t = re.sub(r"`(.+?)`", r"<code>\1</code>", t)
    return t

def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    t = re.sub(r"[^a-zA-Z0-9]+", "-", t).strip("-").lower()
    return t or "secao"

def rotulo(t):
    t = limpa(t)
    for corte in (" (", ":"):
        if corte in t:
            t = t.split(corte)[0]
    return t.strip()

# -------------------------------------------------- parse

def blocos(linhas):
    """Quebra linhas em blocos: ('p',txt) ('ul',[itens]) ('tabela',(cab,linhas)) ('nota',txt)"""
    out, i = [], 0
    while i < len(linhas):
        l = linhas[i].rstrip()
        if not l.strip():
            i += 1
        elif l.startswith("|"):
            bruto = []
            while i < len(linhas) and linhas[i].lstrip().startswith("|"):
                bruto.append(linhas[i].strip())
                i += 1
            celulas = [[c.strip() for c in r.strip("|").split("|")] for r in bruto]
            celulas = [c for c in celulas if not all(re.fullmatch(r":?-{2,}:?", x) for x in c)]
            if celulas:
                out.append(("tabela", (celulas[0], celulas[1:])))
        elif l.lstrip().startswith("- "):
            itens = []
            while i < len(linhas) and linhas[i].lstrip().startswith("- "):
                itens.append(linhas[i].lstrip()[2:].strip())
                i += 1
            out.append(("ul", itens))
        elif l.startswith(">"):
            txt = []
            while i < len(linhas) and linhas[i].startswith(">"):
                txt.append(linhas[i].lstrip("> ").strip())
                i += 1
            out.append(("nota", " ".join(txt)))
        else:
            txt = []
            while i < len(linhas) and linhas[i].strip() and not linhas[i].lstrip()[0] in "|->":
                txt.append(linhas[i].strip())
                i += 1
            if txt:
                out.append(("p", " ".join(txt)))
            else:
                i += 1
    return out

def ler(mid):
    cam = os.path.join(RAIZ, "dados", mid + ".md")
    linhas = io.open(cam, encoding="utf-8").read().split("\n")
    meta, secoes, cur, sub = {}, [], None, None
    cabeca = []
    for l in linhas:
        if l.startswith("## "):
            cur = {"titulo": l[3:].strip(), "corpo": [], "subs": []}
            secoes.append(cur)
            sub = None
        elif l.startswith("### ") and cur is not None:
            sub = {"titulo": l[4:].strip(), "corpo": []}
            cur["subs"].append(sub)
        elif l.startswith("# "):
            continue
        elif cur is None:
            cabeca.append(l)
        else:
            (sub["corpo"] if sub else cur["corpo"]).append(l)
    for b in blocos(cabeca):
        if b[0] == "ul":
            for it in b[1]:
                m = re.match(r"\*\*(.+?):\*\*\s*(.+)", it)
                if m:
                    meta[m.group(1).strip().lower()] = m.group(2).strip()
    for s in secoes:
        s["blocos"] = blocos(s["corpo"])
        for sb in s["subs"]:
            sb["blocos"] = blocos(sb["corpo"])
    return meta, secoes

# -------------------------------------------------- html dos blocos

def h_tabela(cab, corpo, largo=False):
    cls = "tbl tbl--wide" if largo else "tbl"
    o = ['<table class="%s">' % cls, "<thead><tr>"]
    o += ['<th scope="col">%s</th>' % inline(c) for c in cab]
    o.append("</tr></thead><tbody>")
    for r in corpo:
        o.append("<tr>" + "".join("<td>%s</td>" % inline(c) for c in r) + "</tr>")
    o.append("</tbody></table>")
    return "\n".join(o)

def h_blocos(bs, largo=False):
    o = []
    for tipo, dado in bs:
        if tipo == "p":
            o.append("<p>%s</p>" % inline(dado))
        elif tipo == "ul":
            o.append('<ul class="rows">' + "".join("<li>%s</li>" % inline(i) for i in dado) + "</ul>")
        elif tipo == "tabela":
            o.append(h_tabela(dado[0], dado[1], largo))
        elif tipo == "nota":
            o.append('<p class="warn">%s</p>' % inline(dado))
    return "\n".join(o)

def so_tabelas(sub):
    return sub["blocos"] and all(b[0] == "tabela" for b in sub["blocos"])

def h_sub(sub, largo=False):
    t = limpa(sub["titulo"])
    sub_p = ""
    if ": " in t and len(t.split(": ")[0]) < 40:
        cabeca, resto = t.split(": ", 1)
        t, sub_p = cabeca, "<p>%s</p>" % esc(resto[0].upper() + resto[1:])
    return '<div class="group"><h3 id="%s">%s</h3>%s\n%s</div>' % (
        slug(sub["titulo"]), esc(t), sub_p, h_blocos(sub["blocos"], largo))

def h_secao(s, surface, largo=False):
    cls = "sec" + (" sec--" + surface if surface else "")
    o = ['<section id="%s" class="%s">' % (slug(s["titulo"]), cls), '<div class="container">']
    o.append('<div class="sec__head"><h2>%s</h2></div>' % esc(limpa(s["titulo"])))
    o.append(h_blocos(s["blocos"], largo))
    subs = s["subs"]
    if subs:
        if all(so_tabelas(x) for x in subs):
            o.append('<div class="grid-tables">' + "\n".join(h_sub(x, True) for x in subs) + "</div>")
        elif len(subs) == 2 and not any(so_tabelas(x) for x in subs):
            o.append('<div class="sides">' + "\n".join(h_sub(x) for x in subs) + "</div>")
        else:
            o.append("\n".join(h_sub(x, largo) for x in subs))
    o += ["</div>", "</section>"]
    return "\n".join(o)

# -------------------------------------------------- granadas da mirage

def h_granadas():
    dados = json.load(io.open(os.path.join(RAIZ, "dados", "granadas-mirage.json"), encoding="utf-8"))
    o = ['<ul class="nades">']
    for g in dados:
        s = int(g["segundo"]); hhmm = "%d:%02d:%02d" % (s // 3600, s % 3600 // 60, s % 60)
        cls = "nade nade--key" if g.get("essencial") else "nade"
        o.append('<li class="%s">' % cls)
        o.append("<h3>%s: %s</h3>" % (esc(g["tipo"]), esc(limpa(g["alvo"]))))
        o.append('<p class="where">%s. %s</p>' % (esc(g["lado"]), esc(limpa(g["de_onde"]))))
        o.append("<p><b>Mira:</b> %s</p>" % esc(limpa(g["mira"])))
        o.append('<p><b>Arremesso:</b> %s. <a href="%s">Ver em <time>%s</time></a></p>'
                 % (esc(limpa(g["arremesso"])), esc(g["video"]), hhmm))
        o.append("</li>")
    o.append("</ul>")
    return "\n".join(o)

# -------------------------------------------------- pagina

def nav(mid):
    li = []
    for i, n, _ in MAPAS:
        atual = ' aria-current="page"' if i == mid else ""
        li.append('<li><a href="%s.html"%s>%s</a></li>' % (i, atual, n))
    return "\n".join(li)

def monta(mid):
    nome = NOME[mid]
    meta, secoes = ler(mid)
    ideia = next((s for s in secoes if s["titulo"].startswith("Ideia central")), None)
    if ideia:
        secoes.remove(ideia)
        bruto = ideia["blocos"][0][1]
        corte = re.search(r"(?<=[.!?])\s+", bruto)
        primeira, resto = (bruto[:corte.start()], bruto[corte.end():]) if corte else (bruto, "")
        lead = inline(primeira)
        resto = "<p>%s</p>" % inline(resto) if resto else ""
        desc = re.sub(r"<[^>]+>", "", lead)
    else:
        lead = desc = resto = ""
    carater = limpa(meta.get("caráter do mapa", meta.get("carater do mapa", "")))
    if carater:
        carater = carater[0].upper() + carater[1:]

    radares = [("de_nuke_radar_psd.png", "Andar de cima, bomb A"),
               ("de_nuke_lower_radar_psd.png", "Andar de baixo, bomb B")] if mid == "nuke" \
        else [(dict((i, f) for i, _, f in MAPAS)[mid], "")]
    figs = []
    for arq, cap in radares:
        figs.append('<span><img src="dados/mapas/%s" width="1024" height="1024" alt="" %s>%s</span>'
                    % (arq, 'fetchpriority="high"' if arq == radares[0][0] else 'loading="lazy"',
                       "<figcaption>%s</figcaption>" % esc(cap) if cap else ""))

    corpo, surfaces = [], ["", "sheet", "", "well"]
    for n, s in enumerate(secoes):
        if mid == "mirage" and s["titulo"].startswith("Granadas"):
            corpo.append('<section id="granadas" class="sec sec--sheet"><div class="container">'
                         '<div class="sec__head"><h2>Granadas</h2>'
                         '<p class="lead">As 46 do vídeo, com mira, arremesso e o minuto exato. '
                         'As de barra grossa são as essenciais.</p></div>'
                         + h_granadas() + "</div></section>")
        else:
            corpo.append(h_secao(s, surfaces[n % 4], mid == "cache"))

    saltos = "\n".join('<li><a href="#%s">%s</a></li>' % (slug(s["titulo"]), esc(rotulo(s["titulo"])))
                       for s in secoes)
    fontes = limpa(meta.get("fontes", meta.get("origem do conteúdo", "")))
    status = limpa(meta.get("status", ""))

    return """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(nome)s: guia de CS2</title>
<meta name="description" content="%(desc)s">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@500;600&amp;family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&amp;family=IBM+Plex+Mono:wght@400;500&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="css/site.css">
</head>
<body class="map m-%(mid)s">

<a class="skip" href="#main">Ir para o conteúdo</a>

<header class="slab">
  <div class="container">
    <a class="slab__mark" href="index.html">Guia de CS2</a>
    <nav aria-label="Mapas">
      <ul class="slab__maps">
%(nav)s
      </ul>
    </nav>
  </div>
</header>

<main id="main">

<section class="mhero">
  <div class="container">
    <div>
      <h1>%(nome)s</h1>
      <p class="lead">%(lead)s</p>
      %(resto)s
      <p class="mhero__meta">%(carater)s</p>
    </div>
    <figure>%(figs)s</figure>
  </div>
</section>

<nav class="jump" aria-label="Seções desta página">
  <div class="container">
    <ul>
%(saltos)s
    </ul>
  </div>
</nav>

%(corpo)s

</main>

<footer class="colophon">
  <div class="container">
    <p>Radar oficial do jogo, extraído dos arquivos. %(fontes)s</p>
    <p>%(status)s O jogo muda: teste cada granada e cada posição antes de levar para a partida.</p>
  </div>
</footer>

</body>
</html>
""" % dict(nome=esc(nome), mid=mid, desc=esc(desc[:155]), nav=nav(mid), lead=lead,
           carater=esc(carater), resto=resto, figs="\n".join(figs), saltos=saltos,
           corpo="\n\n".join(corpo), fontes=esc(fontes), status=esc(status))

if __name__ == "__main__":
    alvos = sys.argv[1:] or [i for i, _, _ in MAPAS]
    for mid in alvos:
        cam = os.path.join(RAIZ, mid + ".html")
        io.open(cam, "w", encoding="utf-8").write(monta(mid))
        print("gerou", mid + ".html")
