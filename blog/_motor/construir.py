"""Monta as páginas do blog a partir dos textos em blog/_textos.

Uso:  python blog/_motor/construir.py                          (site)
      python blog/_motor/construir.py --exemplos PASTA          (prévia, fora do site)
Roda sozinho no GitHub a cada texto salvo em blog/_textos (.github/workflows/blog.yml).
"""
import argparse
import datetime as dt
import json
import os
import re
import shutil
import sys
import unicodedata
from email.utils import format_datetime
from html import escape
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse
from zoneinfo import ZoneInfo

import yaml
from markdown_it import MarkdownIt

sys.path.insert(0, str(Path(__file__).parent))
import azulejos  # noqa: E402

MOTOR = Path(__file__).resolve().parent
BLOG = MOTOR.parent
RAIZ = BLOG.parent
DOMINIO = "https://www.fernandoclaudio.com.br"
FUSO = ZoneInfo("America/Sao_Paulo")
ZAP = "5516981180180"
MARCA = "<!-- página montada por blog/_motor/construir.py: edite o texto em blog/_textos, não aqui -->"
MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
EDITORIAS = {
    "fe": ("Fé", "Deus, a Palavra e a caminhada de todo dia."),
    "musica": ("Música", "O que ando ouvindo e por que vale o seu tempo."),
    "livros": ("Livros", "Leituras que indico e o que ficou de cada uma."),
    "cultura": ("Cultura", "Filmes, arte, lugares e costumes."),
    "pensamentos": ("Pensamentos", "Ideias soltas, sem assunto marcado."),
}
RESERVADOS = {*EDITORIAS, "todos", "painel", "fontes", "imagens", "azulejos", "compartilhar"}
md = MarkdownIt("commonmark", {"html": True, "typographer": True, "quotes": "“”‘’"}).enable(
    ["table", "strikethrough", "replacements", "smartquotes"])


ERROS = []


def aviso(msg):
    print("::warning::" + str(msg).replace("\n", " "))


def endereco(v):
    """'Fé e Música.' vira 'fe-e-musica'."""
    v = unicodedata.normalize("NFKD", str(v)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", v).strip("-")


def ler_cabecalho(texto):
    """Lê o cabeçalho; se alguém esqueceu as aspas (titulo: Fé: um começo), coloca e tenta de novo."""
    try:
        c = yaml.safe_load(texto)
    except yaml.YAMLError:
        linhas = []
        for linha in texto.splitlines():
            m = re.match(r"(\s*[^\s:#][^:]*:)[ \t]+(.+?)\s*$", linha)
            if m and not (m[2][0] in "\"'" and len(m[2]) > 1 and m[2][-1] == m[2][0] and m[2][0] not in m[2][1:-1]):
                linha = f"{m[1]} {json.dumps(m[2], ensure_ascii=False)}"
            linhas.append(linha)
        c = yaml.safe_load("\n".join(linhas))
    if not isinstance(c, dict):
        raise ValueError("o cabeçalho está vazio ou fora do modelo")

    def campos(d):
        return {endereco(k).replace("-", "_"): campos(v) if isinstance(v, dict) else v for k, v in d.items()}
    return campos(c)


def ler_data(v):
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    v = str(v or "").strip()
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})$", v)
    try:
        return dt.date(int(m[3]), int(m[2]), int(m[1])) if m else dt.date.fromisoformat(v[:10])
    except ValueError:
        raise ValueError("falta a data, no formato 2027-01-31") from None


def ligado(v):
    return v is True or endereco(v) in ("sim", "true")


def e(v):
    return escape(str(v or "").strip(), quote=True)


def link_seguro(v):
    v = str(v or "").strip()
    return v if re.match(r"https?://", v) else ""


def data_br(d):
    return f"{d.day}{'º' if d.day == 1 else ''} de {MESES[d.month - 1]} de {d.year}"


