"""Atualiza terminal/dados/mercado.js e mercado.json com dados do Banco Central (SGS).

Séries: 432 (Selic meta, % a.a.), 4389 (CDI anualizado base 252, % a.a.), 13522 (IPCA 12 meses, %).
Uso: python terminal/dados/atualizar_mercado.py
Se alguma série falhar, mantém o valor anterior do arquivo e segue com as demais.
"""
import json, re, sys, urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

PASTA = Path(__file__).resolve().parent
SERIES = {"selic": 432, "cdi": 4389, "ipca": 13522}
URL = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{}/dados/ultimos/1?formato=json"


def ultimo(codigo):
    req = urllib.request.Request(URL.format(codigo), headers={"User-Agent": "terminal-fc/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        dado = json.load(r)[-1]
    return round(float(dado["valor"].replace(",", ".")), 2), dado["data"]


def anterior():
    js = PASTA / "mercado.json"
    return json.loads(js.read_text(encoding="utf-8")) if js.exists() else {}


def main():
    hoje = datetime.now(timezone(timedelta(hours=-3)))
    velho = anterior()
    novo = {"atualizado_em": hoje.strftime("%Y-%m-%d"), "atualizado_em_texto": hoje.strftime("%d/%m/%Y")}
    nomes = {"selic": "Selic meta", "cdi": "CDI", "ipca": "IPCA 12 meses"}
    falhas = 0
    for chave, cod in SERIES.items():
        try:
            valor, data = ultimo(cod)
            novo[chave] = {"valor": valor, "nome": nomes[chave], "data_ref": data, "fonte": f"Banco Central, SGS {cod}"}
        except Exception as e:  # rede, formato, série vazia
            falhas += 1
            print(f"aviso: série {cod} falhou ({e}); mantendo valor anterior", file=sys.stderr)
            novo[chave] = velho.get(chave, {"valor": None, "nome": nomes[chave], "fonte": f"Banco Central, SGS {cod}"})
    if falhas == len(SERIES):
        print("nenhuma série respondeu; arquivos não alterados", file=sys.stderr)
        return 1
    texto = json.dumps(novo, ensure_ascii=False, indent=2)
    (PASTA / "mercado.json").write_text(texto + "\n", encoding="utf-8")
    (PASTA / "mercado.js").write_text("/* Gerado por atualizar_mercado.py. */\nwindow.MERCADO = " + texto + ";\n", encoding="utf-8")
    print(texto)
    return 0


if __name__ == "__main__":
    sys.exit(main())
