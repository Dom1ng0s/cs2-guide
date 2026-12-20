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
ARQ = {i: f for i, _, f in MAPAS}

# As tres areas em que toda pagina se divide.
AREAS = [("a", "Bomb A"), ("b", "Bomb B"), ("meio", "Meio e rotas")]
AREA_NOME = dict(AREAS)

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

def sem_acento(t):
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()

def rotulo(t):
    t = limpa(t)
    for corte in (" (", ":"):
        if corte in t:
            t = t.split(corte)[0]
    return t.strip()

def mmss(s):
    s = int(s)
    return "%d:%02d:%02d" % (s // 3600, s % 3600 // 60, s % 60) if s >= 3600 \
        else "%d:%02d" % (s // 60, s % 60)

# -------------------------------------------------- a que area pertence

RE_A = re.compile(r"\b(a site|a main|a long|a short|lado a|(?:no|do|ao|pelo|o)\s+a\b|palace|jungle|stairs|apartament|cemiterio|graveyard|pit\b|varanda|balcony|outside|secret|garage|heaven|rafters|squeaky|donut|temple\b|highway|quad|truck)\b")
RE_B = re.compile(r"\b(b site|b main|b halls|b long|b short|lado b|(?:no|do|ao|pelo|o)\s+b\b|banana|coffin|tuneis|tunnels|tunel|vents|ramp\b|cave\b|shelf|jag\b|toxic|garagem|construction|dog house|checkers)\b")
RE_M = re.compile(r"\b(meio|mid\b|second mid|conector|connector|catwalk|xbox|agua|canais|window|janela|boiler|underpass|elbow|red\b|bridge|ponte)\b")

def area_de(txt, padrao=None):
    t = sem_acento(txt)
    for re_, a in ((RE_A, "a"), (RE_B, "b"), (RE_M, "meio")):
        if re_.search(t):
            return a
    return padrao

def area_prioridade(txt, padrao=None):
    """Quando o texto cita mais de uma area, vale a primeira que aparece."""
    t = sem_acento(txt)
    achados = []
    for re_, a in ((RE_A, "a"), (RE_B, "b"), (RE_M, "meio")):
        m = re_.search(t)
        if m:
            achados.append((m.start(), a))
    return min(achados)[1] if achados else padrao

AREA_GRANADA = {"a": "a", "b": "b", "meio": "meio", "long": "a", "banana": "b", "outside": "a"}

# -------------------------------------------------- parse do markdown

def blocos(linhas):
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

def dados_json(nome):
    cam = os.path.join(RAIZ, "dados", nome)
    if not os.path.exists(cam):
        return None
    return json.load(io.open(cam, encoding="utf-8"))

# -------------------------------------------------- html dos blocos

def h_tabela(cab, corpo):
    o = ['<table class="tbl">', "<thead><tr>"]
    o += ['<th scope="col">%s</th>' % inline(c) for c in cab]
    o.append("</tr></thead><tbody>")
    for r in corpo:
        # no celular a linha vira bloco, e cada valor leva o nome da coluna
        o.append("<tr>" + "".join(
            '<td data-th="%s">%s</td>' % (esc(limpa(cab[i])), inline(c))
            if i and len(cab) > 2 and i < len(cab) else "<td>%s</td>" % inline(c)
            for i, c in enumerate(r)) + "</tr>")
    o.append("</tbody></table>")
    return "\n".join(o)

def h_blocos(bs):
    o = []
    for tipo, dado in bs:
        if tipo == "p":
            o.append("<p>%s</p>" % inline(dado))
        elif tipo == "ul":
            o.append('<ul class="rows">' + "".join("<li>%s</li>" % inline(i) for i in dado) + "</ul>")
        elif tipo == "tabela":
            o.append(h_tabela(dado[0], dado[1]))
        elif tipo == "nota":
            o.append('<p class="warn">%s</p>' % inline(dado))
    return "\n".join(o)

def h_itens(itens):
    return '<ul class="rows">' + "".join("<li>%s</li>" % inline(i) for i in itens) + "</ul>"

# -------------------------------------------------- granadas

ICONE = {"Smoke": "smoke", "Flash": "flash", "Molotov": "molotov", "HE": "he"}

def h_nade(g, vid_smokes=None):
    cls = "nade nade--key" if g.get("essencial") else "nade"
    seg = g["segundo"]
    o = ['<li class="%s" data-lado="%s" data-tipo="%s" data-area="%s" data-busca="%s">'
         % (cls, g["lado"], g["tipo"], AREA_GRANADA.get(g.get("area", "").lower(), "meio"),
            esc(sem_acento(" ".join(str(g.get(k) or "") for k in ("alvo", "de_onde", "tipo", "lado")))))]
    o.append('<p class="nade__tag"><span class="chip chip--%s">%s</span>'
             '<span class="chip chip--lado">%s</span></p>'
             % (ICONE.get(g["tipo"], "smoke"), esc(g["tipo"]), esc(g["lado"])))
    if g.get("essencial"):
        o[-1] = o[-1].replace("</p>", '<span class="chip chip--key">Essencial</span></p>')
    o.append("<h4>%s</h4>" % esc(limpa(g["alvo"])))
    o.append('<p class="where">De: %s</p>' % esc(limpa(g["de_onde"])))
    if g.get("mira"):
        o.append("<p><b>Mira:</b> %s</p>" % esc(limpa(g["mira"])))
    if g.get("arremesso"):
        o.append("<p><b>Arremesso:</b> %s</p>" % esc(limpa(g["arremesso"])))
    o.append('<p class="nade__ver"><button type="button" class="seek" data-seg="%d" data-src="%s">'
             'Ver em <time>%s</time></button></p>' % (seg, g.get("fonte", "guia"), mmss(seg)))
    o.append("</li>")
    return "\n".join(o)

TIPO_POR_TITULO = (
    ("molotov", "Molotov"), ("molot", "Molotov"), ("flash", "Flash"),
    ("he\b", "HE"), ("nade", "HE"), ("granada", "HE"),
)

def granadas_do_video(v):
    """Quando o mapa ainda nao tem lineup escrito, os capitulos do video de
    smokes ja sao a lista de granadas: cada uma no seu segundo."""
    vid = v["smokes"]["id"]
    out = []
    for n, (s, t) in enumerate(v["smokes"]["capitulos"], 1):
        baixo = sem_acento(t)
        tipo = "Smoke"
        for chave, val in TIPO_POR_TITULO:
            if re.search(chave, baixo):
                tipo = val
                break
        lado = "CT" if re.search(r"\b(defensiv|retake|ct side)", baixo) else "TR"
        out.append({"id": "v%d" % n, "lado": lado, "tipo": tipo, "alvo": t,
                    "de_onde": v["smokes"]["canal"] + " mostra o lineup no vídeo",
                    "mira": None, "arremesso": None, "segundo": s, "essencial": False,
                    "area": area_de(t, "meio"), "fonte": "smokes",
                    "video": "https://www.youtube.com/watch?v=%s&t=%ds" % (vid, s)})
    return out

def h_granadas(granadas, area=None):
    sel = [g for g in granadas
           if area is None or AREA_GRANADA.get(str(g.get("area", "")).lower(), "meio") == area]
    if not sel:
        return ""
    return '<ul class="nades">' + "\n".join(h_nade(g) for g in sel) + "</ul>"

# -------------------------------------------------- video

def h_video(v, mid):
    """O teatro: um player so, alimentado por todo botao .seek da pagina."""
    guia, smk = v["guia"], v["smokes"]
    caps = "\n".join(
        '<li><button type="button" class="seek" data-seg="%d" data-src="guia">'
        '<time>%s</time><span>%s</span></button></li>' % (s, mmss(s), esc(t))
        for s, t in guia["capitulos"])
    smokes = "\n".join(
        '<li><button type="button" class="seek" data-seg="%d" data-src="smokes">'
        '<time>%s</time><span>%s</span></button></li>' % (s, mmss(s), esc(t))
        for s, t in smk["capitulos"])
    return """
<section id="video" class="sec sec--dark">
  <div class="container">
    <div class="sec__head">
      <h2>O vídeo</h2>
      <p class="lead">Dois vídeos ficam neste player: o guia do mapa e o das smokes.
      Todo horário desta página (capítulo, tática ou granada) abre no segundo certo, sem tirar você do lugar.</p>
    </div>
    <div class="teatro">
      <div class="teatro__palco">
        <div class="frame-slot" id="slot">
        <div class="dock" id="dock">
        <div class="frame" id="palco"
             data-guia="%(gid)s" data-smokes="%(sid)s"
             data-guia-titulo="%(gtit)s" data-smokes-titulo="%(stit)s">
          <button type="button" class="frame__play seek" data-seg="0" data-src="guia">
            <span class="frame__icon" aria-hidden="true"></span>
            <span>Abrir o guia do mapa</span>
          </button>
          <p class="frame__nota">O player carrega do YouTube só quando você pede.</p>
        </div>
        <div class="dock__bar" id="dock-bar" hidden>
          <button type="button" data-dock="voltar">Ir para o vídeo</button>
          <button type="button" data-dock="fechar">Fechar</button>
        </div>
        </div>
        </div>
        <p class="teatro__creditos" id="creditos">
          Guia: <a href="https://www.youtube.com/watch?v=%(gid)s">%(gtit)s</a>, de %(gcan)s.
          Smokes: <a href="https://www.youtube.com/watch?v=%(sid)s">%(stit)s</a>, de %(scan)s.
        </p>
      </div>
      <div class="teatro__indice">
        <div class="tabs" role="tablist" aria-label="Índice do vídeo">
          <button type="button" role="tab" aria-selected="true" aria-controls="cap-guia" id="tab-guia">Guia do mapa</button>
          <button type="button" role="tab" aria-selected="false" aria-controls="cap-smokes" id="tab-smokes">Smokes, uma a uma</button>
        </div>
        <ol class="caps" id="cap-guia" role="tabpanel" aria-labelledby="tab-guia">
%(caps)s
        </ol>
        <ol class="caps" id="cap-smokes" role="tabpanel" aria-labelledby="tab-smokes" hidden>
%(smokes)s
        </ol>
      </div>
    </div>
  </div>
</section>""" % dict(gid=guia["id"], sid=smk["id"], gtit=esc(guia["titulo"]), stit=esc(smk["titulo"]),
                     gcan=esc(guia["canal"]), scan=esc(smk["canal"]), caps=caps, smokes=smokes)

def caps_da_area(v, area):
    """Capitulos do guia que falam daquela area."""
    out = []
    for s, t in v["guia"]["capitulos"]:
        if area_de(t) == area:
            out.append((s, t))
    return out

# -------------------------------------------------- radar

def h_radar(mid, mapa_json, areas_usadas):
    arqs = [(ARQ[mid], "")]
    if mid == "nuke":
        arqs = [("de_nuke_radar_psd.png", "Andar de cima, bomb A"),
                ("de_nuke_lower_radar_psd.png", "Andar de baixo, bomb B")]
    r = (mapa_json or {}).get("radar", {})

    def pin(destino, texto, p, cls="pin"):
        return ('<a class="%s %s--%s" href="#%s" style="left:%.1f%%;top:%.1f%%">'
                '<span>%s</span></a>' % (cls, "pin", destino, destino,
                                         p[0] * 100, p[1] * 100, texto))

    por_radar = {0: [], 1: []}
    if mid == "nuke":
        # os dois bombs ficam um em cima do outro: um alfinete por andar
        if r.get("bomb_a") and "a" in areas_usadas:
            por_radar[0].append(pin("a", "A", r["bomb_a"]))
        if r.get("bomb_b") and "b" in areas_usadas:
            por_radar[1].append(pin("b", "B", r["bomb_b"]))
    else:
        for chave, destino, texto in (("bomb_a", "a", "A"), ("bomb_b", "b", "B")):
            p = r.get(chave)
            if p and destino in areas_usadas:
                por_radar[0].append(pin(destino, texto, p))
        if "meio" in areas_usadas and r.get("bomb_a") and r.get("bomb_b"):
            a, b = r["bomb_a"], r["bomb_b"]
            por_radar[0].append(pin("meio", "Meio",
                                    [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]))
    figs = []
    for n, (arq, cap) in enumerate(arqs):
        figs.append(
            '<div class="radar"%s>'
            '<img src="dados/mapas/%s" width="1024" height="1024" alt="Radar oficial" %s>'
            '%s%s</div>'
            % (' data-andar="%d"' % n if len(arqs) > 1 else "",
               arq, 'fetchpriority="high"' if n == 0 else 'loading="lazy"',
               "\n".join(por_radar[n]),
               "<p class='radar__cap'>%s</p>" % esc(cap) if cap else ""))
    troca = ""
    if len(arqs) > 1:
        troca = ('<div class="andares" role="group" aria-label="Andar">'
                 '<button type="button" data-andar="0" aria-pressed="true">Andar de cima</button>'
                 '<button type="button" data-andar="1" aria-pressed="false">Andar de baixo</button>'
                 '</div>')
    return '<figure class="mhero__radar">%s%s</figure>' % ("\n".join(figs), troca)

# -------------------------------------------------- montagem por area

def coleta(secoes):
    """Distribui o conteudo do markdown entre as tres areas e o que e geral."""
    por_area = {a: {"callouts": [], "ct": [], "tr": [], "notas": []} for a, _ in AREAS}
    geral = {"ct": [], "tr": [], "resto": []}

    for s in secoes:
        t = sem_acento(s["titulo"])
        if t.startswith("ideia central"):
            continue
        if t.startswith("callouts"):
            for sb in s["subs"]:
                a = area_de(sb["titulo"])
                alvo = por_area[a]["callouts"] if a else None
                if alvo is None:
                    geral["resto"].append(("Callouts: " + limpa(sb["titulo"]), sb["blocos"]))
                else:
                    alvo.append((limpa(sb["titulo"]), sb["blocos"]))
            continue
        if t.startswith("leia antes"):
            for sb in s["subs"]:
                lado = "ct" if "ct" in sem_acento(sb["titulo"]) else "tr"
                for tipo, dado in sb["blocos"]:
                    if tipo != "ul":
                        continue
                    for it in dado:
                        a = area_prioridade(it)
                        (por_area[a][lado] if a else geral[lado]).append(it)
            continue
        if t.startswith("estrategias tr") or t.startswith("posicoes e jogadas tr"):
            espalha(s, por_area, geral, "tr")
            continue
        if t.startswith("posicoes ct") or t.startswith("setup ct"):
            espalha(s, por_area, geral, "ct")
            continue
        if t.startswith("granadas"):
            continue
        geral["resto"].append((limpa(s["titulo"]), s["blocos"] +
                               [(x[0], x[1]) for sb in s["subs"] for x in
                                [("p", "<<%s>>" % sb["titulo"])] + sb["blocos"]]))
    return por_area, geral

def espalha(s, por_area, geral, lado):
    """Manda cada bullet ou subsecao para a area que ela cita."""
    for tipo, dado in s["blocos"]:
        if tipo == "ul":
            for it in dado:
                a = area_prioridade(it)
                (por_area[a][lado] if a else geral[lado]).append(it)
        elif tipo == "p":
            # "Variações:" só apresenta a lista, e a lista vai para cada área
            if not str(dado).rstrip().endswith(":"):
                geral[lado].append(dado)
        else:
            geral["resto"].append((limpa(s["titulo"]), [(tipo, dado)]))
    for sb in s["subs"]:
        a = area_prioridade(sb["titulo"])
        itens = []
        for tipo, dado in sb["blocos"]:
            if tipo == "ul":
                itens += dado
            elif tipo == "p":
                itens.append(dado)
        # jogadas solo nao tem uma area so: cada uma vai para a que ela cita
        if not a and sem_acento(sb["titulo"]).startswith("jogadas solo"):
            for it in itens:
                dela = area_prioridade(it)
                (por_area[dela][lado] if dela else geral[lado]).append("**Jogada solo.** " + it)
            continue
        cabeca = "**%s:**" % rotulo(sb["titulo"])
        if a:
            por_area[a][lado].append(cabeca + " " + (itens[0] if itens else ""))
            por_area[a][lado] += itens[1:]
        else:
            geral[lado].append(cabeca + " " + (itens[0] if itens else ""))
            geral[lado] += itens[1:]

def h_area(mid, chave, titulo, bloco, granadas, v):
    partes = []
    caps = caps_da_area(v, chave)
    if caps:
        partes.append('<div class="verno"><p>Ver no vídeo</p><ul>' + "".join(
            '<li><button type="button" class="seek" data-seg="%d" data-src="guia">'
            '<time>%s</time> %s</button></li>' % (s, mmss(s), esc(t)) for s, t in caps) + "</ul></div>")
    if bloco["callouts"]:
        g = []
        for nome, bs in bloco["callouts"]:
            g.append('<div class="group"><h3>%s</h3>%s</div>' % (esc(nome), h_blocos(bs)))
        partes.append('<div class="group-set"><h3 class="group-set__t">Como se fala</h3>'
                      + "\n".join(g) + "</div>")
    lados = []
    if bloco["ct"]:
        lados.append('<div class="group group--ct"><h3>De CT</h3>%s</div>' % h_itens(bloco["ct"]))
    if bloco["tr"]:
        lados.append('<div class="group group--tr"><h3>De TR</h3>%s</div>' % h_itens(bloco["tr"]))
    if lados:
        partes.append('<div class="sides">' + "\n".join(lados) + "</div>")
    n = sum(1 for g in granadas if AREA_GRANADA.get(str(g.get("area", "")).lower(), "meio") == chave)
    if n:
        quantas = "Ver a granada" if n == 1 else "Ver as %d granadas" % n
        partes.append('<button type="button" class="area__nades" data-area="%s">%s: %s</button>'
                      % (chave, quantas, esc(titulo)))
    if not partes:
        return ""
    return """
<div class="area" id="%(id)s" role="tabpanel" aria-labelledby="seg-%(id)s">
<h2>%(titulo)s</h2>
%(corpo)s
</div>""" % dict(id=chave, titulo=esc(titulo), corpo="\n".join(partes))

def h_areas(paineis):
    """Uma secao so: um controle segmentado escolhe o bombsite ou o meio."""
    if not paineis:
        return ""
    botoes = "".join(
        '<button type="button" role="tab" id="seg-%s" aria-controls="%s" aria-selected="false">%s</button>'
        % (c, c, esc(t)) for c, t, _ in paineis)
    return """
<section id="areas" class="sec sec--area">
  <div class="container">
    <div class="seg" role="tablist" aria-label="Área do mapa" hidden>%s</div>
%s
  </div>
</section>""" % (botoes, "\n".join(h for _, _, h in paineis))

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
    videos = dados_json("videos.json")[mid]
    granadas = dados_json("granadas-%s.json" % mid)
    do_video = granadas is None
    if do_video:
        granadas = granadas_do_video(videos)
    manifesto = dados_json("mapas.json") or {"mapas": []}
    mapa_json = next((m for m in manifesto["mapas"] if m["id"] == "de_" + mid), None)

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

    por_area, geral = coleta(secoes)
    usadas = [a for a, _ in AREAS if any(por_area[a].values())
              or h_granadas(granadas, a)]

    corpo = [h_video(videos, mid)]
    paineis = [(c, t, h_area(mid, c, t, por_area[c], granadas, videos)) for c, t in AREAS if c in usadas]
    paineis = [p for p in paineis if p[2]]
    corpo.append(h_areas(paineis))

    # todas as granadas, com filtro
    if granadas:
        com_mira = sum(1 for g in granadas if g.get("mira"))
        if do_video:
            nota = ("As %d granadas do vídeo de smokes, cada uma no seu segundo. "
                    "A mira e o arremesso estão no vídeo: clique no horário." % len(granadas))
        else:
            nota = ("As %d granadas do vídeo-guia, cada uma no seu segundo." % len(granadas))
            if com_mira == len(granadas):
                nota += " Todas com mira e arremesso escritos."
            elif com_mira:
                nota += (" %d delas com mira e arremesso escritos; nas outras, "
                         "o lineup está no vídeo." % com_mira)
            else:
                nota += " A mira e o arremesso estão no vídeo: clique no horário."
        corpo.append("""
<section id="granadas" class="sec sec--sheet">
  <div class="container">
    <div class="sec__head">
      <h2>Todas as granadas</h2>
      <p class="lead">%(nota)s As essenciais vêm marcadas.</p>
    </div>
    <div class="filtros" role="group" aria-label="Filtrar granadas">
      <label class="busca"><span>Buscar</span>
        <input type="search" id="f-busca" placeholder="janela, cave, banana…" autocomplete="off"></label>
      <div class="pills" data-filtro="area">
        <button type="button" data-v="" aria-pressed="true">Todas</button>
        <button type="button" data-v="a" aria-pressed="false">A</button>
        <button type="button" data-v="b" aria-pressed="false">B</button>
        <button type="button" data-v="meio" aria-pressed="false">Meio</button>
      </div>
      <div class="pills" data-filtro="lado">
        <button type="button" data-v="" aria-pressed="true">TR e CT</button>
        <button type="button" data-v="TR" aria-pressed="false">TR</button>
        <button type="button" data-v="CT" aria-pressed="false">CT</button>
      </div>
      <div class="pills" data-filtro="tipo">
        <button type="button" data-v="" aria-pressed="true">Tudo</button>
        <button type="button" data-v="Smoke" aria-pressed="false">Smoke</button>
        <button type="button" data-v="Flash" aria-pressed="false">Flash</button>
        <button type="button" data-v="Molotov" aria-pressed="false">Molotov</button>
        <button type="button" data-v="HE" aria-pressed="false">HE</button>
      </div>
      <p class="conta" id="conta" aria-live="polite"></p>
    </div>
%(lista)s
    <p class="vazio" id="vazio" hidden>Nenhuma granada com esses filtros.</p>
  </div>
</section>""" % dict(nota=esc(nota), lista=h_granadas(granadas)))

    # o que nao e de um site so
    gerais = []
    if geral["ct"] or geral["tr"]:
        lados = []
        if geral["ct"]:
            lados.append('<div class="group group--ct"><h3>De CT</h3>%s</div>' % h_itens(geral["ct"]))
        if geral["tr"]:
            lados.append('<div class="group group--tr"><h3>De TR</h3>%s</div>' % h_itens(geral["tr"]))
        gerais.append('<div class="sides">' + "\n".join(lados) + "</div>")
    for titulo, bs in geral["resto"]:
        html = h_blocos([(t, d) for t, d in bs if not (t == "p" and str(d).startswith("<<"))])
        subs = [str(d)[2:-2] for t, d in bs if t == "p" and str(d).startswith("<<")]
        extra = ""
        if subs:
            # subsecoes viram h3 na ordem em que aparecem
            html = ""
            buf, cur = [], None
            for t, d in bs:
                if t == "p" and str(d).startswith("<<"):
                    if cur:
                        buf.append('<div class="group"><h3>%s</h3>%s</div>' % (esc(limpa(cur[0])), h_blocos(cur[1])))
                    cur = (str(d)[2:-2], [])
                elif cur:
                    cur[1].append((t, d))
                else:
                    html += h_blocos([(t, d)])
            if cur:
                buf.append('<div class="group"><h3>%s</h3>%s</div>' % (esc(limpa(cur[0])), h_blocos(cur[1])))
            extra = "\n".join(buf)
        gerais.append('<div class="group"><h3>%s</h3>%s%s</div>' % (esc(titulo), html, extra))
    if gerais:
        corpo.append("""
<section id="geral" class="sec sec--well">
  <div class="container">
    <div class="sec__head"><h2>O que vale para o mapa inteiro</h2></div>
%s
  </div>
</section>""" % "\n".join(gerais))

    saltos = [("video", "O vídeo")]
    saltos += [(a, AREA_NOME[a]) for a, _ in AREAS if a in usadas]
    if granadas:
        saltos.append(("granadas", "Granadas"))
    if gerais:
        saltos.append(("geral", "Mapa inteiro"))
    saltos_html = "\n".join('<li><a href="#%s">%s</a></li>' % (i, esc(t)) for i, t in saltos)

    fontes = limpa(meta.get("fontes", meta.get("origem do conteúdo", "")))
    status = limpa(meta.get("status", ""))
    if status:
        status = status[0].upper() + status[1:]

    return """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(nome)s: guia de CS2</title>
<meta name="description" content="%(desc)s">
<link rel="stylesheet" href="css/site.css">
<link rel="stylesheet" href="css/mapas/%(mid)s.css">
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
    <div class="mhero__texto">
      <h1>%(nome)s</h1>
      <p class="lead">%(lead)s</p>
      %(resto)s
%(carater)s
    </div>
%(radar)s
  </div>
</section>

<nav class="jump" id="jump" aria-label="Seções desta página">
  <div class="container">
    <a class="jump__mapa" href="#main">%(nome)s</a>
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
    <p>Vídeos de terceiros, embutidos do YouTube e creditados na seção do vídeo.</p>
    <p>%(status)s O jogo muda: teste cada granada e cada posição antes de levar para a partida.</p>
  </div>
</footer>

<script src="js/mapa.js" defer></script>
</body>
</html>
""" % dict(nome=esc(nome), mid=mid, desc=esc(desc[:155]), nav=nav(mid), lead=lead,
           carater=('<p class="mhero__meta">%s</p>' % esc(carater)) if carater else "", resto=resto, saltos=saltos_html,
           radar=h_radar(mid, mapa_json, usadas),
           corpo="\n\n".join(corpo), fontes=inline(fontes), status=inline(status))

if __name__ == "__main__":
    alvos = sys.argv[1:] or [i for i, _, _ in MAPAS]
    for mid in alvos:
        cam = os.path.join(RAIZ, mid + ".html")
        io.open(cam, "w", encoding="utf-8").write(monta(mid))
        print("gerou", mid + ".html")