def tocador(url):
    """Endereço do YouTube ou do Spotify vira player; qualquer outro devolve vazio."""
    u = urlparse(url)
    casa = (u.hostname or "").removeprefix("www.").removeprefix("m.").removeprefix("music.")
    if casa in ("youtube.com", "youtu.be"):
        partes = [p for p in u.path.split("/") if p]
        vid = partes[0] if casa == "youtu.be" and partes else parse_qs(u.query).get("v", [""])[0]
        if not vid and len(partes) > 1 and partes[0] in ("shorts", "embed", "live"):
            vid = partes[1]
        if re.fullmatch(r"[\w-]{6,20}", vid):
            return (f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{vid}" title="Vídeo do YouTube" '
                    'loading="lazy" allow="encrypted-media; picture-in-picture; fullscreen" '
                    'referrerpolicy="strict-origin-when-cross-origin"></iframe></div>')
    if casa == "open.spotify.com":
        m = re.search(r"/(track|album|playlist|episode|show|artist)/(\w+)", u.path)
        if m:
            alto = 152 if m[1] in ("track", "episode") else 352
            return (f'<div class="audio"><iframe src="https://open.spotify.com/embed/{m[1]}/{m[2]}" height="{alto}" '
                    'title="Player do Spotify" loading="lazy" allow="encrypted-media; clipboard-write; fullscreen"></iframe></div>')
    return ""


def corpo_html(texto, r):
    html = md.render(texto)

    def troca(m):
        return tocador(m[1].replace("&amp;", "&")) or m[0]
    html = re.sub(r'<p>(?:<a href="[^"]*">)?(https?://[^\s<]+)(?:</a>)?</p>', troca, html)
    html = re.sub(r"<p>(?:—|–|--) ?(.*?)</p>\s*</blockquote>", r'<p class="fonte">\1</p></blockquote>', html, flags=re.S)
    html = re.sub(r'<p>(<img [^>]*?)title="([^"]*)"([^>]*>)</p>', r"<figure>\1\3<figcaption>\2</figcaption></figure>", html)
    html = html.replace("<img ", '<img loading="lazy" ')
    return re.sub(r'src="/blog/', f'src="{r}', html)


def ficha(v, campo):
    """Aceita a ficha completa do livro ou da música, ou só o nome."""
    return v if isinstance(v, dict) else {campo: v} if v else {}


def ler_textos(pastas, hoje, com_futuros=False):
    textos, usados = [], set()
    for arq in sorted(a for p in pastas for a in p.iterdir() if a.is_file() and not a.name.startswith(".")):
        try:
            m = re.match(r"\s*---\r?\n(.*?)\r?\n---\s*?(?:\r?\n(.*))?$", arq.read_text("utf-8-sig"), re.S)
            if not m:
                raise ValueError("falta o cabeçalho entre ---")
            c = ler_cabecalho(m[1])
            corpo = (m[2] or "").strip() or str(c.get("corpo") or "").strip()
            slug = endereco(re.sub(r"\.(md|markdown|txt)$", "", arq.name, flags=re.I))
            if ligado(c.get("rascunho")):
                continue
            if slug in RESERVADOS:  # um texto chamado "Fé" não pode ocupar a página do assunto
                slug += "-texto"
            if not slug:
                raise ValueError("o nome do arquivo precisa ter letras ou números")
            if slug in usados:
                raise ValueError(f"já existe outro texto com o endereço {slug}")
            if not str(c.get("titulo") or "").strip():
                raise ValueError("falta o título")
            data = ler_data(c.get("data"))
            if data > hoje and not com_futuros:
                print(f"Agendado para {data}: {slug}")
                continue
            ed = endereco(c.get("editoria") or "")
            if ed not in EDITORIAS:
                aviso(f"{arq.name}: editoria '{c.get("editoria")}' não existe; publicado em Pensamentos")
                ed = "pensamentos"
            limpo = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", md.render(re.sub(r"^https?://\S+$", "", corpo, flags=re.M)))).strip()
            resumo = str(c.get("resumo") or "").strip()
            if not resumo:
                from html import unescape
                resumo = unescape(limpo)
                resumo = resumo if len(resumo) < 160 else resumo[:160].rsplit(" ", 1)[0] + "…"
            textos.append({
                "slug": slug, "titulo": str(c["titulo"]).strip(), "data": data, "ed": ed, "resumo": resumo, "corpo": corpo,
                "limpo": limpo, "minutos": max(1, round(len(limpo.split()) / 200)), "destaque": ligado(c.get("destaque")),
                "capa": str(c.get("capa") or "").strip(), "capa_alt": str(c.get("capa_descricao") or "").strip(),
                "livro": ficha(c.get("livro"), "titulo"), "musica": ficha(c.get("musica"), "nome"),
            })
            usados.add(slug)
        except Exception as erro:  # um texto com problema não derruba os outros
            ERROS.append(f"{arq.name} ficou de fora: {erro}")
            aviso(ERROS[-1])
    textos.sort(key=lambda t: (t["data"], t["slug"]), reverse=True)
    return textos


