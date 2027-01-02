// Busca, copiar link e barra de leitura. Sem bibliotecas; o blog funciona sem este arquivo.
{
  const limpar = t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();

  const busca = document.getElementById('busca');
  if (busca) {
    const itens = [...document.querySelectorAll('#resultado li')];
    const anos = [...document.querySelectorAll('#resultado h2')];
    const achados = document.getElementById('achados');
    const textos = {};
    itens.forEach(li => { textos[li.dataset.slug] = limpar(li.textContent); });
    const filtrar = () => {
      const palavras = limpar(busca.value).split(/\s+/).filter(Boolean);
      let n = 0;
      itens.forEach(li => {
        const ok = palavras.every(p => textos[li.dataset.slug].includes(p));
        li.hidden = !ok;
        if (ok) n++;
      });
      anos.forEach(h => { h.hidden = !h.nextElementSibling.querySelector('li:not([hidden])'); });
      achados.textContent = !palavras.length ? '' : n === 0 ? 'Nenhum texto com essas palavras. Tente uma só.' : n === 1 ? '1 texto encontrado' : n + ' textos encontrados';
    };
    busca.addEventListener('input', filtrar);
    // o texto completo chega depois; até lá a busca olha título e assunto
    fetch(busca.dataset.indice).then(r => r.json()).then(d => {
      for (const k in d) textos[k] = limpar(d[k]);
      filtrar();
    }).catch(() => {});
  }

  document.querySelectorAll('[data-copiar]').forEach(b => b.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(b.dataset.copiar);
      b.textContent = 'Link copiado';
    } catch {
      b.textContent = b.dataset.copiar;
    }
    setTimeout(() => { b.textContent = 'Copiar link'; }, 3000);
  }));

  const corpo = document.querySelector('.corpo');
  if (corpo) {
    const barra = document.createElement('div');
    barra.className = 'progresso';
    barra.setAttribute('aria-hidden', 'true');
    document.body.append(barra);
    const medir = () => {
      const c = corpo.getBoundingClientRect();
      const lido = (innerHeight - c.top) / (c.height || 1);
      barra.style.transform = `scaleX(${c.top > innerHeight / 2 ? 0 : Math.min(1, Math.max(0, lido))})`;
    };
    addEventListener('scroll', medir, { passive: true });
    addEventListener('resize', medir);
    medir();
  }
}
