/* Static renderer. The tracked SQLite file is canonical; intel.json is an export. */
(() => {
  const $ = id => document.getElementById(id);
  const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const safe = url => { try { const u = new URL(url); return u.protocol === 'https:' ? u.href : '#'; } catch { return '#'; } };
  const svgNS = 'http://www.w3.org/2000/svg';
  let data;
  const market = { code: '全部', region: '全部' };
  const countries = () => [...new Map(data.projects.map(p => [p.country_code,p.country])).entries()].sort((a,b)=>a[1].localeCompare(b[1],'zh-CN'));
  const source = id => data.sources.find(s => s.id === id);
  const links = ids => `<div class="source-links">${ids.map(id => {const s=source(id);return s ? `<a href="${safe(s.url)}" target="_blank" rel="noopener noreferrer">${esc(id)} · ${esc(s.publisher)}</a>` : '';}).join('')}</div>`;
  const options = (el, values) => values.forEach(x => {const o=document.createElement('option');o.value=x;o.textContent=x;el.append(o);});
  const unique = values => [...new Set(values)];

  function showProject(p) {
    const body = $('dialog-body');
    body.innerHTML = `<div class="detail-meta">${esc(p.region)} · ${esc(p.country)} · ${esc(p.category)} · ${esc(p.stage)}（截至 ${esc(p.stage_asof)}）</div><h2>${esc(p.name)}</h2><p>${esc(p.airport)}${p.iata ? ` / ${esc(p.iata)}` : ''}</p><h3>交付范围</h3><p>${esc(p.scope)}</p><h3>时间与指标</h3><p>${esc(p.milestone)}${p.metric ? ` · ${esc(p.metric)}` : ''}</p>${p.amount ? `<h3>金额及口径</h3><p>${esc(p.amount)} · ${esc(p.amount_basis)}</p>` : ''}<h3>证据边界</h3><p>${esc(p.caveat || '尚须以业主验收和最新合同公告复核当前阶段。')}</p><h3>原始来源</h3><ul>${p.source_ids.map(id=>{const s=source(id);return s ? `<li><a href="${safe(s.url)}" target="_blank" rel="noopener noreferrer">${esc(s.title)}</a> <small>(${esc(s.publisher)})</small></li>`:'';}).join('')}</ul>`;
    $('detail-dialog').showModal();
  }
  function dialogSetup() {
    if (!$('detail-dialog')) return;
    $('dialog-close').addEventListener('click',()=> $('detail-dialog').close());
    $('detail-dialog').addEventListener('click',e=>{if(e.target===$('detail-dialog')) $('detail-dialog').close();});
  }

  function projectButton(p, compact=false) {
    const b=document.createElement('button');b.type='button';
    if (compact) {
      b.innerHTML=`<b>${esc(p.name)}</b><span>${esc(p.category)} · ${esc(p.stage)} · ${esc(p.stage_asof)}</span>`;
    } else {
      b.className='project-card';
      b.innerHTML=`<span class="project-meta">${esc(p.region)} / ${esc(p.country)} / ${esc(p.iata)}</span><h3>${esc(p.name)}</h3><p>${esc(p.scope)}</p><div class="project-foot"><span>${esc(p.category)} · ${esc(p.stage_asof)}</span><b>${esc(p.stage)}</b></div>`;
    }
    b.addEventListener('click',()=>showProject(p));return b;
  }

  function drawMap(geo) {
    const root=$('world-map');
    const present=new Set(data.projects.map(p=>p.country_code));
    const position=([x,y])=>[Number(((x+180)/360*960).toFixed(1)),Number(((90-y)/180*480).toFixed(1))];
    const shape=poly=>poly.map(ring=>ring.map((pt,i)=>{const [x,y]=position(pt);return `${i?'L':'M'}${x},${y}`;}).join('')+'Z').join('');
    geo.features.forEach(f=>{
      const code=f.properties.iso_a3;
      const polygons=f.geometry.type==='MultiPolygon'?f.geometry.coordinates:f.geometry.type==='Polygon'?[f.geometry.coordinates]:[];
      const path=document.createElementNS(svgNS,'path');
      path.setAttribute('d',polygons.map(shape).join(''));
      path.setAttribute('class','map-country'+(present.has(code)?' present':''));
      path.dataset.country=code;
      const title=document.createElementNS(svgNS,'title');title.textContent=f.properties.name;path.append(title);
      if(present.has(code)){path.setAttribute('role','button');path.setAttribute('tabindex','0');path.setAttribute('aria-label',`${countries().find(x=>x[0]===code)?.[1]||f.properties.name}：查看项目`);path.addEventListener('click',()=>selectMarket(code));path.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();selectMarket(code);}});}
      root.append(path);
    });
    data.projects.forEach(p=>{
      const [x,y]=position([p.longitude,p.latitude]);const dot=document.createElementNS(svgNS,'circle');dot.setAttribute('cx',x);dot.setAttribute('cy',y);dot.setAttribute('r',3.9);dot.setAttribute('class','map-pin');dot.dataset.country=p.country_code;dot.setAttribute('role','button');dot.setAttribute('tabindex','0');dot.setAttribute('aria-label',`${p.name}：打开详情`);const t=document.createElementNS(svgNS,'title');t.textContent=`${p.country} · ${p.name} / ${p.category}`;dot.append(t);dot.addEventListener('click',e=>{e.stopPropagation();selectMarket(p.country_code);showProject(p);});dot.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();selectMarket(p.country_code);showProject(p);}});root.append(dot);
    });
    updateMap();
  }
  function selectMarket(code){market.code=code;updateMap();}
  function updateMap() {
    const applicable=data.projects.filter(p=>market.region==='全部'||p.region===market.region);
    const available=new Set(applicable.map(p=>p.country_code));
    if(market.code!=='全部'&&!available.has(market.code))market.code='全部';
    document.querySelectorAll('.map-country.present').forEach(p=>{p.classList.toggle('selected',p.dataset.country===market.code);p.style.opacity=available.has(p.dataset.country)?'1':'.32';});
    document.querySelectorAll('.map-pin').forEach(p=>{p.classList.toggle('selected',p.dataset.country===market.code);p.style.opacity=available.has(p.dataset.country)?'1':'.25';});
    const list=market.code==='全部'?applicable:applicable.filter(p=>p.country_code===market.code);
    $('market-name').textContent=market.code==='全部'?(market.region==='全部'?'全部市场':market.region):countries().find(x=>x[0]===market.code)?.[1]||market.code;
    $('market-description').textContent=`${list.length} 个有出处的机场项目样本；阶段与采购包以卡片中的原文时间为准。`;
    const tags=$('market-tags');tags.replaceChildren();
    [...countries().filter(x=>available.has(x[0]))].forEach(([code,name])=>{const b=document.createElement('button');b.type='button';b.textContent=name;b.classList.toggle('selected',code===market.code);b.setAttribute('aria-pressed',String(code===market.code));b.addEventListener('click',()=>selectMarket(code));tags.append(b);});
    const projects=$('market-projects');projects.replaceChildren();list.forEach(p=>projects.append(projectButton(p,true)));
  }
  async function about() {
    $('hero-count').textContent=data.projects.length;
    $('hero-markets').textContent=countries().length;
    $('hero-links').textContent=data.sources.length;
    options($('map-region'),unique(data.projects.map(p=>p.region)));
    $('map-region').addEventListener('change',e=>{market.region=e.target.value;market.code='全部';updateMap();});
    $('map-reset').addEventListener('click',()=>{market.region='全部';market.code='全部';$('map-region').value='全部';updateMap();});
    const partners=$('partner-grid');
    data.partners.forEach(p=>{const card=document.createElement('article');card.className='partner-card';card.innerHTML=`<span>${esc(p.role)} / ${esc(p.project)}</span><h3>${esc(p.name)}</h3><p>${esc(p.relationship)}</p><small>${esc(p.caveat)}</small>${links(p.source_ids)}`;partners.append(card);});
    const geo=await fetch('world-110m-lite.json').then(r=>{if(!r.ok)throw Error('地图数据不可用');return r.json();});drawMap(geo);
  }

  function due(s) {
    if(!s.last_checked)return true;
    const now=Date.parse(data.asof+'T00:00:00Z'),last=Date.parse(s.last_checked);
    return Number.isFinite(last)&&now-last>=s.frequency_days*86400000;
  }
  function tracking() {
    $('track-project-count').textContent=data.projects.length;
    $('track-market-count').textContent=countries().length;
    $('track-source-count').textContent=data.sources.length;
    $('track-due-count').textContent=data.sources.filter(s=>s.active&&due(s)).length;
    const signals=$('signal-list');
    const priority={高:0,中:1,低:2};
    [...data.signals].sort((a,b)=>priority[a.priority]-priority[b.priority]||b.event_date.localeCompare(a.event_date)).forEach(t=>{const card=document.createElement('article');card.className='signal-card';card.innerHTML=`<div class="signal-meta"><span class="badge ${t.priority==='高'?'high':''}">${esc(t.priority)}优先</span><span>${esc(t.status)}</span><span>${esc(t.topic)}</span><span>消息时间 ${esc(t.event_date)}</span></div><h3>${esc(t.title)}</h3><p>${esc(t.summary)}</p><p class="next"><b>下一步：</b>${esc(t.next_action)}</p>${links(t.source_ids)}`;signals.append(card);});
    options($('project-region'),unique(data.projects.map(p=>p.region)));
    options($('project-category'),unique(data.projects.map(p=>p.category)));
    options($('project-stage'),unique(data.projects.map(p=>p.stage)));
    const renderProjects=()=>{
      const region=$('project-region').value,cat=$('project-category').value,stage=$('project-stage').value,q=$('project-search').value.trim().toLocaleLowerCase();
      const filtered=data.projects.filter(p=>(region==='全部'||p.region===region)&&(cat==='全部'||p.category===cat)&&(stage==='全部'||p.stage===stage)&&[p.name,p.airport,p.country,p.scope,p.stage,p.metric].join(' ').toLocaleLowerCase().includes(q));
      $('project-result').textContent=`显示 ${filtered.length} / ${data.projects.length} 个项目；已交付并不表示有当前开放招标。`;
      $('project-list').replaceChildren(...filtered.map(p=>projectButton(p)));
    };
    ['project-region','project-category','project-stage','project-search'].forEach(id=>$(id).addEventListener(id==='project-search'?'input':'change',renderProjects));renderProjects();
    const renderSources=()=>{
      const q=$('source-search').value.trim().toLocaleLowerCase(),status=$('source-filter').value;
      const filtered=data.sources.filter(s=>[s.id,s.title,s.publisher,s.category,s.country_code].join(' ').toLocaleLowerCase().includes(q)&&(status==='全部'||(status==='待复查'?due(s):!!s.last_checked)));
      filtered.sort((a,b)=>a.priority-b.priority||a.id.localeCompare(b.id));
      $('source-result').textContent=`显示 ${filtered.length} / ${data.sources.length} 条；“待复查”依据快照日期和 frequency_days 计算。`;
      const root=$('source-list');root.replaceChildren();
      filtered.forEach(s=>{const a=document.createElement('a');a.className='resource-item';a.href=safe(s.url);a.target='_blank';a.rel='noopener noreferrer';a.innerHTML=`<div><b>${esc(s.id)} · ${esc(s.title)}</b><small>${esc(s.publisher)} / ${esc(s.category)} / ${s.priority} 级优先 / 每 ${s.frequency_days} 天 · ${s.last_checked?'上次核查 '+esc(s.last_checked.slice(0,10)):'本轮待核查'}</small></div><span>${due(s)?'待复查':'已登记'} ${s.access_status==='blocked'?'· 受限':''}</span>`;root.append(a);});
    };
    $('source-search').addEventListener('input',renderSources);$('source-filter').addEventListener('change',renderSources);renderSources();
  }
  function comparison() {
    const root=$('comparison-list');
    data.comparisons.forEach(c=>{const row=document.createElement('article');row.className='comparison-row';row.innerHTML=`<h3>${esc(c.dimension)}</h3><p>${esc(c.daifuku)}</p><p>${esc(c.pteris)}</p><p class="readout">${esc(c.readout)}<small>证据把握：${esc(c.confidence)} · 分析判断</small>${links(c.source_ids)}</p>`;root.append(row);});
  }
  fetch('intel.json').then(r=>{if(!r.ok)throw Error(`HTTP ${r.status}`);return r.json();}).then(d=>{data=d;dialogSetup();const page=document.body.dataset.page;if(page==='about')return about();if(page==='tracking')return tracking();if(page==='comparison')return comparison();}).catch(err=>{const main=document.querySelector('main');const box=document.createElement('p');box.className='scope-note';box.textContent=`数据载入失败：${err.message}。请通过静态服务器访问并核对导出文件。`;main.prepend(box);});
})();