class Montagem:
    def __init__(self, saida, textos, cfg, previa):
        self.saida, self.textos, self.cfg, self.previa = saida, textos, cfg, previa
        self.feitos = set()

    # ---------- utilidades ----------
    def base(self, r):
        """No site os endereços partem de /blog/, para abrir certo com ou sem a barra no fim."""
        return r if self.previa else "/blog/"

    def para(self, r, caminho=""):
        """Link interno; na prévia aponta direto para o index.html."""
        return (r + caminho + ("index.html" if self.previa else "")) or "./"

    def site(self, r, caminho):
        return f"{DOMINIO}/{caminho}" if self.previa else f"/{caminho}"

    def capa(self, t, r, prioridade=False):
        espera = 'fetchpriority="high"' if prioridade else 'loading="lazy"'
        if t["capa"]:
            fonte = re.sub(r"^/?blog/", r, t["capa"])
            return f'<img class="foto" src="{e(fonte)}" alt="{e(t["capa_alt"])}" {espera}>'
        return f'<img src="{r}azulejos/{t["slug"]}.svg" alt="" {espera}>'

    def gravar(self, caminho, html):
        destino = self.saida / caminho
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(html, "utf-8", newline="\n")
        self.feitos.add(destino)

    def pagina(self, caminho, r, titulo, descricao, conteudo, ed="", imagem=None, extra="", classe=""):
        url = f"{DOMINIO}/blog/{caminho}"
        imagem = imagem or f"{DOMINIO}/blog/compartilhar/blog.png"
        nome = e(self.cfg["nome"])
        menu = "".join(
            f'<a href="{self.para(r, k + "/")}"{" aria-current=page" if k == ed else ""} data-ed="{k}">{n}</a>'
            for k, (n, _) in EDITORIAS.items())
        faixa = '<p class="previa">Prévia com textos de exemplo. Nenhum deles vai para o site.</p>' if self.previa else ""
        pagina = f"""<!DOCTYPE html>
{MARCA}
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(descricao)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{'article' if classe == 'texto' else 'website'}">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="{nome}">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(descricao)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{e(imagem)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="alternate" type="application/rss+xml" title="{nome}" href="{r}feed.xml">
<link rel="preload" href="{r}fontes/gabarito.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}estilo.css">
<link rel="icon" href="{self.site(r, 'assets/marca/favicon.svg') if not self.previa else r + 'marca/favicon.svg'}" type="image/svg+xml">
{extra}</head>
<body{f' class="{classe}"' if classe else ''}{f' data-ed="{ed}"' if ed else ''}>
<a class="pular" href="#conteudo">Ir para o conteúdo</a>
{faixa}<header class="topo">
  <a class="nome" href="{self.para(r)}">{nome}</a>
  <nav aria-label="Assuntos">{menu}<a href="{self.para(r, 'todos/')}"{' aria-current=page' if ed == 'todos' else ''}>Buscar</a></nav>
</header>
<main id="conteudo">
{conteudo}
</main>
<footer class="pe">
  <div class="pe-sobre">
    <img src="{r + 'marca/fernando.jpg' if self.previa else '/assets/fernando-sorrindo-avatar.jpg'}" alt="Fernando Cláudio" width="96" height="96" loading="lazy">
    <p>{e(self.cfg.get('sobre'))}</p>
  </div>
  <nav aria-label="Rodapé">
    <a href="{self.para(r, 'todos/')}">Todos os textos</a>
    <a href="https://instagram.com/ofernandodoc" target="_blank" rel="noopener">Instagram</a>
    <a href="https://api.whatsapp.com/send/?phone={ZAP}" target="_blank" rel="noopener">WhatsApp</a>
    <a href="{r}feed.xml">RSS</a>
    <a href="{self.site(r, '')}">Meu trabalho com finanças e educação</a>
  </nav>
</footer>
<script src="{r}blog.js" defer></script>
</body>
</html>
"""
        self.gravar(f"{caminho}index.html", pagina)

    def cartao(self, t, r, nivel="h3"):
        return (f'<article class="cartao" data-ed="{t["ed"]}"><a href="{self.para(r, t["slug"] + "/")}">'
                f'<span class="capa">{self.capa(t, r)}</span><{nivel}>{e(t["titulo"])}</{nivel}></a>'
                f'<p>{e(t["resumo"])}</p><p class="meta"><b>{EDITORIAS[t["ed"]][0]}</b> {t["minutos"]} min de leitura</p></article>')

    def linha(self, t, r):
        return (f'<li data-ed="{t["ed"]}" data-slug="{t["slug"]}"><a href="{self.para(r, t["slug"] + "/")}">'
                f'<span class="capa">{self.capa(t, r)}</span><span><strong>{e(t["titulo"])}</strong>'
                f'<small><b>{EDITORIAS[t["ed"]][0]}</b> <time datetime="{t["data"]}">{data_br(t["data"])}</time></small></span></a></li>')

    # ---------- páginas ----------
    def inicio(self):
        ts, r, c = self.textos, self.base(""), []
        if not ts:
            c.append(f'<section class="abre" data-ed="fe"><div class="abre-capa"><img src="{r}azulejos/blog.svg" alt=""></div>'
                     f'<div class="abre-texto"><h1>{e(self.cfg.get("frase_vazio"))}</h1><p>{e(self.cfg["descricao"])}</p></div></section>')
        else:
            d = next((t for t in ts if t["destaque"]), ts[0])
            c.append(f'<h1 class="oculto">{e(self.cfg["nome"])}</h1><section class="abre" data-ed="{d["ed"]}">'
                     f'<a class="abre-capa" href="{self.para(r, d["slug"] + "/")}" tabindex="-1" aria-hidden="true">{self.capa(d, r, True)}</a>'
                     f'<div class="abre-texto"><a class="selo" href="{self.para(r, d["ed"] + "/")}">{EDITORIAS[d["ed"]][0]}</a>'
                     f'<h2><a href="{self.para(r, d["slug"] + "/")}">{e(d["titulo"])}</a></h2><p>{e(d["resumo"])}</p>'
                     f'<p class="meta">{data_br(d["data"])}, {d["minutos"]} min de leitura</p></div></section>')
            resto = [t for t in ts if t is not d]
            if resto:
                c.append('<section class="faixa"><h2>Últimos textos</h2><div class="ultimos">'
                         + "".join(self.cartao(t, r) for t in resto[:2])
                         + ('<ul class="lista">' + "".join(self.linha(t, r) for t in resto[2:7]) + "</ul>" if resto[2:] else "")
                         + f'</div><a class="mais" href="{self.para(r, "todos/")}">Ver todos os textos</a></section>')
        v = self.cfg.get("versiculo") or {}
        if v.get("texto"):
            c.append(f'<section class="versiculo"><blockquote><p>{e(v["texto"])}</p><footer>{e(v.get("referencia"))}</footer></blockquote></section>')
        discos = [t for t in ts if t["musica"].get("nome")][:5]
        livros = [t for t in ts if t["livro"].get("titulo")][:6]
        if discos or livros:
            b = '<section class="indica">'
            if livros:
                b += '<div class="estante" data-ed="livros"><h2>Para ler</h2><ul>' + "".join(
                    f'<li><a href="{self.para(r, t["slug"] + "/")}"><strong>{e(t["livro"]["titulo"])}</strong>'
                    f'<span>{e(t["livro"].get("autor"))}</span></a></li>' for t in livros) + "</ul></div>"
            if discos:
                b += '<div class="toca" data-ed="musica"><h2>Para ouvir</h2><ol>' + "".join(
                    f'<li><a href="{self.para(r, t["slug"] + "/")}"><strong>{e(t["musica"]["nome"])}</strong>'
                    f'<span>{e(t["musica"].get("artista"))}</span></a></li>' for t in discos) + "</ol></div>"
            c.append(b + "</section>")
        c.append('<section class="faixa"><h2>Escolha por onde começar</h2><div class="portas">' + "".join(
            f'<a class="porta" data-ed="{k}" href="{self.para(r, k + "/")}"><img src="{r}azulejos/ed-{k}.svg" alt="" loading="lazy">'
            f'<strong>{n}</strong><span>{desc}</span></a>' for k, (n, desc) in EDITORIAS.items()) + "</div></section>")
        dados = {"@context": "https://schema.org", "@type": "Blog", "name": self.cfg["nome"], "url": f"{DOMINIO}/blog/",
                 "description": self.cfg["descricao"], "author": {"@type": "Person", "name": "Fernando de Oliveira Cláudio"}}
        self.pagina("", r, self.cfg["nome"], self.cfg["descricao"], "\n".join(c), extra=self.jsonld(dados))

    def jsonld(self, d):
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False).replace("<", "\\u003c") + "</script>\n"

    def editoria(self, k):
        nome, desc = EDITORIAS[k]
        ts, r = [t for t in self.textos if t["ed"] == k], self.base("../")
        corpo = ('<section class="faixa"><div class="grade">' + "".join(self.cartao(t, r, "h2") for t in ts) + "</div></section>" if ts else
                 f'<section class="faixa"><p class="vazio">Ainda não publiquei nada em {nome}. '
                 f'<a href="{self.para(r, "todos/")}">Veja os outros textos</a>.</p></section>')
        self.pagina(f"{k}/", r, f"{nome} | {self.cfg['nome']}", desc,
                    f'<header class="secao"><div><h1>{nome}</h1><p>{desc}</p></div><img src="{r}azulejos/ed-{k}.svg" alt=""></header>' + corpo, ed=k)

    def todos(self):
        r, c, ano = self.base("../"), [], None
        for t in self.textos:
            if t["data"].year != ano:
                c.append(("</ul>" if ano else "") + f'<h2>{t["data"].year}</h2><ul class="lista">')
                ano = t["data"].year
            c.append(self.linha(t, r))
        if ano:
            c.append("</ul>")
        self.pagina("todos/", r, f"Todos os textos | {self.cfg['nome']}", "Todos os textos do blog, com busca.",
                    '<section class="arquivo"><h1>Todos os textos</h1><label for="busca">Buscar no blog</label>'
                    f'<input id="busca" type="search" autocomplete="off" placeholder="Uma palavra, um livro, uma música" data-indice="{r}indice.json">'
                    f'<p id="achados" role="status"></p><div id="resultado">{"".join(c)}</div></section>', ed="todos")

    def texto(self, t):
        r, ed = self.base("../"), t["ed"]
        url = f"{DOMINIO}/blog/{t['slug']}/"
        cartao_png = f"{DOMINIO}/blog/compartilhar/{t['slug']}.png"
        foto = DOMINIO + "/" + t["capa"].lstrip("/") if t["capa"].startswith(("/blog/", "blog/")) else ""
        caixas = ""
        l, m = t["livro"], t["musica"]
        if l.get("titulo"):
            alvo = link_seguro(l.get("link"))
            caixas += (f'<aside class="ficha" data-ed="livros"><div class="lombada" aria-hidden="true"></div><div><h2>O livro</h2><p><strong>{e(l["titulo"])}</strong></p>'
                       f'<p>{e(l.get("autor"))}</p>' + (f'<a href="{e(alvo)}" target="_blank" rel="noopener">Ver o livro</a>' if alvo else "") + "</div></aside>")
        if m.get("nome"):
            alvo = link_seguro(m.get("link"))
            som = tocador(alvo) if alvo else ""
            caixas += (f'<aside class="ficha" data-ed="musica"><div class="disco" aria-hidden="true"></div><div><h2>A música</h2><p><strong>{e(m["nome"])}</strong></p>'
                       f'<p>{e(m.get("artista"))}</p>' + (f'<a href="{e(alvo)}" target="_blank" rel="noopener">Ouvir</a>' if alvo and not som else "") + f"</div>{som}</aside>")
        mesmos = [x for x in self.textos if x is not t and x["ed"] == ed][:2]
        outros = [x for x in self.textos if x is not t and x not in mesmos]
        seguir = (mesmos + outros)[:3]
        zap = quote(f"{t['titulo']}\n{url}")
        conversa = quote(f"Oi, Fernando. Li o texto \"{t['titulo']}\" no seu blog e queria conversar.")
        dados = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": t["titulo"], "description": t["resumo"],
                 "datePublished": str(t["data"]), "inLanguage": "pt-BR", "mainEntityOfPage": url, "image": foto or cartao_png,
                 "articleSection": EDITORIAS[ed][0], "author": {"@type": "Person", "name": "Fernando de Oliveira Cláudio", "url": DOMINIO}}
        conteudo = f"""<article>
<header class="abre">
  <div class="abre-capa">{self.capa(t, r, True)}</div>
  <div class="abre-texto"><a class="selo" href="{self.para(r, ed + '/')}">{EDITORIAS[ed][0]}</a>
  <h1>{e(t['titulo'])}</h1><p>{e(t['resumo'])}</p>
  <p class="meta"><time datetime="{t['data']}">{data_br(t['data'])}</time>, {t['minutos']} min de leitura</p></div>
</header>
<div class="corpo">
{corpo_html(t['corpo'], r)}{caixas}
</div>
<div class="depois">
  <a class="botao" href="https://api.whatsapp.com/send?text={zap}" target="_blank" rel="noopener">Enviar no WhatsApp</a>
  <button class="botao vazado" type="button" data-copiar="{url}">Copiar link</button>
  <a class="conversa" href="https://api.whatsapp.com/send/?phone={ZAP}&amp;text={conversa}" target="_blank" rel="noopener">Quer conversar sobre isso? Me escreva.</a>
</div>
</article>
""" + (f'<section class="faixa"><h2>Continue lendo</h2><div class="grade">{"".join(self.cartao(x, r) for x in seguir)}</div></section>' if seguir else "")
        self.pagina(f"{t['slug']}/", r, f"{t['titulo']} | {self.cfg['nome']}", t["resumo"], conteudo, ed=ed,
                    imagem=foto or cartao_png, extra=self.jsonld(dados), classe="texto")

    # ---------- arquivos de apoio ----------
    def apoio(self):
        for p in ("azulejos", "compartilhar"):
            (self.saida / p).mkdir(parents=True, exist_ok=True)
        fonte = MOTOR / "Gabarito.ttf"
        self.gravar("azulejos/blog.svg", azulejos.svg("fe", "blog", 6, 5))
        for k in EDITORIAS:
            self.gravar(f"azulejos/ed-{k}.svg", azulejos.svg(k, "editoria", 4, 3))
        pngs = [("blog", "fe", self.cfg["nome"], "fernandoclaudio.com.br/blog")]
        for t in self.textos:
            self.gravar(f"azulejos/{t['slug']}.svg", azulejos.svg(t["ed"], t["slug"], 6, 5))
            pngs.append((t["slug"], t["ed"], t["titulo"], f"{EDITORIAS[t['ed']][0]} no {self.cfg['nome']}"))
        for slug, ed, titulo, rotulo in pngs:
            destino = self.saida / "compartilhar" / f"{slug}.png"
            azulejos.imagem_compartilhar(destino, ed, slug, titulo, rotulo, fonte)
            self.feitos.add(destino)
        self.gravar("indice.json", json.dumps(
            {t["slug"]: " ".join([t["titulo"], t["resumo"], EDITORIAS[t["ed"]][0], *(str(x) for x in t["livro"].values()),
                                  *(str(x) for x in t["musica"].values()), t["limpo"]]) for t in self.textos}, ensure_ascii=False))

        def hora(d):
            return format_datetime(dt.datetime.combine(d, dt.time(6), FUSO))
        itens = "".join(
            f"<item><title>{e(t['titulo'])}</title><link>{DOMINIO}/blog/{t['slug']}/</link><guid>{DOMINIO}/blog/{t['slug']}/</guid>"
            f"<pubDate>{hora(t['data'])}</pubDate><category>{EDITORIAS[t['ed']][0]}</category><description>{e(t['resumo'])}</description></item>"
            for t in self.textos[:30])
        self.gravar("feed.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{e(self.cfg["nome"])}</title>'
                    f'<link>{DOMINIO}/blog/</link><description>{e(self.cfg["descricao"])}</description><language>pt-BR</language>{itens}</channel></rss>\n')
        com_texto = [k for k in EDITORIAS if any(t["ed"] == k for t in self.textos)]
        urls = [("", None), *((f"{k}/", None) for k in com_texto)] + [(f"{t['slug']}/", t["data"]) for t in self.textos]
        self.gravar("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
            f"  <url><loc>{DOMINIO}/blog/{u}</loc>{f'<lastmod>{d}</lastmod>' if d else ''}</url>\n" for u, d in urls) + "</urlset>\n")

    def faxina(self):
        """Apaga o que sobrou de textos removidos ou que voltaram a rascunho."""
        for pag in self.saida.glob("*/index.html"):
            if pag not in self.feitos and MARCA in pag.read_text("utf-8")[:300]:
                shutil.rmtree(pag.parent)
        for p in ("azulejos", "compartilhar"):
            for arq in (self.saida / p).iterdir():
                if arq not in self.feitos:
                    arq.unlink()

    def tudo(self):
        self.apoio()
        self.inicio()
        self.todos()
        for k in EDITORIAS:
            self.editoria(k)
        for t in self.textos:
            self.texto(t)
        self.faxina()


