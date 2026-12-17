(function(){
  const list=EH.modules,nav=document.querySelector('#module-nav'),stage=document.querySelector('#module-stage');
  const roadmap=[['01','PROVE GEOMETRY','Canonical vertices + substitution'],['02','MATCH EDGES','Neighbours + displacement'],['03','LOCATE & ROUTE','World lookup + hierarchy'],['04','RENDER NEARBY','Material + LOD + terrain'],['05','MAKE IT PLAYABLE','Character + browser profile']];
  function buildNav(){nav.innerHTML='<div class="nav-heading">MODULE MVPs</div>'+list.map(m=>`<button class="module-button ${m.id===EH.state.active?'active':''}" data-module="${m.id}" aria-current="${m.id===EH.state.active?'page':'false'}"><span class="module-number">${m.number}</span><span>${m.nav}</span><span class="nav-arrow">›</span></button>`).join('');nav.querySelectorAll('[data-module]').forEach(b=>b.addEventListener('click',()=>open(b.dataset.module)));}
  function open(id){const module=list.find(x=>x.id===id);if(!module)return;EH.state.active=id;buildNav();stage.innerHTML=module.render();try{module.mount(stage);}catch(err){console.error(`Module ${id} failed`,err);stage.innerHTML=`<div class="empty-state"><b>Module UI error</b><p>${EH.safe(err.message||err)}</p></div>`;}}
  document.querySelector('#roadmap-line').innerHTML=roadmap.map(r=>`<div class="roadmap-step"><small>STEP ${r[0]}</small><b>${r[1]}</b><span>${r[2]}</span></div>`).join('');
  const seed=document.querySelector('#global-seed');
  const level=document.querySelector('#global-level');
  seed.value=EH.state.seed;
  level.value=EH.state.activeLevel;
  document.querySelectorAll('[data-meta]').forEach(b=>{b.classList.toggle('selected',b.dataset.meta===EH.state.activeMeta);b.addEventListener('click',()=>{EH.state.activeMeta=b.dataset.meta;EH.state.selected=`${b.dataset.meta}:0`;EH.state.destination=`${b.dataset.meta}:${Math.max(0,HAT_METATILES[b.dataset.meta].children.length-1)}`;EH.state.route=[];document.querySelectorAll('[data-meta]').forEach(x=>x.classList.toggle('selected',x===b));open(EH.state.active);});});
  level.addEventListener('change',()=>{EH.state.activeLevel=Number(level.value);open(EH.state.active);});
  seed.addEventListener('change',()=>{const value=Math.max(0,Math.min(999999,Number(seed.value)||0));EH.state.seed=value;seed.value=value;open(EH.state.active);});
  document.querySelector('#random-seed').addEventListener('click',()=>{EH.state.seed=Math.floor(Math.random()*1000000);seed.value=EH.state.seed;open(EH.state.active);});
  window.addEventListener('resize',()=>{clearTimeout(window.__ehResizeTimer);window.__ehResizeTimer=setTimeout(()=>open(EH.state.active),120);});
  buildNav();open(EH.state.active);
})();
