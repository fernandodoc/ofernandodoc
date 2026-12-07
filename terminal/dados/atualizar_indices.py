"""Gera terminal/dados/indices.js e indices.json: variações mensais (%) para a Calculadora Cidadão.

Séries do Banco Central (SGS): 433 IPCA, 188 INPC, 189 IGP-M, 4390 Selic acumulada no mês, 4391 CDI acumulado no mês.
Busca em janelas de 10 anos (limite da API). Se uma série falhar, mantém a versão anterior dela.
Uso: python terminal/dados/atualizar_indices.py
"""
import json, sys, time, urllib.request
from datetime import date, datetime, timezone, timedelta
from pathlib import Path

PASTA = Path(__file__).resolve().parent
INICIO = 1995
SERIES = {
    "ipca": ("IPCA", 433, "IBGE"),
    "inpc": ("INPC", 188, "IBGE"),
    "igpm": ("IGP-M", 189, "FGV"),
    "selic": ("Selic", 4390, "Banco Central"),
    "cdi": ("CDI", 4391, "Cetip/B3"),
}
URL = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{}/dados?formato=json&dataInicial={}&dataFinal={}"


def pedir(url, tentativas=4):
    """A API do BCB às vezes responde 304 ou 5xx sem motivo; tenta de novo com cache desligado."""
    for t in range(tentativas):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "terminal-fc/1.0", "Accept": "application/json",
                                                       "Cache-Control": "no-cache", "Pragma": "no-cache"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception:
            if t == tentativas - 1:
                raise
            time.sleep(3 * (t + 1))


def baixar(codigo):
    pontos = {}
    hoje = date.today()
    for ano in range(INICIO, hoje.year + 1, 10):
        fim = min(ano + 9, hoje.year)
        url = URL.format(codigo, f"01/01/{ano}", f"31/12/{fim}")
        for d in pedir(url):
                _, m, a = d["data"].split("/")
                pontos[f"{a}-{m}"] = round(float(d["valor"].replace(",", ".")), 4)
    # o mês corrente ainda não fechou (Selic e CDI acumulados no mês são parciais)
    pontos.pop(f"{hoje.year}-{hoje.month:02d}", None)
    if not pontos:
        raise ValueError("série vazia")
    meses = sorted(pontos)
    a0, m0 = map(int, meses[0].split("-"))
    a1, m1 = map(int, meses[-1].split("-"))
    valores = []
    a, m = a0, m0
    while (a, m) <= (a1, m1):
        valores.append(pontos.get(f"{a}-{m:02d}"))
        m += 1
        if m == 13:
            a, m = a + 1, 1
    return meses[0], valores


def selic_pela_diaria():
    """Plano B para a Selic: compõe a taxa diária (SGS 11) mês a mês."""
    hoje = date.today()
    fatores = {}
    for ano in range(INICIO, hoje.year + 1, 10):
        fim = min(ano + 9, hoje.year)
        for d in pedir(URL.format(11, f"01/01/{ano}", f"31/12/{fim}")):
            _, m, a = d["data"].split("/")
            k = f"{a}-{m}"
            fatores[k] = fatores.get(k, 1.0) * (1 + float(d["valor"].replace(",", ".")) / 100)
    fatores.pop(f"{hoje.year}-{hoje.month:02d}", None)
    meses = sorted(fatores)
    a, m = map(int, meses[0].split("-"))
    v = []
    while f"{a}-{m:02d}" <= meses[-1]:
        f = fatores.get(f"{a}-{m:02d}")
        v.append(round((f - 1) * 100, 4) if f else None)
        m += 1
        if m == 13:
            a, m = a + 1, 1
    return meses[0], v


def main():
    js = PASTA / "indices.json"
    velho = json.loads(js.read_text(encoding="utf-8")) if js.exists() else {"series": {}}
    agora = datetime.now(timezone(timedelta(hours=-3)))
    novo = {"atualizado_em": agora.strftime("%Y-%m-%d"), "series": {}}
    ok = 0
    for chave, (nome, cod, fonte) in SERIES.items():
        try:
            try:
                inicio, v = baixar(cod)
            except Exception:
                if chave != "selic":
                    raise
                print("aviso: SGS 4390 falhou; calculando pela Selic diária (SGS 11)", file=sys.stderr)
                inicio, v = selic_pela_diaria()
            novo["series"][chave] = {"nome": nome, "sgs": cod, "fonte": fonte, "inicio": inicio, "v": v}
            ok += 1
        except Exception as e:
            print(f"aviso: série {cod} falhou ({e}); mantendo a anterior", file=sys.stderr)
            if chave in velho["series"]:
                novo["series"][chave] = velho["series"][chave]
    if not ok:
        print("nenhuma série respondeu; arquivos não alterados", file=sys.stderr)
        return 1
    texto = json.dumps(novo, ensure_ascii=False, separators=(",", ":"))
    js.write_text(texto + "\n", encoding="utf-8")
    (PASTA / "indices.js").write_text("/* Gerado por atualizar_indices.py. */\nwindow.INDICES=" + texto + ";\n", encoding="utf-8")
    print({k: (s["inicio"], len(s["v"])) for k, s in novo["series"].items()})
    return 0


if __name__ == "__main__":
    sys.exit(main())
