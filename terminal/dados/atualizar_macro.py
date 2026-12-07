"""Gera terminal/dados/macro.js e macro.json para o Painel macroeconômico.

Séries do Banco Central (SGS), últimos 10 anos, um ponto por mês (último valor do mês):
432 Selic meta · 13522 IPCA 12 meses · 1 dólar PTAX venda · 24369 desemprego (PNAD Contínua)
13762 dívida bruta do governo geral (% do PIB) · 24364 IBC-Br dessazonalizado.
Expectativas: Focus/BCB (API Olinda, ExpectativasMercadoAnuais), mediana de todos os respondentes.
Se algo falhar, mantém a versão anterior daquele item.
"""
import json, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import date, datetime, timezone, timedelta
from pathlib import Path

PASTA = Path(__file__).resolve().parent
ANOS = 10
SERIES = {
    "selic": ("Selic meta", 432, "% a.a.", "Copom/BCB"),
    "ipca": ("IPCA 12 meses", 13522, "%", "IBGE"),
    "dolar": ("Dólar (PTAX venda)", 1, "R$", "BCB"),
    "desemprego": ("Desemprego", 24369, "%", "IBGE, PNAD Contínua"),
    "divida": ("Dívida bruta do governo", 13762, "% do PIB", "BCB"),
    "ibcbr": ("IBC-Br (prévia do PIB)", 24364, "índice", "BCB"),
}
SGS = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{}/dados?formato=json&dataInicial={}&dataFinal={}"
FOCUS = ("https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/ExpectativasMercadoAnuais"
         "?$top=40&$format=json&$orderby=Data%20desc&$select=Indicador,Data,DataReferencia,Mediana,baseCalculo&$filter=")
FOCUS_IND = {"IPCA": "IPCA (%)", "Selic": "Selic no fim do ano (% a.a.)", "PIB Total": "PIB (% de crescimento)", "Câmbio": "Dólar no fim do ano (R$)"}


def pedir(url, tentativas=4):
    for t in range(tentativas):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "terminal-fc/1.0", "Accept": "application/json",
                                                       "Cache-Control": "no-cache", "Pragma": "no-cache"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:  # o SGS responde 404 quando a janela não tem dado
                return []
            if t == tentativas - 1:
                raise
            time.sleep(3 * (t + 1))
        except Exception:
            if t == tentativas - 1:
                raise
            time.sleep(3 * (t + 1))


def serie(cod):
    hoje = date.today()
    ini = hoje.replace(year=hoje.year - ANOS, day=1)
    por_mes = {}
    # janelas de até 5 anos para séries diárias
    a = ini
    while a <= hoje:
        b = min(a.replace(year=a.year + 5) - timedelta(days=1), hoje)
        for d in pedir(SGS.format(cod, a.strftime("%d/%m/%Y"), b.strftime("%d/%m/%Y"))):
            dia, m, ano = d["data"].split("/")
            por_mes[f"{ano}-{m}"] = (d["data"], round(float(d["valor"].replace(",", ".")), 4))
        a = b + timedelta(days=1)
    if not por_mes:
        raise ValueError("série vazia")
    meses = sorted(por_mes)
    return {"pontos": [[m, por_mes[m][1]] for m in meses], "ultimo_dia": por_mes[meses[-1]][0]}


def focus():
    ano = date.today().year
    linhas, data = [], None
    for ind, rotulo in FOCUS_IND.items():
        filtro = urllib.parse.quote(f"Indicador eq '{ind}' and baseCalculo eq 0")
        dados = pedir(FOCUS + filtro)["value"]
        if not dados:
            continue
        ultima = dados[0]["Data"]
        data = max(data or ultima, ultima)
        med = {int(d["DataReferencia"]): d["Mediana"] for d in dados if d["Data"] == ultima}
        linhas.append({"indicador": rotulo, "anos": {str(y): med.get(y) for y in (ano, ano + 1)}})
    if not linhas:
        raise ValueError("Focus vazio")
    return {"data": data, "anos": [str(ano), str(ano + 1)], "linhas": linhas}


def main():
    js = PASTA / "macro.json"
    velho = json.loads(js.read_text(encoding="utf-8")) if js.exists() else {"series": {}, "focus": None}
    agora = datetime.now(timezone(timedelta(hours=-3)))
    novo = {"atualizado_em": agora.strftime("%Y-%m-%d"), "series": {}, "focus": velho.get("focus")}
    ok = 0
    for chave, (nome, cod, unid, fonte) in SERIES.items():
        try:
            s = serie(cod)
            novo["series"][chave] = {"nome": nome, "sgs": cod, "unidade": unid, "fonte": fonte, **s}
            ok += 1
        except Exception as e:
            print(f"aviso: série {cod} falhou ({e}); mantendo a anterior", file=sys.stderr)
            if chave in velho["series"]:
                novo["series"][chave] = velho["series"][chave]
    try:
        novo["focus"] = focus()
        ok += 1
    except Exception as e:
        print(f"aviso: Focus falhou ({e}); mantendo o anterior", file=sys.stderr)
    if not ok:
        print("nada respondeu; arquivos não alterados", file=sys.stderr)
        return 1
    texto = json.dumps(novo, ensure_ascii=False, separators=(",", ":"))
    js.write_text(texto + "\n", encoding="utf-8")
    (PASTA / "macro.js").write_text("/* Gerado por atualizar_macro.py. */\nwindow.MACRO=" + texto + ";\n", encoding="utf-8")
    print({k: len(s["pontos"]) for k, s in novo["series"].items()}, novo["focus"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
