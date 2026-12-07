/* Terminal — utilitários comuns (formatação, dados de mercado, gráfico, memória do formulário) */
(function(){
  const nf = (d) => new Intl.NumberFormat('pt-BR',{minimumFractionDigits:d,maximumFractionDigits:d});
  const T = window.T = {};
  T.brl = (v,d=0) => (v<0?'−':'') + 'R$ ' + nf(d).format(Math.abs(v));
  T.num = (v,d=2) => nf(d).format(v);
  T.pct = (v,d=2) => nf(d).format(v) + '%';
  T.curto = (v) => { const a=Math.abs(v); return a>=1e6 ? 'R$ '+nf(1).format(v/1e6)+' mi' : a>=1e4 ? 'R$ '+nf(0).format(v/1e3)+' mil' : a>=1e3 ? 'R$ '+nf(1).format(v/1e3)+' mil' : T.brl(v); };
  T.val = (id) => { const x = parseFloat(String(document.getElementById(id).value).replace(',','.')); return isFinite(x) ? x : 0; };
  T.set = (id, txt) => { const el=document.getElementById(id); if(el) el.textContent = txt; };
  T.mercado = window.MERCADO || null;

  /* preenche campos com data-mercado="selic|cdi|ipca" quando o dado existe e o usuário não salvou outro valor */
  T.preencherMercado = () => {
    const m = T.mercado; if(!m) return;
    document.querySelectorAll('[data-mercado]').forEach(el => {
      const d = m[el.dataset.mercado];
      if(d && d.valor != null && !el.dataset.salvo){ el.value = d.valor; }
    });
    document.querySelectorAll('[data-mercado-txt]').forEach(el => {
      const d = m[el.dataset.mercadoTxt];
      el.textContent = d && d.valor != null ? T.pct(d.valor) + ' a.a.' : 'sem dado';
    });
    document.querySelectorAll('[data-mercado-data]').forEach(el => { el.textContent = m.atualizado_em_texto || m.atualizado_em || ''; });
  };

  /* guarda as entradas no navegador do visitante (opcional; falha em silêncio) */
  T.memoria = (chave, form, aoMudar) => {
    const k = 'fc-terminal-' + chave;
    let salvo = {}; try { salvo = JSON.parse(localStorage.getItem(k) || '{}'); } catch(e) {}
    form.querySelectorAll('input,select').forEach(el => {
      if(el.id && salvo[el.id] != null){ el.value = salvo[el.id]; el.dataset.salvo = '1'; }
    });
    T.preencherMercado();
    const gravar = () => {
      const o = {}; form.querySelectorAll('input,select').forEach(el => { if(el.id) o[el.id] = el.value; });
      try { localStorage.setItem(k, JSON.stringify(o)); } catch(e) {}
      aoMudar();
    };
    form.addEventListener('input', gravar);
    form.addEventListener('submit', e => { e.preventDefault(); gravar(); });
    const reset = form.querySelector('[data-reset]');
    if(reset) reset.addEventListener('click', () => {
      try { localStorage.removeItem(k); } catch(e) {}
      form.reset(); form.querySelectorAll('[data-salvo]').forEach(el => delete el.dataset.salvo);
      T.preencherMercado(); aoMudar();
    });
    form.querySelectorAll('.atalhos button').forEach(b => b.addEventListener('click', () => {
      const alvo = document.getElementById(b.dataset.alvo); alvo.value = b.dataset.v; gravar();
    }));
    aoMudar();
  };

  /* gráfico de linhas em SVG, redesenhado no tamanho real do quadro */
  T.grafico = (svg, series, opt) => {
    const desenhar = () => {
      const W = svg.clientWidth, H = svg.clientHeight; if(!W || !H) return;
      const estreito = W < 520, pl = estreito ? 52 : 70, pr = 12, pt = 12, pb = 28;
      const xs = series.flatMap(s => s.pts.map(p => p[0])), ys = series.flatMap(s => s.pts.map(p => p[1]));
      const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = opt.semZero ? Math.floor(Math.min(...ys) - 1) : Math.min(0, ...ys), y1 = (opt.semZero ? Math.max(...ys) + 1 : Math.max(...ys) * 1.06) || 1;
      const X = x => pl + (x - x0) / ((x1 - x0) || 1) * (W - pl - pr);
      const Y = y => pt + (1 - (y - y0) / ((y1 - y0) || 1)) * (H - pt - pb);
      const passo = (() => { const r = (y1 - y0) / (estreito ? 4 : 5), p = Math.pow(10, Math.floor(Math.log10(r))); return [1,2,2.5,5,10].map(m => m*p).find(m => m >= r); })();
      let g = '';
      for(let v0 = Math.floor(y0/passo)*passo; v0 <= y1; v0 += passo){ const v = Math.abs(v0) < 1e-9 ? 0 : v0; if(v < y0 - 1e-9) continue;
        g += `<line x1="${pl}" x2="${W-pr}" y1="${Y(v)}" y2="${Y(v)}" stroke="#D9D3CC"/><text x="${pl-8}" y="${Y(v)+4}" text-anchor="end">${opt.yfmt(v)}</text>`;
      }
      const nt = estreito ? 4 : 7;
      for(let i = 0; i <= nt; i++){
        const v = x0 + (x1 - x0) * i / nt;
        g += `<text x="${X(v)}" y="${H-8}" text-anchor="${i===0?'start':i===nt?'end':'middle'}">${opt.xfmt(v)}</text>`;
      }
      (opt.marcas || []).forEach(m => {
        g += `<line x1="${X(m.x)}" x2="${X(m.x)}" y1="${pt}" y2="${H-pb}" stroke="#2A2824" stroke-dasharray="3 4"/>`;
        if(!estreito) g += `<text x="${X(m.x)+6}" y="${pt+12}">${m.txt}</text>`;
      });
      series.forEach(s => {
        const d = s.pts.map((p,i) => (i?'L':'M') + X(p[0]).toFixed(1) + ' ' + Y(p[1]).toFixed(1)).join('');
        g += `<path d="${d}" fill="none" stroke="${s.cor}" stroke-width="${s.w||2.5}" ${s.tracejado?'stroke-dasharray="6 5"':''} stroke-linejoin="round"/>`;
      });
      g += `<line x1="${pl}" x2="${W-pr}" y1="${Y(y0)}" y2="${Y(y0)}" stroke="#2A2824"/>`;
      svg.innerHTML = g;
    };
    if(!svg._ro){ svg._ro = new ResizeObserver(() => svg._draw && svg._draw()); svg._ro.observe(svg); }
    svg._draw = desenhar; desenhar();
  };
})();
