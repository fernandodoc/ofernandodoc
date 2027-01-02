"""Azulejos do blog: cada editoria tem um módulo; cada texto, uma montagem própria.

A montagem sai do endereço do texto, então a mesma capa se repete sempre.
Tudo é polígono, para desenhar igual em SVG (site) e PNG (imagem do WhatsApp).
"""
import math
import random

CORES = {
    "fe":          {"fundo": "#2446B8", "clara": "#C9D7FA", "forte": "#14286E", "ponto": "#F4B92B", "texto": "#FFFFFF"},
    "musica":      {"fundo": "#D2402A", "clara": "#FAD0C5", "forte": "#5B1410", "ponto": "#F4B92B", "texto": "#FFFFFF"},
    "livros":      {"fundo": "#1D6B5A", "clara": "#A8D5C2", "forte": "#0E3B32", "ponto": "#F4B92B", "texto": "#FFFFFF"},
    "cultura":     {"fundo": "#F4B92B", "clara": "#FFF0C7", "forte": "#D2402A", "ponto": "#2446B8", "texto": "#16211E"},
    "pensamentos": {"fundo": "#7A3E79", "clara": "#F2CFE2", "forte": "#40193F", "ponto": "#F08A6B", "texto": "#FFFFFF"},
}


def arco(cx, cy, r, a0, a1, n=24):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def quarto(r):
    return [(0, 0)] + arco(0, 0, r, 0, 90)


def caixa(x, y, l, a):
    return [(x, y), (x + l, y), (x + l, y + a), (x, y + a)]


def modulo(ed, sorteio):
    """Lista de (cor, polígono) num quadrado de 100 x 100, mais os giros permitidos."""
    v = sorteio.random()
    if ed == "fe":  # pétala: quatro juntas formam uma cruz em flor
        petala = arco(0, 100, 100, -90, 0) + arco(100, 0, 100, 90, 180)
        if v < .16:
            return [("clara", caixa(0, 0, 100, 100)), ("fundo", petala)], 4
        if v < .30:
            return [("forte", caixa(0, 0, 100, 100)), ("ponto", petala)], 4
        return [("fundo", caixa(0, 0, 100, 100)), ("clara", petala)], 4
    if ed == "musica":  # sulcos de disco
        a, b = ("clara", "fundo") if v < .5 else ("fundo", "clara")
        meio = "ponto" if v < .2 or v > .85 else "forte"
        return [(a, caixa(0, 0, 100, 100)), (b, quarto(100)), (a, quarto(78)), (b, quarto(56)), (meio, quarto(34))], 4
    if ed == "livros":  # lombadas na estante
        pecas, x = [("clara" if v < .5 else "fundo", caixa(0, 0, 100, 100))], 0
        cores = ["forte", "fundo", "ponto", "forte"] if v < .5 else ["forte", "clara", "forte", "ponto"]
        sorteio.shuffle(cores)
        larguras = [30, 20, 28, 22]
        sorteio.shuffle(larguras)
        for cor, l in zip(cores, larguras):
            alto = sorteio.choice([58, 72, 86, 100])
            pecas.append((cor, caixa(x, 100 - alto, l, alto)))
            x += l
        return pecas, 1
    if ed == "cultura":  # bandeirinhas de festa junina
        a, b = [("fundo", "forte"), ("clara", "ponto"), ("fundo", "clara"), ("clara", "forte"), ("forte", "clara")][int(v * 5)]
        bandeira = [(14, 0), (86, 0), (86, 100), (50, 64), (14, 100)]
        return [(a, caixa(0, 0, 100, 100)), (b, bandeira)], 1
    # pensamentos: luas que mudam de fase
    a, b = ("fundo", "clara") if v < .62 else ("clara", "fundo")
    c = "ponto" if v < .18 or v > .9 else ("forte" if v < .4 else b)
    return [(a, caixa(0, 0, 100, 100)), (b, arco(50, 50, 42, 90, 270)), (c, arco(50, 50, 42, -90, 90))], 4


def painel(ed, semente, colunas, linhas):
    """Devolve [(cor_hex, pontos)] do painel inteiro, em unidades de 100 por azulejo."""
    sorteio = random.Random(f"{ed}/{semente}")
    cores, saida = CORES[ed], []
    for l in range(linhas):
        for c in range(colunas):
            pecas, giros = modulo(ed, sorteio)
            # giro alternado forma flores e discos; às vezes um azulejo foge à regra
            giro = [[2, 3], [1, 0]][l % 2][c % 2] if giros == 4 else 0
            if giros == 4 and sorteio.random() < .28:
                giro = sorteio.randrange(4)
            for cor, pts in pecas:
                for _ in range(giro):
                    pts = [(100 - y, x) for x, y in pts]
                saida.append((cores[cor], [(x + c * 100, y + l * 100) for x, y in pts]))
    return saida


def svg(ed, semente, colunas, linhas):
    def n(v):
        return f"{v:.1f}".rstrip("0").rstrip(".")
    corpo = "".join(
        f'<path fill="{cor}" stroke="{cor}" d="M{"L".join(f"{n(x)} {n(y)}" for x, y in pts)}Z"/>' for cor, pts in painel(ed, semente, colunas, linhas))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {colunas * 100} {linhas * 100}" '
            f'preserveAspectRatio="xMidYMid slice"><g stroke-width=".7">{corpo}</g></svg>')


def imagem_compartilhar(destino, ed, semente, titulo, rotulo, fonte):
    """PNG de 1200 x 630: azulejos à esquerda, título à direita."""
    from PIL import Image, ImageDraw, ImageFont
    e = 2
    img = Image.new("RGB", (1200 * e, 630 * e), CORES[ed]["fundo"])
    d = ImageDraw.Draw(img)
    lado = 630 * e / 400
    for cor, pts in painel(ed, semente, 3, 4):
        d.polygon([(x * lado, y * lado) for x, y in pts], fill=cor)
    x0, largura = int(300 * lado) + 64 * e, 1200 * e - int(300 * lado) - 128 * e
    d.rectangle([int(300 * lado), 0, 1200 * e, 630 * e], fill=CORES[ed]["fundo"])

    def letra(tam, peso):
        f = ImageFont.truetype(str(fonte), tam * e)
        f.set_variation_by_axes([peso])
        return f
    for tam in (68, 60, 52, 46, 40, 34):
        f, linhas = letra(tam, 700), [""]
        for p in titulo.split():
            tentativa = (linhas[-1] + " " + p).strip()
            if d.textlength(tentativa, font=f) <= largura or not linhas[-1]:
                linhas[-1] = tentativa
            else:
                linhas.append(p)
        if len(linhas) * tam * 1.1 <= 400 and all(d.textlength(l, font=f) <= largura for l in linhas):
            break
    for i, l in enumerate(linhas):
        d.text((x0, (64 + i * tam * 1.1) * e), l, font=f, fill=CORES[ed]["texto"])
    d.text((x0, 540 * e), rotulo, font=letra(26, 500), fill=CORES[ed]["texto"])
    img.resize((1200, 630), Image.LANCZOS).quantize(160).save(destino, optimize=True)
