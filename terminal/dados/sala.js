// Sala de inteligência: lista editável à mão.
//
// Como editar (direto no GitHub, botão do lápis):
// - agenda: datas de decisões de juros. A página mostra só as próximas.
//   Copom 2027: calendário divulgado pelo BCB em jun/2026. FOMC 2027: comunicado do Fed de 12/11/2026
//   (as datas de 2027 do Fed são provisórias até a reunião anterior confirmar).
// - notas: suas leituras de cenário. Fica escondido enquanto a lista estiver vazia.
//   Exemplo:
//   { data: "2026-12-10", titulo: "O que o Copom sinalizou", texto: "Seu comentário em 2 a 4 frases.",
//     url: "https://link-da-fonte-oficial" },
// - fontes: cada linha é um link. "url" deve levar direto à página útil, não só à home.
//
// O arquivo links-status.js é gerado pelo robô (verificar_links.py) e diz quais links responderam.
window.SALA = {
  atualizado_em: "2026-12-07",
  notas: [],
  agenda: [
    { data: "2026-12-09", quem: "copom", titulo: "Decisão do Copom", detalhe: "Reunião de 8 e 9 de dezembro" },
    { data: "2026-12-09", quem: "fed", titulo: "Decisão do Fed (FOMC)", detalhe: "Reunião de 8 e 9 de dezembro, com projeções econômicas" },
    { data: "2027-01-27", quem: "copom", titulo: "Decisão do Copom", detalhe: "Reunião de 26 e 27 de janeiro" },
    { data: "2027-01-27", quem: "fed", titulo: "Decisão do Fed (FOMC)", detalhe: "Reunião de 26 e 27 de janeiro" },
    { data: "2027-03-17", quem: "copom", titulo: "Decisão do Copom", detalhe: "Reunião de 16 e 17 de março" },
    { data: "2027-03-17", quem: "fed", titulo: "Decisão do Fed (FOMC)", detalhe: "Reunião de 16 e 17 de março" },
    { data: "2027-04-28", quem: "copom", titulo: "Decisão do Copom", detalhe: "Reunião de 27 e 28 de abril" },
    { data: "2027-04-28", quem: "fed", titulo: "Decisão do Fed (FOMC)", detalhe: "Reunião de 27 e 28 de abril" },
    { data: "2027-06-09", quem: "fed", titulo: "Decisão do Fed (FOMC)", detalhe: "Reunião de 8 e 9 de junho" },
    { data: "2027-06-16", quem: "copom", titulo: "Decisão do Copom", detalhe: "Reunião de 15 e 16 de junho" },
    { data: "2027-07-28", quem: "fed", titulo: "Decisão do Fed (FOMC)", detalhe: "Reunião de 27 e 28 de julho" },
    { data: "2027-08-04", quem: "copom", titulo: "Decisão do Copom", detalhe: "Reunião de 3 e 4 de agosto" },
    { data: "2027-09-15", quem: "fed", titulo: "Decisão do Fed (FOMC)", detalhe: "Reunião de 14 e 15 de setembro" },
    { data: "2027-09-22", quem: "copom", titulo: "Decisão do Copom", detalhe: "Reunião de 21 e 22 de setembro" },
    { data: "2027-10-27", quem: "copom", titulo: "Decisão do Copom", detalhe: "Reunião de 26 e 27 de outubro" },
    { data: "2027-10-27", quem: "fed", titulo: "Decisão do Fed (FOMC)", detalhe: "Reunião de 26 e 27 de outubro" },
    { data: "2027-11-17", quem: "fed", titulo: "Decisão do Fed (FOMC)", detalhe: "Reunião de 16 e 17 de novembro" },
    { data: "2027-12-08", quem: "copom", titulo: "Decisão do Copom", detalhe: "Reunião de 7 e 8 de dezembro" }
  ],
  fontes: [
    // Fontes oficiais: Brasil
    { nome: "Boletim Focus", categoria: "oficial", sobre: "Banco Central · mediana das projeções do mercado, toda segunda-feira", url: "https://www.bcb.gov.br/publicacoes/focus" },
    { nome: "Comunicados do Copom", categoria: "oficial", sobre: "Banco Central · a decisão de juros e a justificativa, no dia da reunião", url: "https://www.bcb.gov.br/controleinflacao/comunicadoscopom" },
    { nome: "Atas do Copom", categoria: "oficial", sobre: "Banco Central · o raciocínio completo da decisão, na semana seguinte", url: "https://www.bcb.gov.br/publicacoes/atascopom" },
    { nome: "Relatório de Política Monetária", categoria: "oficial", sobre: "Banco Central · cenário e projeções de inflação, a cada trimestre", url: "https://www.bcb.gov.br/publicacoes/rpm" },
    { nome: "Calendário do Copom", categoria: "oficial", sobre: "Banco Central · datas oficiais das reuniões", url: "https://www.bcb.gov.br/controleinflacao/calendarioreunioescopom" },
    { nome: "Estatísticas do Banco Central", categoria: "oficial", sobre: "Banco Central · crédito, setor externo, fiscal e séries temporais (SGS)", url: "https://www.bcb.gov.br/estatisticas" },
    { nome: "IPCA", categoria: "oficial", sobre: "IBGE · inflação oficial, resultados e notas técnicas", url: "https://www.ibge.gov.br/estatisticas/economicas/precos-e-custos/9256-indice-nacional-de-precos-ao-consumidor-amplo.html" },
    { nome: "Calendário de divulgações do IBGE", categoria: "oficial", sobre: "IBGE · datas de IPCA, PIB, PNAD e demais indicadores", url: "https://www.ibge.gov.br/calendario-indicadores-novoportal.html" },
    { nome: "SIDRA", categoria: "oficial", sobre: "IBGE · banco de tabelas para baixar qualquer série do instituto", url: "https://sidra.ibge.gov.br/" },
    { nome: "Relatório Mensal da Dívida", categoria: "oficial", sobre: "Tesouro Nacional · estoque, custo e prazo da dívida pública", url: "https://www.tesourotransparente.gov.br/temas/divida-publica-federal/relatorio-mensal-da-divida-rmd" },
    { nome: "Resultado do Tesouro Nacional", categoria: "oficial", sobre: "Tesouro Nacional · receitas, despesas e resultado primário", url: "https://www.tesourotransparente.gov.br/temas/estatisticas-fiscais-e-planejamento/resultado-do-tesouro-nacional-rtn" },
    { nome: "Prisma Fiscal", categoria: "oficial", sobre: "Ministério da Fazenda · projeções do mercado para as contas públicas", url: "https://www.gov.br/fazenda/pt-br/assuntos/politica-fiscal/prisma-fiscal" },
    { nome: "Instituição Fiscal Independente", categoria: "oficial", sobre: "Senado Federal · análises independentes das contas públicas", url: "https://www12.senado.leg.br/ifi" },
    { nome: "CVM Dados Abertos", categoria: "oficial", sobre: "CVM · cadastro e informes de fundos e companhias abertas", url: "https://dados.cvm.gov.br/" },
    { nome: "ANBIMA Estatísticas", categoria: "oficial", sobre: "ANBIMA · fundos, mercado de capitais e índices", url: "https://www.anbima.com.br/pt_br/informar/estatisticas.htm" },
    { nome: "B3 Market Data e índices", categoria: "oficial", sobre: "B3 · cotações, índices e estatísticas da bolsa", url: "https://www.b3.com.br/pt_br/market-data-e-indices/" },
    { nome: "B3 Empresas listadas", categoria: "oficial", sobre: "B3 · documentos e informações das companhias abertas", url: "https://www.b3.com.br/pt_br/produtos-e-servicos/negociacao/renda-variavel/empresas-listadas.htm" },

    // Fontes oficiais: exterior
    { nome: "Fed: calendário e comunicados do FOMC", categoria: "exterior", sobre: "Federal Reserve · decisões, atas e projeções dos juros americanos", url: "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm" },
    { nome: "FRED", categoria: "exterior", sobre: "Fed de St. Louis · séries econômicas dos EUA e do mundo", url: "https://fred.stlouisfed.org/" },
    { nome: "CPI dos EUA", categoria: "exterior", sobre: "Bureau of Labor Statistics · inflação ao consumidor americana", url: "https://www.bls.gov/cpi/" },
    { nome: "BCE: decisões de política monetária", categoria: "exterior", sobre: "Banco Central Europeu · juros da zona do euro", url: "https://www.ecb.europa.eu/press/govcdec/mopo/html/index.en.html" },
    { nome: "FMI World Economic Outlook", categoria: "exterior", sobre: "FMI · projeções de crescimento e inflação por país", url: "https://www.imf.org/en/Publications/WEO" },
    { nome: "Banco Mundial: Brasil", categoria: "exterior", sobre: "Banco Mundial · indicadores do Brasil comparados a outros países", url: "https://data360.worldbank.org/en/economy/BRA" },
    { nome: "OCDE Economic Outlook", categoria: "exterior", sobre: "OCDE · projeções para as economias da organização", url: "https://www.oecd.org/en/topics/economic-outlook.html" },
    { nome: "Census QFR", categoria: "exterior", sobre: "US Census Bureau · finanças trimestrais das empresas americanas", url: "https://www.census.gov/econ/qfr/index.html" },

    // Dados de empresas e fundos
    { nome: "Fundamentus", categoria: "dados", sobre: "Indicadores fundamentalistas de ações brasileiras", url: "https://www.fundamentus.com.br/" },
    { nome: "Status Invest", categoria: "dados", sobre: "Indicadores de ações, FIIs e renda fixa", url: "https://statusinvest.com.br/" },
    { nome: "Investidor10", categoria: "dados", sobre: "Indicadores de ações, FIIs e fundos", url: "https://investidor10.com.br/" },
    { nome: "Mais Retorno", categoria: "dados", sobre: "Comparador de fundos de investimento", url: "https://maisretorno.com/" },
    { nome: "Clube FII", categoria: "dados", sobre: "Dados e comunidade de fundos imobiliários", url: "https://www.clubefii.com.br/" },
    { nome: "Brasil Indicadores", categoria: "dados", sobre: "Painéis de indicadores econômicos do Brasil", url: "https://brasilindicadores.com.br/" },
    { nome: "Instituto Assaf", categoria: "dados", sobre: "Indicadores de finanças corporativas e custo de capital", url: "https://www.institutoassaf.com.br/" },
    { nome: "Economatica", categoria: "dados", sobre: "Base profissional de dados financeiros (paga)", url: "https://www.economatica.com/" },
    { nome: "Valor Data", categoria: "dados", sobre: "Dados de mercado do Valor Econômico", url: "https://valor.globo.com/valor-data/" },
    { nome: "ADVFN", categoria: "dados", sobre: "Cotações e gráficos", url: "https://br.advfn.com/" },
    { nome: "Trading Economics", categoria: "dados", sobre: "Indicadores e calendário econômico global", url: "https://tradingeconomics.com/" },
    { nome: "Finviz", categoria: "dados", sobre: "Filtros e mapas do mercado americano", url: "https://finviz.com/" },
    { nome: "OpenBB", categoria: "dados", sobre: "Plataforma aberta de pesquisa de investimentos", url: "https://openbb.co/" },

    // Notícias
    { nome: "Valor Econômico", categoria: "noticias", sobre: "Brasil", url: "https://valor.globo.com/" },
    { nome: "Bloomberg Línea", categoria: "noticias", sobre: "Brasil e América Latina", url: "https://www.bloomberglinea.com.br/" },
    { nome: "InfoMoney", categoria: "noticias", sobre: "Brasil", url: "https://www.infomoney.com.br/" },
    { nome: "Money Times", categoria: "noticias", sobre: "Brasil", url: "https://www.moneytimes.com.br/" },
    { nome: "CNN Money", categoria: "noticias", sobre: "Brasil", url: "https://www.cnnbrasil.com.br/money/" },
    { nome: "InvestNews", categoria: "noticias", sobre: "Brasil", url: "https://investnews.com.br/" },
    { nome: "Investing.com Brasil", categoria: "noticias", sobre: "Brasil e cotações", url: "https://br.investing.com/" },
    { nome: "Financial Times", categoria: "noticias", sobre: "Internacional", url: "https://www.ft.com/" },
    { nome: "Bloomberg", categoria: "noticias", sobre: "Internacional", url: "https://www.bloomberg.com/markets" },
    { nome: "Reuters", categoria: "noticias", sobre: "Internacional", url: "https://www.reuters.com/" },
    { nome: "The Economist", categoria: "noticias", sobre: "Internacional", url: "https://www.economist.com/" },
    { nome: "MarketWatch", categoria: "noticias", sobre: "Internacional", url: "https://www.marketwatch.com/" },
    { nome: "Barron's", categoria: "noticias", sobre: "Internacional", url: "https://www.barrons.com/" }
  ]
};
