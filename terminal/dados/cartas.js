// Carta dos gestores: lista editável à mão.
//
// Como editar (direto no GitHub, botão do lápis):
// - gestoras: cada linha é uma gestora. "url" deve levar à página onde ela publica as cartas.
//   tipo "cartas" = página de cartas/relatórios; tipo "site" = só o site institucional.
// - destaques: suas leituras do mês. Fica escondido enquanto a lista estiver vazia.
//   Exemplo:
//   { mes: "2026-12", gestora: "Kinea", titulo: "Carta de novembro", url: "https://...",
//     nota: "Seu comentário em 2 ou 3 frases, com as suas palavras." },
//   Não copie trechos longos da carta: resuma e aponte o link da fonte.
//
// O arquivo cartas-status.js é gerado pelo robô (verificar_cartas.py) e diz quais links responderam.
window.CARTAS = {
  atualizado_em: "2026-12-07",
  destaques: [],
  gestoras: [
    // Gestoras independentes (Brasil)
    { nome: "Kinea", categoria: "brasil", foco: "Multiestratégia", url: "https://www.kinea.com.br/blog/categoria/carta-do-gestor/", tipo: "cartas" },
    { nome: "Guepardo", categoria: "brasil", foco: "Ações", url: "https://www.guepardoinvest.com.br/cartas-da-gestora/", tipo: "cartas" },
    { nome: "Armor Capital", categoria: "brasil", foco: "Multimercado macro", url: "https://armorcapital.com.br/carta-do-gestor/", tipo: "cartas" },
    { nome: "Bahia Asset", categoria: "brasil", foco: "Macro e ações", url: "https://www.bahiaasset.com.br/carta-do-gestor/", tipo: "cartas" },
    { nome: "Constellation", categoria: "brasil", foco: "Ações", url: "https://constellation.com.br/documentos-relevantes/", tipo: "cartas" },
    { nome: "Vinland Capital", categoria: "brasil", foco: "Multiestratégia", url: "https://www.vinlandcap.com/midia-e-imprensa", tipo: "cartas" },
    { nome: "ARX Investimentos", categoria: "brasil", foco: "Multiestratégia", url: "https://www.arxinvestimentos.com.br/pt/communication.html", tipo: "cartas" },
    { nome: "Alaska Asset", categoria: "brasil", foco: "Ações", url: "https://www.alaska-asset.com.br/cartas/", tipo: "cartas" },
    { nome: "Absolute", categoria: "brasil", foco: "Macro e crédito", url: "https://absoluteinvestimentos.com.br/fundos/", tipo: "cartas" },
    { nome: "Verde Asset", categoria: "brasil", foco: "Multimercado macro", url: "https://www.verdeasset.com.br/#/performance", tipo: "cartas" },
    { nome: "Ibiuna", categoria: "brasil", foco: "Multimercado macro", url: "https://www.ibiunainvest.com.br/fundos/", tipo: "cartas" },
    { nome: "Kapitalo", categoria: "brasil", foco: "Multimercado macro", url: "https://www.kapitalo.com.br/cartas-do-gestor", tipo: "cartas" },
    { nome: "Gávea Investimentos", categoria: "brasil", foco: "Multimercado macro", url: "https://www.gaveainvest.com.br/multimercados-macro-global/", tipo: "cartas" },
    { nome: "Adam Capital", categoria: "brasil", foco: "Multimercado macro", url: "https://adamcapital.com.br/documentos/relatorios-e-call/", tipo: "cartas" },
    { nome: "Legacy Capital", categoria: "brasil", foco: "Multimercado macro", url: "https://legacycapital.com.br/cartas-e-calls-mensais/", tipo: "cartas" },
    { nome: "Vinci Partners", categoria: "brasil", foco: "Multiestratégia", url: "https://www.vincipartners.com/", tipo: "site" },
    { nome: "Pátria Investimentos", categoria: "brasil", foco: "Alternativos", url: "https://www.patria.com/", tipo: "site" },
    { nome: "Opportunity", categoria: "brasil", foco: "Multiestratégia", url: "https://www.opportunity.com.br/QuemSomos/Asset", tipo: "site" },
    { nome: "RBR Asset", categoria: "brasil", foco: "Imobiliário e crédito", url: "https://www.rbrasset.com.br/", tipo: "site" },

    // Gestoras de bancos e cooperativas
    { nome: "BB Asset", categoria: "bancos", foco: "Banco do Brasil", url: "https://www.bbasset.com.br/", tipo: "site" },
    { nome: "Itaú Asset", categoria: "bancos", foco: "Itaú Unibanco", url: "https://www.itauassetmanagement.com.br/", tipo: "site" },
    { nome: "Bradesco Asset", categoria: "bancos", foco: "Bradesco", url: "https://www.bradescoasset.com.br/", tipo: "site" },
    { nome: "Caixa Asset", categoria: "bancos", foco: "Caixa", url: "https://www.caixa.gov.br/caixa-asset/Paginas/default.aspx", tipo: "site" },
    { nome: "Santander Asset", categoria: "bancos", foco: "Santander", url: "https://www.santanderassetmanagement.com.br/", tipo: "site" },
    { nome: "BTG Pactual Asset", categoria: "bancos", foco: "BTG Pactual", url: "https://www.btgpactual.com/asset-management/", tipo: "site" },
    { nome: "Safra Asset", categoria: "bancos", foco: "Safra", url: "https://www.safra.com.br/safra-asset/", tipo: "site" },
    { nome: "Sicredi", categoria: "bancos", foco: "Cooperativa", url: "https://www.sicredi.com.br/site/asset/", tipo: "site" },

    // Internacionais
    { nome: "BlackRock Investment Institute", categoria: "global", foco: "Comentário semanal", url: "https://www.blackrock.com/corporate/insights/blackrock-investment-institute/publications/weekly-commentary", tipo: "cartas" },
    { nome: "Oaktree (memos de Howard Marks)", categoria: "global", foco: "Crédito e ciclos", url: "https://www.oaktreecapital.com/insights", tipo: "cartas" },
    { nome: "J.P. Morgan Asset Management", categoria: "global", foco: "Visão de mercado", url: "https://am.jpmorgan.com/br/pt/asset-management/adv/insights/", tipo: "cartas" },
    { nome: "Bridgewater", categoria: "global", foco: "Pesquisa macro", url: "https://www.bridgewater.com/research-and-insights", tipo: "cartas" }
  ]
};
