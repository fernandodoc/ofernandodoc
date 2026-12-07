"""Confere se os links da Carta dos gestores e da Sala de inteligência ainda respondem.

Lê terminal/dados/cartas.js e sala.js, abre cada URL e grava links-status.js/.json com:
  ok          -> respondeu 2xx/3xx
  bloqueado   -> o site recusou o robô (401, 403, 429, 5xx); o link pode estar bom
  quebrado    -> 404/410 ou o domínio não existe mais (DNS)
  (timeout e conexão recusada contam como bloqueado: muitos sites barram robôs)
Nunca falha o workflow: só registra.
"""
import json, re, socket, ssl, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta
from pathlib import Path

AQUI = Path(__file__).parent
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"


def checar(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*", "Accept-Language": "pt-BR,pt;q=0.9"})
    try:
        with urllib.request.urlopen(req, timeout=25, context=ssl.create_default_context()) as r:
            return {"situacao": "ok", "http": r.status, "final": r.geturl()}
    except urllib.error.HTTPError as e:
        sit = "quebrado" if e.code in (404, 410) else "bloqueado"
        return {"situacao": sit, "http": e.code, "final": url}
    except Exception as e:  # DNS, TLS, timeout
        motivo = getattr(e, "reason", e)
        sit = "quebrado" if isinstance(motivo, socket.gaierror) else "bloqueado"
        return {"situacao": sit, "http": None, "final": url, "erro": type(motivo).__name__}


def main():
    texto = ""
    for nome in ("cartas.js", "sala.js"):
        linhas = (AQUI / nome).read_text(encoding="utf-8").splitlines()
        texto += "\n".join(l for l in linhas if not l.lstrip().startswith("//")) + "\n"
    urls = list(dict.fromkeys(re.findall(r'url:\s*"([^"]+)"', texto)))
    links = {}
    for u in urls:
        links[u] = checar(u)
        print(f"{links[u]['situacao']:9} {links[u]['http']} {u} -> {links[u]['final']}")
    agora = datetime.now(timezone(timedelta(hours=-3))).strftime("%Y-%m-%d")
    dados = {"verificado_em": agora, "links": links}
    (AQUI / "links-status.json").write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
    (AQUI / "links-status.js").write_text("window.LINKS_STATUS = " + json.dumps(dados, ensure_ascii=False) + ";\n", encoding="utf-8")


if __name__ == "__main__":
    main()
