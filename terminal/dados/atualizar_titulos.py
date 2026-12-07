"""Gera terminal/dados/titulos.js e titulos.json com as taxas e preços do Tesouro Direto.

Fonte: Tesouro Transparente, conjunto "Taxas dos Títulos Ofertados pelo Tesouro Direto"
(CKAN df56aa42-484a-4a59-8184-7676580c81e3), arquivo PrecoTaxaTesouroDireto.csv.
Guarda o último dia disponível e o dia útil mais próximo de 30 dias antes, para mostrar a variação.
"""
import csv, io, json, sys, time, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

PASTA = Path(__file__).resolve().parent
PACOTE = "https://www.tesourotransparente.gov.br/ckan/api/3/action/package_show?id=df56aa42-484a-4a59-8184-7676580c81e3"


def pedir(url, tentativas=4):
    for t in range(tentativas):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "terminal-fc/1.0", "Cache-Control": "no-cache"})
            with urllib.request.urlopen(req, timeout=180) as r:
                return r.read()
        except Exception:
            if t == tentativas - 1:
                raise
            time.sleep(5 * (t + 1))


def url_csv():
    pacote = json.loads(pedir(PACOTE))["result"]
    for r in pacote["resources"]:
        if r.get("url", "").lower().endswith(".csv") and "precotaxa" in r["url"].lower():
            return r["url"]
    raise ValueError("CSV não encontrado no pacote")


def num(s):
    s = (s or "").strip().replace(".", "").replace(",", ".")
    return float(s) if s else None


def data(s):
    return datetime.strptime(s.strip(), "%d/%m/%Y").date()


def main():
    bruto = pedir(url_csv()).decode("latin-1")
    linhas = list(csv.DictReader(io.StringIO(bruto), delimiter=";"))
    col = {k.lower(): k for k in linhas[0]}
    pega = lambda nome: next(v for k, v in col.items() if nome in k)
    c_tipo, c_venc, c_base = pega("tipo"), pega("vencimento"), pega("data base")
    c_tc, c_tv, c_pc, c_pv = pega("taxa compra"), pega("taxa venda"), pega("pu compra"), pega("pu venda")
    datas = sorted({data(l[c_base]) for l in linhas})
    ultima = datas[-1]
    alvo = ultima - timedelta(days=30)
    anterior = max(d for d in datas if d <= alvo)
    def do_dia(d):
        out = {}
        for l in linhas:
            if data(l[c_base]) != d:
                continue
            venc = data(l[c_venc])
            out[(l[c_tipo].strip(), venc)] = {
                "tipo": l[c_tipo].strip(), "vencimento": venc.isoformat(),
                "taxa_compra": num(l[c_tc]), "taxa_venda": num(l[c_tv]),
                "pu_compra": num(l[c_pc]), "pu_venda": num(l[c_pv]),
            }
        return out
    hoje, antes = do_dia(ultima), do_dia(anterior)
    titulos = []
    for k, t in sorted(hoje.items(), key=lambda x: (x[0][0], x[0][1])):
        a = antes.get(k)
        t["taxa_venda_30d"] = a["taxa_venda"] if a else None
        titulos.append(t)
    agora = datetime.now(timezone(timedelta(hours=-3)))
    novo = {"atualizado_em": agora.strftime("%Y-%m-%d"), "data_base": ultima.isoformat(),
            "data_comparacao": anterior.isoformat(), "fonte": "Tesouro Transparente", "titulos": titulos}
    texto = json.dumps(novo, ensure_ascii=False, separators=(",", ":"))
    (PASTA / "titulos.json").write_text(texto + "\n", encoding="utf-8")
    (PASTA / "titulos.js").write_text("/* Gerado por atualizar_titulos.py. */\nwindow.TITULOS=" + texto + ";\n", encoding="utf-8")
    print(ultima, anterior, len(titulos), sorted({t["tipo"] for t in titulos}))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        print(f"aviso: títulos falharam ({e}); arquivos não alterados", file=sys.stderr)
        sys.exit(0)
