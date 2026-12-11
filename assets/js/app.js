(() => {
  const items = window.XIDE_CATALOG || [];
  const results = document.querySelector('#results');
  const search = document.querySelector('#search');
  const year = document.querySelector('#year');
  const level = document.querySelector('#level');
  const modality = document.querySelector('#modality');
  const count = document.querySelector('#count');
  const empty = document.querySelector('#empty');
  const dialog = document.querySelector('#viewer');
  const frame = document.querySelector('#pdf-frame');
  const sourcePdf = document.querySelector('#source-pdf');
  const siteBase = new URL('./', location.href);
  const publicBase = new URL('public/', siteBase);
  const esc = (s='') => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const fold = value => String(value ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLocaleLowerCase('pt-BR');
  // The importer writes catalogue paths relative to public/, so resolve them
  // below that directory while still working at a GitHub Pages project subpath.
  const assetUrl = value => {
    try {
      const raw = String(value || '').replace(/^\.?\//, '');
      if (!raw || raw.includes('..')) return '';
      const relative = raw.startsWith('public/') ? raw.slice(7) : raw;
      const url = new URL(relative, publicBase);
      return url.origin === location.origin && url.pathname.startsWith(publicBase.pathname) ? url.href : '';
    } catch { return ''; }
  };
  const sourceUrl = value => {
    try {
      const url = new URL(value);
      return url.protocol === 'https:' && url.hostname === 'olimpiada.ic.unicamp.br' ? url.href : '';
    } catch { return ''; }
  };
  [...new Set(items.map(x => String(x.year ?? '')).filter(Boolean))].sort((a,b)=>Number(b)-Number(a) || b.localeCompare(a,'pt-BR')).forEach(v => year.add(new Option(v,v)));
  [...new Set(items.map(x => x.modality).filter(Boolean))].sort((a,b)=>a.localeCompare(b,'pt-BR')).forEach(v => modality.add(new Option(v,v)));
  [...new Set(items.map(x => x.level).filter(Boolean))].sort((a,b)=>a.localeCompare(b,'pt-BR')).forEach(v => level.add(new Option(v,v)));
  function render() {
    const q = fold(search.value.trim());
    const shown = items.filter(x => (!q || fold([x.title,x.year,x.phase,x.modality,x.level].join(' ')).includes(q)) && (!year.value || String(x.year)===year.value) && (!level.value || x.level===level.value) && (!modality.value || x.modality===modality.value));
    count.textContent = `${shown.length} ${shown.length===1?'exercício':'exercícios'} · fonte oficial OBI`;
    results.innerHTML = shown.map((x,i) => {
      const pdf = assetUrl(x.pdf);
      const packageUrl = assetUrl(x.package);
      const checksum = assetUrl(x.sha256);
      const officialSource = sourceUrl(x.sourcePage);
      const title = esc(x.title);
      return `<article class="card"><div class="card-top"><span class="tag">${esc(x.modality)}</span><span class="year">${esc(x.year)}</span></div><h3>${title}</h3><p class="meta">${esc(x.phase)}${x.level?` · ${esc(x.level)}`:''}</p><p class="source">Fonte: ${officialSource?`<a href="${esc(officialSource)}" target="_blank" rel="noopener" aria-label="Fonte oficial de ${title} na OBI ${esc(x.year)}">OBI ${esc(x.year)} ↗</a>`:`OBI ${esc(x.year)}`}</p><div class="card-actions"><button class="preview" type="button" data-index="${i}" ${pdf? '' : 'disabled'} aria-label="Visualizar ${title}" title="Visualizar ${title} com PDF.js">◉ <span>Visualizar</span></button>${pdf?`<a class="download" href="${esc(pdf)}" download aria-label="Baixar PDF de ${title}">PDF</a>`:''}${packageUrl?`<a class="download primary" href="${esc(packageUrl)}" download aria-label="Baixar pacote .xide de ${title}">↓ <span>.xide</span></a>`:'<span class="pending">Pacote em preparação</span>'}${checksum?`<a class="download" href="${esc(checksum)}" download aria-label="Baixar verificação SHA-256 de ${title}" title="Arquivo de verificação SHA-256">SHA-256</a>`:''}</div></article>`;
    }).join('');
    empty.hidden = shown.length !== 0;
    empty.querySelector('h3').textContent = items.length ? 'Nenhum exercício encontrado' : 'Catálogo em preparação';
    empty.querySelector('p').textContent = items.length ? 'Tente outro termo ou remova os filtros.' : 'Os exercícios serão adicionados após a conferência das fontes oficiais.';
    results.querySelectorAll('.preview').forEach(b => b.addEventListener('click',()=>openViewer(shown[Number(b.dataset.index)])));
  }
  function openViewer(x) {
    const pdf = assetUrl(x?.pdf);
    if (!pdf) return;
    document.querySelector('#viewer-title').textContent=x.title;
    sourcePdf.href=pdf;
    const viewer = new URL('assets/pdfjs/viewer.html', siteBase);
    viewer.searchParams.set('file', pdf);
    frame.src=viewer.href;
    dialog.showModal();
  }
  document.querySelector('#close-viewer').addEventListener('click',()=>dialog.close());
  dialog.addEventListener('close',()=>{frame.src='about:blank';});
  dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close();});
  window.addEventListener('message',e=>{if(e.origin===location.origin&&e.data?.type==='xide-close-viewer')dialog.close();});
  [search,year,level,modality].forEach(el=>el.addEventListener('input',render));
  document.addEventListener('keydown',e=>{
    const target=document.activeElement;
    if(e.key==='/'&&!['INPUT','SELECT','TEXTAREA','BUTTON'].includes(target.tagName)&&!target.isContentEditable){e.preventDefault();search.focus();}
  });
  render();
})();
