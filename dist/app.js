/* Static, manually reviewed research snapshot. No automatic scraping or live tender status. */
(() => {
  const byId = id => document.getElementById(id);
  const state = { parameter: '全部', tier: '全部', query: '', expanded: null };
  let data;
  const clean = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const source = id => data.sources.find(s => s.id === id);
  const safeUrl = url => { try { const u = new URL(url); return u.protocol === 'https:' ? u.href : '#'; } catch { return '#'; } };
  const label = (id) => data.parameters.find(p => p.id === id)?.name || id;

  function renderParameters() {
    const grid = byId('parameter-grid');
    grid.replaceChildren();
    data.parameters.forEach((p, i) => {
      const button = document.createElement('button');
      button.type = 'button'; button.className = 'param-card' + (state.expanded === p.id ? ' open' : '');
      button.setAttribute('aria-expanded', String(state.expanded === p.id));
      button.innerHTML = `<span class="param-index">${String(i + 1).padStart(2, '0')} / ${clean(p.priority)}优先</span><b>${clean(p.name)}</b><small>${clean(p.question)}</small><span class="more">${state.expanded === p.id ? '收起参数 −' : '展开参数 ＋'}</span>`;
      button.addEventListener('click', () => { state.expanded = state.expanded === p.id ? null : p.id; renderParameters(); if (state.expanded) grid.querySelector('.param-detail')?.scrollIntoView({block:'nearest',behavior:'smooth'}); });
      grid.append(button);
    });
    if (state.expanded) {
      const p = data.parameters.find(x => x.id === state.expanded);
      const block = document.createElement('div'); block.className = 'param-detail';
      block.innerHTML = `<div class="span"><h3>${clean(p.name)} · 核心问题</h3><p>${clean(p.question)}</p></div><div><h3>核查办法</h3><p>${clean(p.method)}</p></div><div><h3>可比指标</h3><p>${clean(p.compare)}</p></div>`;
      grid.append(block);
    }
  }

  function renderFilterList(containerId, key, values) {
    const el = byId(containerId); el.replaceChildren();
    for (const name of ['全部', ...values]) {
      const count = name === '全部' ? data.findings.length : data.findings.filter(x => x[key] === name).length;
      const button = document.createElement('button'); button.className = 'filter-option' + (state[key] === name ? ' active' : ''); button.type = 'button';
      button.setAttribute('aria-pressed', String(state[key] === name));
      button.innerHTML = `<span>${clean(key === 'parameter' && name !== '全部' ? label(name) : name)}</span><small>${count}</small>`;
      button.addEventListener('click', () => { state[key] = name; renderFilters(); renderFindings(); }); el.append(button);
    }
  }
  function renderFilters() {
    renderFilterList('parameter-filters','parameter', data.parameters.map(p => p.id));
    renderFilterList('tier-filters','tier', [...new Set(data.findings.map(f => f.tier))]);
  }
  function matched() {
    return data.findings.filter(f => {
      if (state.parameter !== '全部' && f.parameter !== state.parameter) return false;
      if (state.tier !== '全部' && f.tier !== state.tier) return false;
      const hay = [f.title,f.summary,f.detail,f.implication,f.area,f.region,f.kind,label(f.parameter)].join(' ').toLocaleLowerCase();
      return hay.includes(state.query.toLocaleLowerCase().trim());
    });
  }
  function renderFindings() {
    const results = matched(); const list = byId('findings'); list.replaceChildren();
    byId('result-heading').textContent = state.parameter === '全部' ? '全部发现' : label(state.parameter);
    byId('result-count').textContent = `显示 ${results.length} / ${data.findings.length} 条`;
    byId('empty').hidden = results.length !== 0;
    results.forEach(f => {
      const card = document.createElement('article'); card.className = 'finding';
      card.innerHTML = `<div class="finding-meta"><span class="pill">${clean(f.kind)}</span><span>${clean(f.region)}</span></div><h4>${clean(f.title)}</h4><p>${clean(f.summary)}</p><div class="finding-foot"><span>${clean(f.tier)} · ${f.sources.length} 条来源</span><button type="button" aria-label="查看${clean(f.title)}的证据详情">查看证据 ＋</button></div>`;
      card.querySelector('button').addEventListener('click', () => openDetail(f)); list.append(card);
    });
  }
  function openDetail(f) {
    const root = byId('detail-content');
    root.innerHTML = `<span class="tag">${clean(label(f.parameter))} / ${clean(f.kind)}</span><h2 id="detail-title">${clean(f.title)}</h2><p>${clean(f.summary)}</p><h4>证据范围与注意事项</h4><p>${clean(f.detail)}</p><h4>竞品分析用途</h4><p class="caution">${clean(f.implication)}</p><h4>原始来源</h4><ul>${f.sources.map(id => {const s=source(id); return s ? `<li><a href="${safeUrl(s.url)}" target="_blank" rel="noopener noreferrer">${clean(s.title)} ↗</a><br><span class="source-date">${clean(s.publisher)} · ${clean(s.type)}${s.published ? ' · '+clean(s.published) : ''}</span></li>` : '';}).join('')}</ul>`;
    byId('detail-dialog').showModal();
  }
  function renderGaps() {
    const root=byId('gap-list'); root.replaceChildren();
    data.gaps.forEach(g => { const item=document.createElement('article'); item.className='gap-item'; item.innerHTML=`<div>${clean(label(g.parameter))} / OPEN QUESTION</div><h3>${clean(g.question)}</h3><p>${clean(g.next)}</p>`;root.append(item); });
  }
  function renderSources() {
    const root=byId('source-list'); root.replaceChildren();
    data.sources.forEach(s => { const a=document.createElement('a'); a.className='source-item'; a.href=safeUrl(s.url); a.target='_blank'; a.rel='noopener noreferrer'; a.innerHTML=`<span class="source-num">${clean(s.id)}</span><span class="source-text"><strong>${clean(s.title)}</strong><small>${clean(s.publisher)} · ${clean(s.type)}</small></span><span aria-hidden="true" class="source-open">↗</span>`;root.append(a); });
  }
  function init() {
    byId('count-findings').textContent=data.findings.length;
    byId('count-sources').textContent=data.sources.length;
    byId('count-params').textContent=data.parameters.length;
    renderParameters(); renderFilters(); renderFindings(); renderGaps(); renderSources();
    byId('search').addEventListener('input', e => { state.query=e.target.value; renderFindings(); });
    byId('reset').addEventListener('click', () => { state.parameter='全部';state.tier='全部';state.query='';byId('search').value='';renderFilters();renderFindings(); });
    byId('dialog-close').addEventListener('click', () => byId('detail-dialog').close());
    byId('detail-dialog').addEventListener('click', e => { if(e.target === byId('detail-dialog')) byId('detail-dialog').close(); });
    const links=[...document.querySelectorAll('[data-nav]')];
    const nav=()=> { const hash=location.hash.slice(1)||'overview'; links.forEach(a=>a.classList.toggle('active',a.dataset.nav===hash)); }; window.addEventListener('hashchange',nav);nav();
  }
  fetch('data.json').then(r => { if(!r.ok) throw new Error(`HTTP ${r.status}`); return r.json(); }).then(value => {data=value;init();}).catch(() => { byId('findings').innerHTML='<div class="empty">数据加载失败。请通过静态服务器或线上部署打开页面，并检查 data.json。</div>'; });
})();
