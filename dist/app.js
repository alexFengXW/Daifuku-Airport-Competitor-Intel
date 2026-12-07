/* Static renderer. The tracked SQLite file is canonical; intel.json is an export. */
(() => {
  const $ = id => document.getElementById(id);
  const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const safe = url => { try { const u = new URL(url); return u.protocol === 'https:' ? u.href : '#'; } catch { return '#'; } };
  const svgNS = 'http://www.w3.org/2000/svg';
  let data;
  const market = { code: '全部', region: '全部', airport: null, group: null, scale: 1, center: [480,240] };
  let geography = null;
  let dragStart = null;
  let dragEndedAt = 0;
  const countries = () => [...new Map(data.projects.map(p => [p.country_code,p.country])).entries()].sort((a,b)=>a[1].localeCompare(b[1],'zh-CN'));
  const source = id => data.sources.find(s => s.id === id);
  const links = ids => `<div class="source-links">${ids.map(id => {const s=source(id);return s ? `<a href="${safe(s.url)}" target="_blank" rel="noopener noreferrer">${esc(id)} · ${esc(s.publisher)}</a>` : '';}).join('')}</div>`;
  const options = (el, values) => values.forEach(x => {const o=document.createElement('option');o.value=x;o.textContent=x;el.append(o);});
  const unique = values => [...new Set(values)];
  const compactMoney = value => Number(value).toLocaleString('en-US',{maximumFractionDigits:Number(value)<1?2:1});
  const fxNote = () => `按 ${esc(data.fx.asof)} 欧洲央行参考汇率换算：US$1 ≈ ¥${Number(data.fx.usd_jpy).toFixed(2)}；只作展示，不代表历史交易汇率。`;
  const money = p => p.money_display ? `<strong class="money-main">US$${compactMoney(p.money_display.usd_m)}m${p.money_display.qualifier}</strong><small class="money-secondary">≈ ¥${compactMoney(p.money_display.jpy_m)}m${p.money_display.qualifier} · ${esc(fxNote())}</small><p>${esc(p.amount_basis)}</p>` : '';
  const partnerMoney = p => p.money_display ? `<div class="partner-amount"><strong>US$${compactMoney(p.money_display.usd_m)}m</strong><small>≈ ¥${compactMoney(p.money_display.jpy_m)}m · 2026-12-04 参考汇率约算</small><small>${esc(p.amount_basis)}</small></div>` : '';

  function showProject(p) {
    const body = $('dialog-body');
    body.innerHTML = `<div class="detail-meta">${esc(p.region)} · ${esc(p.country)} · ${esc(p.city)} · ${esc(p.category)} · ${esc(p.stage)}（截至 ${esc(p.stage_asof)}）</div><h2>${esc(p.name)}</h2><p>${esc(p.airport)}${p.iata ? ` / ${esc(p.iata)}` : ''}</p><h3>交付范围</h3><p>${esc(p.scope)}</p><h3>时间与指标</h3><p>${esc(p.milestone)}${p.metric ? ` · ${esc(p.metric)}` : ''}</p>${p.money_display ? `<h3>金额及口径</h3>${money(p)}` : ''}<h3>证据边界</h3><p>${esc(p.caveat || '尚须以业主验收和最新合同公告复核当前阶段。')}</p><h3>原始来源</h3><ul>${p.source_ids.map(id=>{const s=source(id);return s ? `<li><a href="${safe(s.url)}" target="_blank" rel="noopener noreferrer">${esc(s.title)}</a> <small>(${esc(s.publisher)})</small></li>`:'';}).join('')}</ul>`;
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
      b.innerHTML=`<b>${esc(p.city)} · ${esc(p.name)}</b><span>${esc(p.category)} · ${esc(p.stage)} · ${esc(p.stage_asof)}</span>`;
    } else {
      b.className='project-card';
      b.innerHTML=`<span class="project-meta">${esc(p.region)} / ${esc(p.country)} / ${esc(p.city)} / ${esc(p.iata)}</span><h3>${esc(p.name)}</h3><p>${esc(p.scope)}</p><div class="project-foot"><span>${esc(p.category)} · ${esc(p.stage_asof)}</span><b>${esc(p.stage)}</b></div>`;
    }
    b.addEventListener('click',()=>showProject(p));return b;
  }

  const position = ([lon,lat]) => [(lon+180)/360*960,(90-lat)/180*480];
  const airportKey = p => `${p.country_code}:${p.iata || `${p.latitude},${p.longitude}`}`;
  const airports = () => [...new Map(data.projects.map(p => [airportKey(p),{key:airportKey(p),iata:p.iata,name:p.airport,city:p.city,code:p.country_code,region:p.region,point:position([p.longitude,p.latitude])}])).values()];
  const projectsAt = a => data.projects.filter(p=>airportKey(p)===a.key);
  const svg = (tag,attrs={}) => {const e=document.createElementNS(svgNS,tag);Object.entries(attrs).forEach(([k,v])=>e.setAttribute(k,String(v)));return e;};
  const clamp = (n,low,high) => Math.max(low,Math.min(high,n));
  function clampCenter() {
    const s=market.scale;
    market.center=[clamp(market.center[0],480/s,960-480/s),clamp(market.center[1],240/s,480-240/s)];
  }
  function pointerPoint(e) {
    const root=$('world-map'),p=root.createSVGPoint();p.x=e.clientX;p.y=e.clientY;
    const screen=root.getScreenCTM();return screen?p.matrixTransform(screen.inverse()):{x:480,y:240};
  }
  function setZoom(next,anchor={x:480,y:240}) {
    const old=market.scale,s=clamp(next,1,12);
    market.center=[market.center[0]+(anchor.x-480)*(1/old-1/s),market.center[1]+(anchor.y-240)*(1/old-1/s)];
    market.scale=s;clampCenter();updateMap();
  }
  function setupPanZoom() {
    const root=$('world-map');
    root.addEventListener('pointerdown',e=>{
      if(e.button!==0 || dragStart)return;
      dragStart={id:e.pointerId,point:pointerPoint(e),center:[...market.center],scale:market.scale,moved:false};
    });
    root.addEventListener('pointermove',e=>{
      if(!dragStart||e.pointerId!==dragStart.id)return;
      const point=pointerPoint(e),dx=point.x-dragStart.point.x,dy=point.y-dragStart.point.y;
      if(!dragStart.moved && Math.hypot(dx,dy)<5)return;
      if(!dragStart.moved){dragStart.moved=true;root.setPointerCapture(e.pointerId);root.classList.add('dragging');}
      market.center=[dragStart.center[0]-dx/dragStart.scale,dragStart.center[1]-dy/dragStart.scale];
      clampCenter();updateMap();e.preventDefault();
    });
    const end=e=>{
      if(!dragStart||e.pointerId!==dragStart.id)return;
      if(dragStart.moved){dragEndedAt=performance.now();if(root.hasPointerCapture(e.pointerId))root.releasePointerCapture(e.pointerId);}
      root.classList.remove('dragging');dragStart=null;
    };
    root.addEventListener('pointerup',end);root.addEventListener('pointercancel',end);
    root.addEventListener('wheel',e=>{
      e.preventDefault();setZoom(market.scale*(e.deltaY<0?1.18:1/1.18),pointerPoint(e));
    },{passive:false});
  }
  function zoomTo(points) {
    if (!points.length) return;
    const xs=points.map(p=>p[0]),ys=points.map(p=>p[1]);
    market.center=[(Math.min(...xs)+Math.max(...xs))/2,(Math.min(...ys)+Math.max(...ys))/2];
    market.scale=Math.max(1,Math.min(8,960/(Math.max(...xs)-Math.min(...xs)+180),480/(Math.max(...ys)-Math.min(...ys)+110)));
    clampCenter();
  }
  function drawMap(geo) {
    const root=$('world-map');root.replaceChildren(svg('title'));
    root.firstChild.textContent='大福机场公开项目样本分布：世界区域聚合，可深入到机场';
    geography=svg('g');geography.id='map-geography';root.append(geography);
    const present=new Set(data.projects.map(p=>p.country_code));
    const shape=poly=>poly.map(ring=>ring.map((pt,i)=>{const [x,y]=position(pt);return `${i?'L':'M'}${x.toFixed(1)},${y.toFixed(1)}`;}).join('')+'Z').join('');
    geo.features.forEach(f=>{
      const code=f.properties.iso_a3;
      const polygons=f.geometry.type==='MultiPolygon'?f.geometry.coordinates:f.geometry.type==='Polygon'?[f.geometry.coordinates]:[];
      const path=svg('path',{d:polygons.map(shape).join(''),class:'map-country'+(present.has(code)?' present':'')});path.dataset.country=code;
      const title=svg('title');title.textContent=f.properties.name;path.append(title);
      if(present.has(code)){
        path.addEventListener('click',()=>{if(performance.now()-dragEndedAt>350)selectMarket(code);});
      }
      geography.append(path);
    });
    root.append(svg('g',{id:'map-markers'}));
    setupPanZoom();
    updateMap();
  }
  function selectRegion(region) {
    market.region=region;market.code='全部';market.airport=null;market.group=null;
    if(region==='全部'){market.scale=1;market.center=[480,240];}
    else zoomTo(airports().filter(a=>a.region===region).map(a=>a.point));
    $('map-region').value=region;updateMap();
  }
  function selectMarket(code) {
    const item=data.projects.find(p=>p.country_code===code);if(!item)return;
    market.region=item.region;market.code=code;market.airport=null;market.group=null;
    zoomTo(airports().filter(a=>a.code===code).map(a=>a.point));
    $('map-region').value=market.region;updateMap();
  }
  function selectAirport(key) {
    const a=airports().find(x=>x.key===key);if(!a)return;
    market.region=a.region;market.code=a.code;market.airport=key;market.group=null;
    market.center=[...a.point];market.scale=Math.max(market.scale,7);clampCenter();
    $('map-region').value=a.region;updateMap();
  }
  function selectAirportGroup(items) {
    market.airport=null;market.code='全部';market.group=items.map(x=>x.a.key);
    market.center=[items.reduce((sum,x)=>sum+x.a.point[0],0)/items.length,items.reduce((sum,x)=>sum+x.a.point[1],0)/items.length];
    market.scale=Math.min(12,market.scale*1.8);clampCenter();updateMap();
  }
  function marker(x,y,label,count,kind,onClick) {
    const group=svg('g',{class:`map-cluster ${kind}`,role:'button',tabindex:'0','aria-label':`${label}，${count} 个项目，点击查看`});
    group.append(svg('circle',{cx:x,cy:y,r:kind==='region'?24:kind==='airport-group'?21:18}));
    const countText=svg('text',{x,y:y+5,'text-anchor':'middle',class:'cluster-count'});countText.textContent=count;group.append(countText);
    const caption=svg('text',{x,y:y+(kind==='region'?45:kind==='airport-group'?39:34),'text-anchor':'middle',class:'cluster-caption'});caption.textContent=label;group.append(caption);
    const title=svg('title');title.textContent=`${label} · ${count} 个项目`;group.append(title);
    group.addEventListener('click',e=>{e.stopPropagation();if(performance.now()-dragEndedAt>350)onClick();});
    group.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();onClick();}});
    return group;
  }
  function updateMap() {
    if(!geography)return;
    const s=market.scale,[cx,cy]=market.center;
    geography.setAttribute('transform',`translate(480 240) scale(${s}) translate(${-cx} ${-cy})`);
    const regionProjects=data.projects.filter(p=>market.region==='全部'||p.region===market.region);
    const available=new Set(regionProjects.map(p=>p.country_code));
    geography.querySelectorAll('.map-country.present').forEach(p=>{p.classList.toggle('selected',p.dataset.country===market.code);p.style.opacity=available.has(p.dataset.country)?'1':'.3';});
    const layer=$('map-markers');layer.replaceChildren();
    const screen=([x,y])=>[480+s*(x-cx),240+s*(y-cy)];
    if(market.region==='全部'){
      unique(data.projects.map(p=>p.region)).forEach(region=>{
        const group=airports().filter(a=>a.region===region);
        const avg=[group.reduce((sum,a)=>sum+a.point[0],0)/group.length,group.reduce((sum,a)=>sum+a.point[1],0)/group.length];
        const [x,y]=screen(avg);layer.append(marker(x,y,region,data.projects.filter(p=>p.region===region).length,'region',()=>selectRegion(region)));
      });
    } else {
      const cell=s<4?84:s<7?66:48,buckets=new Map();
      airports().filter(a=>a.region===market.region).forEach(a=>{
        const [x,y]=screen(a.point);if(x<-40||x>1000||y<-40||y>520)return;
        const key=`${Math.floor(x/cell)}:${Math.floor(y/cell)}`;
        if(!buckets.has(key))buckets.set(key,[]);
        buckets.get(key).push({a,x,y});
      });
      buckets.forEach(items=>{
        const x=items.reduce((sum,item)=>sum+item.x,0)/items.length;
        const y=items.reduce((sum,item)=>sum+item.y,0)/items.length;
        const count=items.reduce((sum,item)=>sum+projectsAt(item.a).length,0);
        const pin=items.length>1
          ?marker(x,y,`${items.length} 座机场`,count,'airport-group',()=>selectAirportGroup(items))
          :marker(x,y,items[0].a.city,count,'airport',()=>selectAirport(items[0].a.key));
        if(items.length===1){
          pin.setAttribute('aria-label',`${items[0].a.city} · ${items[0].a.iata||items[0].a.name}，${count} 个项目，点击查看`);
          if(market.airport===items[0].a.key)pin.classList.add('selected');
        }
        if(market.code!=='全部'&&items.every(item=>item.a.code!==market.code))pin.style.opacity='.34';
        layer.append(pin);
      });
    }
    let list=market.code==='全部'?regionProjects:regionProjects.filter(p=>p.country_code===market.code);
    if(market.airport)list=list.filter(p=>airportKey(p)===market.airport);
    else if(market.group)list=list.filter(p=>market.group.includes(airportKey(p)));
    const airport=airports().find(a=>a.key===market.airport);
    $('market-name').textContent=airport?(`${airport.city} · ${airport.iata} / ${airport.name}`):market.group?`${market.group.length} 座机场 · 城市列表可定位`:market.code!=='全部'?(countries().find(x=>x[0]===market.code)?.[1]||market.code):(market.region==='全部'?'全球项目样本':market.region);
    $('market-description').textContent=`${list.length} 个项目 · ${unique(list.map(airportKey)).length} 座机场。拖动地图定位，滚轮或按钮缩放；点城市跳转机场。`;
    const tags=$('market-tags');tags.replaceChildren();
    countries().filter(x=>available.has(x[0])).forEach(([code,name])=>{
      const b=document.createElement('button');b.type='button';
      b.textContent=`${name} ${regionProjects.filter(p=>p.country_code===code).length}`;
      b.classList.toggle('selected',code===market.code);b.setAttribute('aria-pressed',String(code===market.code));
      b.addEventListener('click',()=>selectMarket(code));tags.append(b);
    });
    const cities=$('city-tags');cities.replaceChildren();
    if(market.region!=='全部'){
      airports().filter(a=>a.region===market.region&&(market.code==='全部'||a.code===market.code)&&(!market.group||market.group.includes(a.key)))
        .sort((a,b)=>a.city.localeCompare(b.city,'zh-CN')||a.iata.localeCompare(b.iata))
        .forEach(a=>{
          const b=document.createElement('button');b.type='button';b.textContent=`${a.city} · ${a.iata} ${projectsAt(a).length}`;
          b.title=a.name;b.classList.toggle('selected',market.airport===a.key);
          b.setAttribute('aria-pressed',String(market.airport===a.key));
          b.addEventListener('click',()=>selectAirport(a.key));cities.append(b);
        });
    }
    const projects=$('market-projects');projects.replaceChildren();list.forEach(p=>projects.append(projectButton(p,true)));
    $('map-zoom').textContent=`${s.toFixed(1)}×`;
    $('map-zoom-out').disabled=s<=1.01;
  }
  async function about() {
    $('hero-count').textContent=data.projects.length;
    $('hero-markets').textContent=countries().length;
    $('hero-links').textContent=data.sources.length;
    options($('map-region'),unique(data.projects.map(p=>p.region)));
    $('map-region').addEventListener('change',e=>selectRegion(e.target.value));
    $('map-reset').addEventListener('click',()=>selectRegion('全部'));
    $('map-back').addEventListener('click',()=>selectRegion(market.region==='全部'?'全部':market.region));
    $('map-zoom-in').addEventListener('click',()=>setZoom(market.scale*1.35));
    $('map-zoom-out').addEventListener('click',()=>setZoom(market.scale/1.35));
    const partners=$('partner-grid');
    const evidenceRank = level => level?.startsWith('已授标') ? 0 : level?.startsWith('已供货') || level?.startsWith('已交付') ? 1 : level?.startsWith('报价计划') ? 2 : 3;
    [...data.partners].sort((a,b)=>evidenceRank(a.evidence_level)-evidenceRank(b.evidence_level)||a.id.localeCompare(b.id)).forEach(p=>{const card=document.createElement('article');card.className='partner-card';card.innerHTML=`<div class="evidence-pill">${esc(p.evidence_level || '项目公开关系')}</div><span>${esc(p.role)} / ${esc(p.project)}</span><h3>${esc(p.name)}</h3><p>${esc(p.relationship)}</p>${partnerMoney(p)}<small>${esc(p.caveat)}</small>${links(p.source_ids)}`;partners.append(card);});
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
    [...data.signals].sort((a,b)=>priority[a.priority]-priority[b.priority]||b.event_date.localeCompare(a.event_date)).forEach(t=>{const card=document.createElement('article');card.className='signal-card';card.innerHTML=`<div class="signal-meta"><span class="badge ${t.priority==='高'?'high':''}">${esc(t.priority)}优先</span><span>${esc(t.status)}</span><span>${esc(t.topic)}</span><span>消息时间 ${esc(t.event_date)}</span></div><h3>${esc(t.title)}</h3><p>${esc(t.summary)}</p>${t.id==='T03'?`<small class="money-secondary">原始披露：¥65,244m；同期 ¥53,684m · ${esc(fxNote())}</small>`:''}<p class="next"><b>下一步：</b>${esc(t.next_action)}</p>${links(t.source_ids)}`;signals.append(card);});
    options($('project-region'),unique(data.projects.map(p=>p.region)));
    options($('project-category'),unique(data.projects.map(p=>p.category)));
    options($('project-stage'),unique(data.projects.map(p=>p.stage)));
    const renderProjects=()=>{
      const region=$('project-region').value,cat=$('project-category').value,stage=$('project-stage').value,q=$('project-search').value.trim().toLocaleLowerCase();
      const filtered=data.projects.filter(p=>(region==='全部'||p.region===region)&&(cat==='全部'||p.category===cat)&&(stage==='全部'||p.stage===stage)&&[p.name,p.airport,p.city,p.iata,p.country,p.scope,p.stage,p.metric].join(' ').toLocaleLowerCase().includes(q));
      $('project-result').textContent=`显示 ${filtered.length} / ${data.projects.length} 个项目；已交付并不表示有当前开放招标。`;
      $('project-list').replaceChildren(...filtered.map(p=>projectButton(p)));
    };
    ['project-region','project-category','project-stage','project-search'].forEach(id=>$(id).addEventListener(id==='project-search'?'input':'change',renderProjects));renderProjects();
    const renderSources=()=>{
      const q=$('source-search').value.trim().toLocaleLowerCase(),status=$('source-filter').value;
      const filtered=data.sources.filter(s=>[s.id,s.title,s.publisher,s.category,s.kind,s.country_code,s.note].join(' ').toLocaleLowerCase().includes(q)&&(status==='全部'||(status==='外部'?s.kind==='一手外部资料':status==='待复查'?due(s):!!s.last_checked)));
      filtered.sort((a,b)=>a.priority-b.priority||a.id.localeCompare(b.id));
      $('source-result').textContent=`显示 ${filtered.length} / ${data.sources.length} 条；“待复查”依据快照日期和 frequency_days 计算。`;
      const root=$('source-list');root.replaceChildren();
      filtered.forEach(s=>{const a=document.createElement('a');a.className='resource-item';a.href=safe(s.url);a.target='_blank';a.rel='noopener noreferrer';a.innerHTML=`<div><b>${esc(s.id)} · ${esc(s.title)}</b><small>${esc(s.publisher)} / ${esc(s.kind)} / ${esc(s.category)} / ${s.priority} 级优先 / 每 ${s.frequency_days} 天 · ${s.last_checked?'上次核查 '+esc(s.last_checked.slice(0,10)):'本轮待核查'}</small></div><span>${due(s)?'待复查':'已登记'} ${s.access_status==='blocked'?'· 受限':''}</span>`;root.append(a);});
    };
    $('source-search').addEventListener('input',renderSources);$('source-filter').addEventListener('change',renderSources);renderSources();
  }
  function comparison() {
    const root=$('comparison-list');
    data.comparisons.forEach(c=>{const row=document.createElement('article');row.className='comparison-row';row.innerHTML=`<h3>${esc(c.dimension)}</h3><p>${esc(c.daifuku)}</p><p>${esc(c.pteris)}</p><p class="readout">${esc(c.readout)}<small>证据把握：${esc(c.confidence)} · 分析判断</small>${links(c.source_ids)}</p>`;root.append(row);});
  }
  fetch('intel.json').then(r=>{if(!r.ok)throw Error(`HTTP ${r.status}`);return r.json();}).then(d=>{data=d;dialogSetup();const page=document.body.dataset.page;if(page==='about')return about();if(page==='tracking')return tracking();if(page==='comparison')return comparison();}).catch(err=>{const main=document.querySelector('main');const box=document.createElement('p');box.className='scope-note';box.textContent=`数据载入失败：${err.message}。请通过静态服务器访问并核对导出文件。`;main.prepend(box);});
})();