def encolher_fotos(pasta):
    """Foto de celular vem enorme e com localização: reduz para 1600 px e tira os metadados."""
    from PIL import Image, ImageOps
    for arq in pasta.rglob("*"):
        if arq.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
            continue
        try:
            with Image.open(arq) as img:
                if max(img.size) <= 1600 and not img.getexif():
                    continue
                formato = img.format
                nova = ImageOps.exif_transpose(img)
                nova.thumbnail((1600, 1600))
                limpa = Image.new(nova.mode, nova.size)
                limpa.paste(nova)
            limpa.save(arq, formato, quality=82)
        except Exception as erro:
            aviso(f"foto {arq.name} não foi reduzida: {erro}")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--exemplos", metavar="PASTA", help="monta uma prévia com os textos de exemplo nessa pasta")
    a = a.parse_args()
    cfg = yaml.safe_load((BLOG / "_config/blog.yml").read_text("utf-8"))
    hoje = dt.datetime.now(FUSO).date()
    if a.exemplos:
        saida = Path(a.exemplos).resolve()
        if saida == BLOG or BLOG in saida.parents:
            sys.exit("A prévia precisa ficar fora da pasta do blog.")
        saida.mkdir(parents=True, exist_ok=True)
        cfg["versiculo"] = {"texto": "Porque Deus amou o mundo de tal maneira que deu o seu Filho unigênito, para que todo aquele que nele crê "
                            "não pereça, mas tenha a vida eterna.", "referencia": "João 3:16 (exemplo, você escolhe o versículo)"}
        for nome in ("estilo.css", "blog.js"):
            shutil.copy(BLOG / nome, saida / nome)
        shutil.copytree(BLOG / "fontes", saida / "fontes", dirs_exist_ok=True)
        (saida / "marca").mkdir(exist_ok=True)
        shutil.copy(RAIZ / "assets/marca/favicon.svg", saida / "marca/favicon.svg")
        shutil.copy(RAIZ / "assets/fernando-sorrindo-avatar.jpg", saida / "marca/fernando.jpg")
        textos = ler_textos([MOTOR / "exemplos"], hoje, com_futuros=True)
        Montagem(saida, textos, cfg, True).tudo()
    else:
        encolher_fotos(BLOG / "imagens")
        textos = ler_textos([BLOG / "_textos"], hoje)
        Montagem(BLOG, textos, cfg, False).tudo()
    print(f"{len(textos)} texto(s) no ar.")
    if os.environ.get("GITHUB_OUTPUT"):  # o workflow publica o resto e depois avisa por e-mail
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"erros={len(ERROS)}\n")


if __name__ == "__main__":
    main()
