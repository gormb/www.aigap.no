let _db;const db=()=>_db||(_db=import('https://cdn.jsdelivr.net/npm/@supabase/supabase-js/+esm').then(m=>m.createClient(SUPABASE.url,SUPABASE.publishableKey))); // single client (avoid "Multiple GoTrueClient instances")
const iso=v=>v&&new Date(new Date(v).getTime()-new Date().getTimezoneOffset()*60000).toISOString().slice(0,16);
const utc=v=>v?new Date(v).toISOString():null; // datetime-local (local time) → correct UTC for Supabase
const stat=r=>{const n=Date.now(),f=new Date(r.dtfrom).getTime(),t=new Date(r.dtto).getTime();
  return n<f?['ok','waiting']:n>t?['exp','expired']:(t-n<7*864e5?['soon','expiring soon']:['ok','active'])};
const gridEl=document.getElementById('grid');
const grid=async()=>{const{data,error}=await (await db()).from('codes').select('*').order('dtfrom',{ascending:false});
  if(error){gridEl.innerHTML=`<p class="exp">${error.message}</p>`;return}
  // used per code: unique devices that activated the code (premium_activate)
  const{data:usage}=await (await db()).from('usage').select('code_id,fingerprint').eq('event','premium_activate');
  const useCount={};(usage||[]).forEach(u=>{const k=u.code_id||'-';(useCount[k]=useCount[k]||new Set()).add(u.fingerprint)});
  gridEl.innerHTML=`<table><tr><th>code</th><th>book</th><th>emails</th><th>limit</th><th>usage</th><th>from</th><th>to</th><th>status</th><th></th></tr>`+(data||[]).map(r=>{
    const[c,label]=stat(r), used=useCount[r.code]?.size||0;
    return `<tr><td>${r.code}</td><td>${r.book||'-'}</td><td>${(r.mails||'').split(',').filter(Boolean).map(m=>m.trim()).join('<br>')||'-'}</td>
      <td>${r.use_limit??'∞'}</td><td class="${r.use_limit!=null&&used>=r.use_limit?'exp':'ok'}">${used}/${r.use_limit??'∞'}</td>
      <td>${(r.dtfrom||'').slice(0,16)}</td><td>${(r.dtto||'').slice(0,16)}</td>
      <td class="${c}">${label}</td>
      <td><button onclick="edit('${r.code}')">✎</button> <button onclick="resetUsage('${r.code}')" title="tøm bruk">🧹</button> <button onclick="del('${r.code}')">×</button></td></tr>`}).join('')+'</table>'||'<p>(empty)</p>'};
window.resetUsage=async c=>{if(confirm('Tøm all bruk (usage) for '+c+'?')){await (await db()).from('usage').delete().eq('code_id',c);grid()}};
window.resetF=()=>{f.reset();code.value='';dtFrom.value=iso(Date.now());dtTo.value='2099-12-31T23:59'};
window.edit=async c=>{const{data}=await (await db()).from('codes').select('*').eq('code',c).single();
  if(data){code.value=data.code;c_book.value=data.book||'';c_limit.value=data.use_limit??'';dtFrom.value=iso(data.dtfrom);dtTo.value=iso(data.dtto);mails.value=data.mails||''}};
window.del=async c=>{if(confirm('Delete '+c+'?')){await (await db()).from('codes').delete().eq('code',c);grid()}};
window.save=async e=>{e.preventDefault();
      await (await db()).from('codes').upsert({code:code.value.trim(),book:c_book.value.trim(),use_limit:c_limit.value!==''?+c_limit.value:null,dtfrom:utc(dtFrom.value)||new Date().toISOString(),dtto:utc(dtTo.value)||'2099-12-31T23:59:59Z',mails:mails.value.trim()});
  resetF();grid()};
resetF();grid();

// === books (auto-deploy links) ===
const gridBEl=document.getElementById('gridB');
// deployed-field color from public.log (k='sync'|'sync_error'): ok=green (last run ok),
// soon=yellow (last failed but an earlier ok exists), exp=red (never ok, or empty log)
const gridB=async()=>{const{data,error}=await (await db()).from('books').select('*').order('book',{ascending:true});
  if(error){gridBEl.innerHTML=`<p class="exp">${error.message}</p>`;return}
  const{data:logs}=await (await db()).from('log').select('u,k,ts').in('k',['sync','sync_error']).order('ts',{ascending:true});
  const hist={};(logs||[]).forEach(r=>{(hist[r.u]=hist[r.u]||[]).push(r)});
  const st=u=>{const a=hist[u]||[];if(!a.length)return ['exp','aldri ok / tom logg'];const last=a[a.length-1];
    return last.k==='sync'?['ok','siste synk ok']:(a.some(x=>x.k==='sync')?['soon','siste synk feilet (tidligere ok)']:['exp','aldri ok'])};
  gridBEl.innerHTML=(data||[]).length?`<table><tr><th>book</th><th>deployed</th><th>prod</th><th>autosync from</th><th>autosync to</th><th>premCheck (s)</th><th></th></tr>`+data.map(r=>{const[c,tip]=st(r.book);
    return `<tr><td>${r.book}</td><td>${r.deployed?`<a class="${c}" title="${tip}" href="https://aigap.no/b?book=${encodeURIComponent(r.deployed)}" target="_blank">${r.deployed}</a>`:'-'}</td><td>${r.prod?`<a href="${r.prod}" target="_blank">link</a>`:'-'}</td>
      <td>${(r.dtautosyncfrom||'').slice(0,16)||'-'}</td><td>${(r.dtautosyncto||'').slice(0,16)||'-'}</td>
      <td>${r.premiumCheckInterval??60}</td>
      <td><button onclick="editB('${r.book}')">✎</button> <button onclick="bookLog('${r.book}')" title="siste synk">⏱</button> <button onclick="delB('${r.book}')">×</button></td></tr>`}).join('')+'</table>':'<p>(empty)</p>'}
window.resetB=()=>{fB.reset()}
window.editB=async b=>{const{data}=await (await db()).from('books').select('*').eq('book',b).single();
  if(data){b_book.value=data.book;b_deployed.value=data.deployed||'';b_prod.value=data.prod||'';b_dtFrom.value=iso(data.dtautosyncfrom)||'';b_dtTo.value=iso(data.dtautosyncto)||'';b_premInt.value=data.premiumCheckInterval??''}}
window.delB=async b=>{if(confirm('Delete '+b+'?')){await (await db()).from('books').delete().eq('book',b);gridB()}}
window.saveB=async e=>{e.preventDefault();
  await (await db()).from('books').upsert({book:b_book.value.trim(),deployed:b_deployed.value.trim(),prod:b_prod.value.trim(),dtautosyncfrom:utc(b_dtFrom.value),dtautosyncto:utc(b_dtTo.value),premiumCheckInterval:b_premInt.value!==''?+b_premInt.value:60});
  resetB();gridB()}
resetB();gridB();
// === book_versions (visningsnavn per bok / språk – driver bokvelgeren i leseren) ===
const gridVEl=document.getElementById('gridV');
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])); // text cells
const q=s=>String(s??'').replace(/\\/g,'\\\\').replace(/'/g,"\\'"); // inside onclick="...('...')"
const gridV=async()=>{const{data,error}=await (await db()).from('book_versions').select('*').order('book',{ascending:true}).order('version',{ascending:true});
  if(error){gridVEl.innerHTML=`<p class="exp">${error.message}</p>`;return}
  gridVEl.innerHTML=(data||[]).length?`<table><tr><th>book</th><th>version</th><th>name</th><th>description</th><th></th></tr>`+data.map(r=>
    `<tr><td>${esc(r.book)}</td><td>${esc(r.version)}</td><td>${esc(r.name)}</td><td>${esc(r.description)}</td>
     <td><button onclick="editV('${q(r.book)}','${q(r.version)}')">✎</button> <button onclick="delV('${q(r.book)}','${q(r.version)}')">×</button></td></tr>`).join('')+'</table>':'<p>(empty)</p>'}
window.resetV=()=>{fV.reset()}
window.editV=async(b,v)=>{const{data}=await (await db()).from('book_versions').select('*').eq('book',b).eq('version',v).single();
  if(data){v_book.value=data.book;v_version.value=data.version;v_name.value=data.name||'';v_desc.value=data.description||''}}
window.delV=async(b,v)=>{if(confirm(`Delete ${b}/${v}?`)){await (await db()).from('book_versions').delete().eq('book',b).eq('version',v);gridV()}}
window.saveV=async e=>{e.preventDefault();
  await (await db()).from('book_versions').upsert({book:v_book.value.trim(),version:v_version.value.trim(),name:v_name.value.trim(),description:v_desc.value.trim()});
  resetV();gridV()}
resetV();gridV();
// === book_variant (varianter per book, gir EN+NO og FREE+PREM) – redigeres i skjemaet, vises i treet under ===
const vrUrl=(b,v)=>`https://aigap.no/b/_r/?book=../${b}/${v}/${v}.pdf`; // leseren ligger i /b/_r/, så ../ = /b/
window.resetVr=()=>{fVr.reset();vr_dtFrom.value=iso(Date.now());vr_dtTo.value='2099-12-31T23:59'};
window.editVr=async(b,v)=>{const{data}=await (await db()).from('book_variant').select('*').eq('book',b).eq('variant',v).single();
  if(data){vr_book.value=data.book;vr_variant.value=data.variant;vr_title_no.value=data.title_no||'';vr_title_en.value=data.title_en||'';vr_desc.value=data.description||'';vr_dtFrom.value=iso(data.dtfrom)||'';vr_dtTo.value=iso(data.dtto)||''}
  document.getElementById('fVr').scrollIntoView({behavior:'smooth',block:'center'})};
window.saveVr=async e=>{e.preventDefault();
  await (await db()).from('book_variant').upsert({book:vr_book.value.trim(),variant:vr_variant.value.trim(),title_no:vr_title_no.value.trim(),title_en:vr_title_en.value.trim(),description:vr_desc.value.trim(),dtfrom:utc(vr_dtFrom.value)||new Date().toISOString(),dtto:utc(vr_dtTo.value)||'2099-12-31T23:59:59Z'});
  resetVr();tcLoad();tcMsg('variant lagret')};
// Create: dispatcher build-variant.yml – den skriver b/<book>/<variant>/<variant>.{md,pdf} og committer
// Statusen skrives ved knappen (alltid synlig i treet) og i den globale statuslinjen
window.buildVr=async(btn,b,v)=>{
  const show=h=>{const e=btn&&btn.closest('.tcVarBody')&&btn.closest('.tcVarBody').querySelector('.tcVarMsg');if(e)e.innerHTML=h;tcMsg(h)};
  show(`${esc(v)}: dispatcher …`);
  try{
    const{data,error}=await (await db()).from('cfg').select('val').eq('id','ghtoken').single();
    if(error||!(data&&data.val))throw new Error('mangler cfg-rad id=ghtoken (GitHub-token med Actions: write)');
    const r=await fetch('https://api.github.com/repos/gormb/www.aigap.no/actions/workflows/build-variant.yml/dispatches',{
      method:'POST',
      headers:{Authorization:'Bearer '+data.val,Accept:'application/vnd.github+json','Content-Type':'application/json'},
      body:JSON.stringify({ref:'main',inputs:{book:b,variant:v}})});
    if(r.status!==204)throw new Error('github: '+((await r.json().catch(()=>({}))).message||r.status));
    show(`${esc(v)}: bygg startet → <a href="https://github.com/gormb/www.aigap.no/actions/workflows/build-variant.yml" target="_blank">se kjøringen ↗</a> · skriver b/${esc(b)}/${esc(v)}/<b>${esc(v)}</b>.md + .pdf`);
  }catch(e){show(`${esc(v)}: ${esc(e.message)}`)}
};
// === Radio ("Update Music"): per bok og per variant – Spotify-spillelista «<tittel> Radio» + public.redir-raden r<…> ===
// Knappene «♪ Update Music» sitter på hver bok og hver variant i treet under.
// Sangene leses fra variantens/bokens egen .md-sidecar (NO_PREM først), løses via redir (Music) til
// Spotify-spor, og skrives inn i spillelista. Shortlenka https://aigap.no/r<…> peker på spillelista.
// Spotify-tokenen ligger i cfg-raden id='spotify' (val = access token; kan leses av alle med site-nøkkelen).
const RADIO_GROUP='Radio', RADIO_SORT=4.5, RADIO_ED=['NO_PREM','NO_FREE','EN_PREM','EN_FREE'];
const radBookKey=b=>'r'+String(b||'').split(/(?=[A-Z])/).map(w=>w[0]||'').join('').toLowerCase(); // LifeDemandedDeath→rldd
const radVarKey=v=>'r'+String(v||'').toLowerCase();                                                       // LddInnovKi→rlddinnovki
const radSidecar=async(book,variant)=>{ // variantens/bokens .md: NO_PREM først, så de andre utgavene
  const base=variant?`../${book}/${variant}/${variant}`:`../${book}/${book}`;
  for(const ed of RADIO_ED){try{const r=await fetch(`${base}_${ed}.md`,{cache:'no-store'});if(r.ok)return{text:await r.text(),ed,base}}catch(e){}}
  return null};
const radSongs=txt=>{ // 🎵 [tittel; artist](https://aigap.no/m<key>) → [{key,label}]
  const out=[],re=/^\u{1F3B5}\s*\[([^\]]*)\]\((\S+?)\)/u,key=/(?:aigap\.no\/m|gormb\.github\.io\/_\/?\?m)([A-Za-z0-9]+)/;
  for(const line of String(txt||'').split(/\r?\n/)){const m=re.exec(line.trim());if(!m)continue;const k=key.exec(m[2]);if(k)out.push({key:k[1],label:m[1].trim()})}
  return out};
const radRedirMap=async()=>{ // samme aliaser som music.js: id, m+id, id uten m, uten qr/qra
  const{data,error}=await(await db()).from('redir').select('id,url').eq('group','Music');
  if(error)throw new Error('redir: '+error.message);
  const out={};(data||[]).forEach(r=>{const i=String(r.id||'').trim();if(!i)return;
    const keys=[i,'m'+i];if(i[0]==='m')keys.push(i.slice(1));if(i.endsWith('qr'))keys.push(i.slice(0,-2));if(i.endsWith('qra'))keys.push(i.slice(0,-3));
    keys.forEach(k=>{if(out[k]==null)out[k]=r.url})});
  return out};
const radUris=async songs=>{const map=await radRedirMap(),uris=[],skip=[];
  for(const s of songs){const url=map[s.key],m=/open\.spotify\.com\/(track|playlist|album|episode)\/([A-Za-z0-9]+)/.exec(url||'');
    if(!url)skip.push(`${s.key}: ikke i redir`);else if(m&&m[1]==='track')uris.push('spotify:track:'+m[2]);else skip.push(`${s.key}: ${m?m[1]:'ikke spotify'}`)}
  return{uris:[...new Set(uris)],skip}};
const radTitle=async(book,variant)=>{const d=await db();
  if(variant){const{data}=await d.from('book_variant').select('title_no,title_en').eq('book',book).eq('variant',variant).maybeSingle();
    return ((data&&(data.title_en||data.title_no))||variant)+' Radio'}
  const{data}=await d.from('book_versions').select('version,name').eq('book',book);
  const en=(data||[]).find(x=>x.version==='EN'),no=(data||[]).find(x=>x.version==='NO');
  return ((en&&en.name)||(no&&no.name)||book)+' Radio'};
const radCfg=async id=>{const{data,error}=await(await db()).from('cfg').select('val').eq('id',id).maybeSingle();
  if(error)throw new Error('cfg: '+error.message);return data&&data.val?String(data.val).trim():''};
const radRefresh=async()=>{ // PKCE refresh token + client id (no client secret needed)
  const rt=await radCfg('spotify_refresh_token'),cid=await radCfg('spotify_client_id');
  if(!rt||!cid)return '';
  const r=await fetch('https://accounts.spotify.com/api/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({grant_type:'refresh_token',refresh_token:rt,client_id:cid})});
  const j=await r.json().catch(()=>({}));
  if(!r.ok||!j.access_token)throw new Error('spotify refresh: '+((j.error_description||j.error)||r.status));
  const d=await db();await d.from('cfg').upsert({id:'spotify_user_token',val:j.access_token});
  if(j.refresh_token)await d.from('cfg').upsert({id:'spotify_refresh_token',val:j.refresh_token});
  return j.access_token};
const radToken=async()=>{ // user token from b/_adm/music.html (PKCE login + Lagre til cfg); cfg 'spotify' is only an app token and cannot edit playlists
  let t=(await radCfg('spotify_user_token')).replace(/^Bearer\s+/i,'');
  if(t){const r=await fetch('https://api.spotify.com/v1/me',{headers:{Authorization:'Bearer '+t}});if(r.ok)return t}
  const fresh=await radRefresh();if(fresh)return fresh;
  throw new Error(t?"Spotify-bruker-tokenet er utlopt - apne b/_adm/music.html, logg inn med Spotify og trykk Lagre til cfg":"mangler Spotify-bruker-token - apne b/_adm/music.html, logg inn med Spotify og trykk Lagre til cfg")};
const spCall=async(tok,path,opt={})=>{const r=await fetch('https://api.spotify.com/v1'+path,
    {...opt,headers:{Authorization:'Bearer '+tok,'Content-Type':'application/json',...(opt.headers||{})}});
  if(r.status===204)return null;const j=await r.json().catch(()=>({}));
  if(!r.ok)throw new Error('spotify: '+((j.error&&j.error.message)||r.status)+(r.status===401?" - sett/oppdater cfg-raden id='spotify' med en gyldig access-token":''));return j};
window.updateMusic=async(btn,book,variant)=>{ // opprett/oppdater Spotify-spillelista og r-raden i redir
  const host=btn&&btn.closest('.tcVarBody')
    ,box=(host&&host.querySelector('.tcVarMsg'))||(btn&&btn.closest('.tcBook')&&btn.closest('.tcBook').querySelector('.tcBookMsg'))||null
    ,show=h=>{if(box)box.innerHTML=h;tcMsg(`♪ ${esc(book)}${variant?'/'+esc(variant):''}: ${h}`)};
  if(btn)btn.disabled=true;
  try{
    show('leser .md …');
    const title=await radTitle(book,variant),sc=await radSidecar(book,variant);
    if(!sc)throw new Error('finner ingen .md-sidecar for '+(variant?`${book}/${variant}`:book));
    const songs=radSongs(sc.text),{uris,skip}=await radUris(songs);
    if(!songs.length)throw new Error('ingen 🎵-linjer i '+esc(sc.ed)+'-sidecaren');
    if(!uris.length)throw new Error('ingen Spotify-spor kunne løses ('+(skip.slice(0,3).join('; ')||'-')+')');
    show(`.md (${esc(sc.ed)}): ${songs.length} sanger, ${uris.length} spor${skip.length?`, ${skip.length} hoppet over`:''} - spotify …`);
    const tok=await radToken(),d=await db(),idRad=variant?radVarKey(variant):radBookKey(book);
    const{data:ex}=await d.from('redir').select('id,url').eq('id',idRad).maybeSingle();
    let pid=(ex&&/playlist\/([A-Za-z0-9]+)/.exec(ex.url||'')||[])[1],made=false;
    if(pid)await spCall(tok,`/playlists/${pid}`,{method:'PUT',body:JSON.stringify({name:title})});
    else{const pl=await spCall(tok,'/me/playlists',{method:'POST',body:JSON.stringify({name:title,public:false,description:'https://aigap.no/'+idRad})});pid=pl.id;made=true}
    if(uris.length){await spCall(tok,`/playlists/${pid}/tracks`,{method:'PUT',body:JSON.stringify({uris:uris.slice(0,100)})});
      for(let i=100;i<uris.length;i+=100)await spCall(tok,`/playlists/${pid}/tracks`,{method:'POST',body:JSON.stringify({uris:uris.slice(i,i+100)})})}
    const url='https://open.spotify.com/playlist/'+pid;
    const{error}=await d.from('redir').upsert({id:idRad,url,desc:title,group:RADIO_GROUP,sort:RADIO_SORT,present:'none'});
    if(error)throw new Error('redir: '+error.message);
    show(`${made?'laget':'oppdatert'} «${esc(title)}» · ${uris.length} spor → <a href="${esc(url)}" target="_blank">spilleliste ↗</a> · <a href="https://aigap.no/${esc(idRad)}" target="_blank">aigap.no/${esc(idRad)} ↗</a>`);
  }catch(e){show('<span class="exp">'+esc(e.message||e)+'</span>')}
  finally{if(btn)btn.disabled=false}
};
resetVr();
// === usage (logg) – gruppert (bok → kode) og utvidbar ===
const gridUEl=document.getElementById('gridU');
const gridU=async()=>{const{data,error}=await (await db()).from('usage').select('*,codes(code)').order('created_at',{ascending:false}).limit(1000);
  if(error){gridUEl.innerHTML=`<p class="exp">${error.message}</p>`;return}
  if(!(data||[]).length){gridUEl.innerHTML='<p>(empty)</p>';return}
  const byBook={};
  (data||[]).forEach(r=>{(byBook[r.book||'(ingen bok)']=byBook[r.book||'(ingen bok)']||[]).push(r)});
  const byCode=rows=>{const g={};rows.forEach(r=>{const k=r.codes?.code||r.code_id||'-';(g[k]=g[k]||[]).push(r)});return Object.entries(g)};
  gridUEl.innerHTML=Object.entries(byBook).map(([b,rows])=>`<details><summary>📖 ${b} - ${rows.length}</summary>`+
    byCode(rows).map(([c,cr])=>`<details style="margin-left:1.2em"><summary>🔑 ${c} - ${cr.length}</summary>`+
      cr.map(r=>`<div style="margin-left:2em">${(r.created_at||'').slice(0,16)} · ${r.event||''} · p${r.page??''} · ${(r.fingerprint||'').slice(0,8)}</div>`).join('')
    +`</details>`).join('')+`</details>`).join('')};
gridU();

// === book sync result (public.log) – per-book ⏱ button in the books grid ===
window.bookLog=async b=>{const el=document.getElementById('bLog');
  const{data,error}=await (await db()).from('log').select('*').eq('u',b).in('k',['sync','sync_error']).order('ts',{ascending:false}).limit(10);
  if(error){el.innerHTML=`<p class="exp">${error.message}</p>`;return}
  el.innerHTML=`<p><b>${b}</b> – siste synk</p>`+(!(data||[]).length?'<p>(empty)</p>':
    `<table><tr><th>ts</th><th></th><th>kind</th><th>msg</th></tr>`+
    data.map(r=>`<tr><td>${(r.ts||'').slice(0,16).replace('T',' ')}</td><td class="${r.k==='sync'?'ok':'exp'}">${r.k==='sync'?'✓':'✗'}</td><td>${(r.d&&r.d.kind)||''}</td><td>${(r.d&&r.d.msg)||''}</td></tr>`).join('')+`</table>`);};

// === book_chapter (TOC: bok → variant → hovedkapittel → underkapittel; dra = flytt, Ctrl/⌘ = kopi) ===
const tcBoardEl=document.getElementById('tcBoard');
const TC_UNPLACED='LddUnplaced';
let tcVers={},tcChapRows=[],tcBooks=[],tcChapters={},tcMods=false,tcReady=false,tcDragging=false;
document.addEventListener('keydown',e=>{if(e.ctrlKey||e.metaKey)tcMods=true});
document.addEventListener('keyup',e=>{if(!e.ctrlKey&&!e.metaKey)tcMods=false});
const tcMsg=h=>{const e=document.getElementById('vrMsg');if(e)e.innerHTML=h};
const tcNorm=s=>String(s||'').replace(/[\u201c\u201d]/g,'"').replace(/[\u2018\u2019]/g,"'").replace(/\u00a0/g,' ').replace(/\s+/g,' ').trim();
const tcText=el=>{ // contenteditable → text med CR bevart (textContent mister <br>/blokk-brudd)
  let s='';
  (function walk(n){for(const c of n.childNodes){
    if(c.nodeType===3)s+=c.nodeValue;
    else if(c.nodeType===1){
      if(c.tagName==='BR')s+='\n';
      else{const blk=/^(DIV|P|LI|TR|H[1-6])$/.test(c.tagName);if(blk&&s&&!s.endsWith('\n'))s+='\n';walk(c);if(blk&&!s.endsWith('\n'))s+='\n';}
    }
  }})(el);
  return s.replace(/\u00a0/g,' ').replace(/[ \t]+\n/g,'\n').replace(/\n{3,}/g,'\n\n').replace(/^\s+|\s+$/g,'');
};
const tcSubs=r=>String(r.subchapters||'').split('|').map(s=>s.trim()).filter(Boolean);
const tcBookChapters=async book=>{ // bokens egne ## / ### overskrifter, lest på nytt fra boken (md) hver gang
  for(const ed of ['NO_PREM','NO_FREE','EN_PREM','EN_FREE']){
    try{const r=await fetch(`../${book}/${book}_${ed}.md`,{cache:'no-store'});if(!r.ok)continue;
      const ch=[];let cur=null;
      (await r.text()).split('\n').forEach(l=>{const m=l.match(/^(#{2,3})\s+(.*)$/);if(!m)return;
        const t=tcNorm(m[2].replace(/\s*#+\s*$/,''));
        if(m[1]==='##'){cur={name:t,subs:[]};ch.push(cur)}else if(cur)cur.subs.push(t)});
      if(ch.length)return ch;
    }catch(e){}
  }
  return [];
};
const tcTOC=book=>tcChapters[book]||[]; // hele bokens kapittelliste (alle hoved- og underkapitler)
const tcVarsOf=book=>{ // varianter fra book_variant + ev. varianter som bare finnes i book_chapter
  const s=new Set(Object.keys(tcVers[book]||{}));
  tcChapRows.forEach(r=>{if(r.book===book&&r.variant&&r.variant!==TC_UNPLACED)s.add(r.variant)});
  return [...s].sort((a,b)=>String(a).localeCompare(String(b)));
};
const tcMarkDups=()=>{ // underkapittel som finnes i mer enn én variant (i samme bok) vises i kursiv
  tcBoardEl.querySelectorAll('.tcBook').forEach(bk=>{const n={};
    bk.querySelectorAll('.tcVar:not([data-unplaced]) .tcSubs .tcName').forEach(el=>{const k=tcNorm(el.textContent);n[k]=(n[k]||0)+1});
    bk.querySelectorAll('.tcSubs .tcName').forEach(el=>el.classList.toggle('tcDup',(n[tcNorm(el.textContent)]||0)>1));
  });
};
const tcChip=s=>`<span class="tcChip"><span class="tcGripS" title="dra · Ctrl = kopi">⠿</span><span class="tcName" contenteditable="true">${esc(s)}</span><button type="button" class="tcBtn" onclick="tcDel(this)" title="fjern">×</button></span>`;
// mainchapter = «NO tittel|NO undertittel|EN tittel|EN undertittel» – fire felt, engelsk valgfritt
const tcParts=s=>{const p=String(s||'').split('|').map(x=>x.trim());return [p[0]||'',p[1]||'',p[2]||'',p[3]||'']};
const tcJoin=p=>{const a=p.map(x=>String(x||'').trim());while(a.length&&!a[a.length-1])a.pop();return a.join('|')};
const tcVal=el=>el&&(el.tagName==='INPUT'||el.tagName==='TEXTAREA')?el.value:tcText(el); // felt-verdi / contenteditable-tekst
const tcField=(p,i,ph,rows)=>rows // undertittelen er flerlinjet (textarea), tittelen enlinjet (input)
  ?`<textarea class="tcInp" data-i="${i}" rows="${rows}" placeholder="${ph}" title="${ph}">${esc(p[i])}</textarea>`
  :`<input class="tcInp" type="text" data-i="${i}" placeholder="${ph}" title="${ph}" value="${esc(p[i])}">`;
const tcCardHTML=(main,subs)=>{const p=tcParts(main);
  return `<div class="tcMain tcCollapsed"><div class="tcHead"><span class="tcGripM" title="dra · Ctrl = kopi">⠿</span><div class="tcChapTitle">${esc(p[0])||'(uten tittel)'}</div><div class="tcFields">${tcField(p,0,'NO tittel')}${tcField(p,2,'EN title')}${tcField(p,1,'NO undertittel',3)}${tcField(p,3,'EN subtitle',3)}</div><button type="button" class="tcBtn tcAddSub" onclick="tcAddSub(this)" title="nytt underkapittel">+</button><button type="button" class="tcBtn tcFold" onclick="tcFoldMain(this)" title="brett sammen/ut">▸</button><button type="button" class="tcBtn" onclick="tcDel(this)" title="slett kapittel">×</button></div><div class="tcSubs">${(subs||[]).map(tcChip).join('')}</div></div>`};
const tcVarHTML=(book,vr)=>{ // én variant = ett <details>, sammenbrettet som standard
  const rows=tcChapRows.filter(r=>r.book===book&&r.variant===vr);const by={},order=[];
  rows.forEach(r=>{if(!(r.mainchapter in by)){by[r.mainchapter]=order.length;order.push({main:r.mainchapter,subs:tcSubs(r)})}else order[by[r.mainchapter]].subs.push(...tcSubs(r))});
  const m=(tcVers[book]||{})[vr]||{},t=[m.title_no,m.title_en].filter(Boolean).join(' / ');
  const span=(m.dtfrom||m.dtto)?`<small>· ${esc((m.dtfrom||'').slice(0,10))} → ${esc((m.dtto||'').slice(0,10))}</small>`:'';
  return `<details class="tcVar" data-variant="${esc(vr)}"><summary><b>${esc(vr)}</b>${t?` <small>· ${esc(t)}</small>`:''} <small class="tcCapCount">· ${order.length} kap</small></summary><div class="tcVarBody"><div class="tcVarBar"><a href="${esc(vrUrl(book,vr))}" target="_blank" title="åpne varianten i leseren">View ↗</a><button type="button" onclick="buildVr(this,'${q(book)}','${q(vr)}')" title="bygg varianten som md + pdf (GitHub Actions)">Create</button><button type="button" onclick="updateMusic(this,'${q(book)}','${q(vr)}')" title="opprett/oppdater Spotify-spillelista «… Radio» og shortlenka https://aigap.no/r…">♪ Update Music</button><button type="button" onclick="editVr('${q(book)}','${q(vr)}')" title="rediger varianten i skjemaet over">✎</button><button type="button" onclick="tcAddMain(this)" title="nytt hovedkapittel">+ kapittel</button><button type="button" onclick="tcDelVar(this)" title="slett varianten">× variant</button><span class="tcVarMsg"></span>${span}</div><div class="tcList">${order.map(o=>tcCardHTML(o.main,o.subs)).join('')}</div></div></details>`;
};
// Uplassert = ÉN «Uplassert»-hovedkapittel med de underkapitlene i boken som ennå ikke er plassert i en variant
const tcUpName=book=>{const c=tcTOC(book).find(x=>/uplassert|ubestemt/i.test(x.name));return c?c.name:'Uplassert og ubestemt'};
const tcUpPool=book=>{ // alle underkapitler i boken som ikke finnes i en variant
  const placed=new Set();
  tcChapRows.filter(r=>r.book===book&&r.variant!==TC_UNPLACED).forEach(r=>tcSubs(r).forEach(x=>placed.add(tcNorm(x))));
  const seen=new Set(),out=[];
  tcTOC(book).forEach(c=>c.subs.forEach(s=>{const k=tcNorm(s);if(!placed.has(k)&&!seen.has(k)){seen.add(k);out.push(s)}}));
  return out;
};
const tcUpListHTML=book=>`<div class="tcMain"><div class="tcHead"><span class="tcName tcChap">${esc(tcUpName(book))}</span></div><div class="tcSubs">${tcUpPool(book).map(tcChip).join('')}</div></div>`;
const tcUpVarHTML=book=>`<details class="tcVar tcUp" data-variant="${TC_UNPLACED}" data-unplaced="1"><summary><b>Uplassert</b> <small class="tcUpCount">· ${tcUpPool(book).length} fra boken</small> <button type="button" class="tcBtn" onclick="event.preventDefault();event.stopPropagation();tcLoad(true)" title="les bokens .md på nytt">↻</button></summary><div class="tcVarBody"><div class="tcList">${tcUpListHTML(book)}</div></div></details>`;
const tcRefreshUps=()=>{ // oppdater listen – den krymper etter hvert som noe plasseres i en variant
  tcBoardEl.querySelectorAll('.tcBook').forEach(bk=>{const book=bk.dataset.book,up=bk.querySelector('.tcVar[data-unplaced]');if(!up)return;
    const list=up.querySelector(':scope > .tcVarBody > .tcList');if(list)list.innerHTML=tcUpListHTML(book);
    const c=up.querySelector('.tcUpCount');if(c)c.textContent='· '+tcUpPool(book).length+' fra boken';
  });
};
const tcBookHTML=book=>{const vars=tcVarsOf(book); // bok = åpen som standard, slik at bok-variant-nivået vises
  return `<details class="tcBook" data-book="${esc(book)}" open><summary>📕 <b>${esc(book)}</b> <small>· ${vars.length} varianter</small></summary><div class="tcBookBar"><button type="button" onclick="updateMusic(this,'${q(book)}')" title="opprett/oppdater Spotify-spillelista «… Radio» og shortlenka https://aigap.no/r…">♪ Update Music</button><span class="tcBookMsg"></span></div>${vars.map(v=>tcVarHTML(book,v)).join('')}${tcUpVarHTML(book)}</details>`};
const tcRender=()=>{tcBoardEl.innerHTML=tcBooks.length?tcBooks.map(tcBookHTML).join(''):'<p>(ingen bøker med varianter)</p>';tcSort();tcMarkDups()};
const sameBook=(to,from)=>{const a=from.el.closest('.tcBook'),b=to.el.closest('.tcBook');return !!a&&!!b&&a.dataset.book===b.dataset.book};
const tcSort=()=>{ // under- og hovedkapitler dras; Ctrl (⌘) beholder en kopi i kilden
  tcBoardEl.querySelectorAll('.tcSubs').forEach(el=>{if(el._tc)return;el._tc=1;
    new Sortable(el,{group:{name:'tcSub',pull:true,put:(to,from)=>sameBook(to,from)&&!to.el.closest('.tcVar').dataset.unplaced},handle:'.tcGripS',animation:150,
    onStart:()=>{tcDragging=true},
    onEnd:evt=>{tcDragging=false;
      if(tcMods&&evt.from){const dup=evt.item.cloneNode(true);evt.from.insertBefore(dup,evt.from.children[evt.oldDraggableIndex]||null)}
      tcSave();
    }});});
  // hovedkapitler: opp/ned i en variant, eller til en annen variant i samme bok
  tcBoardEl.querySelectorAll('.tcVar:not([data-unplaced]) > .tcVarBody > .tcList').forEach(el=>{if(el._tcM)return;el._tcM=1;
    new Sortable(el,{group:{name:'tcMain',pull:true,put:(to,from)=>sameBook(to,from)},handle:'.tcGripM',animation:150,
    onStart:()=>{tcDragging=true},
    onEnd:evt=>{tcDragging=false;
      if(tcMods&&evt.from){ // cloneNode kopierer input-*attributter*, ikke redigerte verdier – kopier de levende verdiene
        const dup=evt.item.cloneNode(true),src=evt.item.querySelectorAll('.tcInp');
        dup.querySelectorAll('.tcInp').forEach((x,i)=>x.value=src[i].value);
        evt.from.insertBefore(dup,evt.from.children[evt.oldDraggableIndex]||null);
      }
      tcSave();
    }});});
};
window.tcFoldMain=btn=>{const m=btn.closest('.tcMain'),t=m.querySelector('.tcChapTitle'),inp=m.querySelector('.tcFields .tcInp[data-i="0"]');
  if(t)t.textContent=(inp?tcVal(inp):'')||'(uten tittel)';
  m.classList.toggle('tcCollapsed');btn.textContent=m.classList.contains('tcCollapsed')?'▸':'▾'};
window.tcAddMain=btn=>{btn.closest('.tcVarBody').querySelector('.tcList').insertAdjacentHTML('beforeend',tcCardHTML('Nytt kapittel|',[]));tcSort()};
window.tcAddSub=btn=>{btn.closest('.tcMain').querySelector('.tcSubs').insertAdjacentHTML('beforeend',tcChip('Nytt underkapittel'));tcSort()};
window.tcDel=btn=>{(btn.closest('.tcChip')||btn.closest('.tcMain')).remove();tcSave()};
window.tcDelVar=async btn=>{const vn=btn.closest('.tcVar'),book=vn.closest('.tcBook').dataset.book,variant=vn.dataset.variant;
  if(!confirm(`Slette varianten ${book}/${variant} – fjerner varianten og alle kapittelnøklene?`))return;
  const d=await db();
  await d.from('book_chapter').delete().eq('book',book).eq('variant',variant);
  await d.from('book_variant').delete().eq('book',book).eq('variant',variant);
  tcLoad()};
window.tcSave=async()=>{ // én rad per kapittel; Uplassert er avledet og lagres aldri
  if(tcDragging)return; // en blur-save midt i en dra-operasjon må ikke skrive om bordet
  if(!tcReady){tcMsg('vent – bordet lastes');return}
  const perBook=[];
  tcBoardEl.querySelectorAll('.tcBook').forEach(bk=>{const book=bk.dataset.book,rows=[];
    bk.querySelectorAll(':scope > .tcVar:not([data-unplaced])').forEach(vn=>{const variant=vn.dataset.variant;
      vn.querySelectorAll(':scope > .tcVarBody > .tcList > .tcMain').forEach((m,i)=>{
        const main=tcJoin([0,1,2,3].map(n=>tcVal(m.querySelector(`:scope > .tcHead > .tcFields > .tcInp[data-i="${n}"]`))));
        const subs=[...m.querySelectorAll(':scope > .tcSubs > .tcChip > .tcName')].map(s=>tcText(s).replace(/\s+/g,' ').trim()).filter(Boolean);
        rows.push({book,variant,mainchapter:main,subchapters:subs.join('|'),ord:i});
      });});
    perBook.push([book,rows]);
  });
  // samme bok+variant+tittel er samme primærnøkkel – avbryt før sletting så bordet ikke tømmes ved kollisjon
  const seen=new Set();
  for(const [book,rows] of perBook)for(const r of rows){const k=book+'\u0000'+r.variant+'\u0000'+r.mainchapter;
    if(seen.has(k)){alert('To hovedkapitler i «'+book+'/'+r.variant+'» har samme tittel – gi dem ulik tittel:\n'+(r.mainchapter||'(uten tittel)').replace(/\|/g,' | '));return}
    seen.add(k)};
  const d=await db();
  for(const [book,rows] of perBook){
    const del=await d.from('book_chapter').delete().eq('book',book);
    if(del.error){alert(del.error.message);return}
    if(rows.length){const{error}=await d.from('book_chapter').insert(rows);if(error){alert(error.message);return}}
  }
  tcChapRows=perBook.flatMap(([,rows])=>rows);
  tcBoardEl.querySelectorAll('.tcBook').forEach(bk=>{const book=bk.dataset.book;
    bk.querySelectorAll('.tcVar:not([data-unplaced])').forEach(vn=>{const n=vn.querySelectorAll(':scope > .tcVarBody > .tcList > .tcMain').length;const c=vn.querySelector('.tcCapCount');if(c)c.textContent='· '+n+' kap'});
  });
  tcRefreshUps(); // kilden fylles på igjen (den er avledet av boken, ikke av radene)
  tcSort();
  tcMarkDups();
  tcMsg('lagret '+new Date().toLocaleTimeString());
};
window.tcLoad=async fresh=>{
  tcReady=false;tcDragging=false;
  const btn=document.getElementById('tc_reload');if(btn)btn.disabled=true;
  tcBoardEl.innerHTML='<p class="soon">laster …</p>';
  try{
    const d=await db();
    const{data:vers,error:ev}=await d.from('book_variant').select('*').order('book',{ascending:true}).order('variant',{ascending:true});
    if(ev){tcBoardEl.innerHTML=`<p class="exp">${ev.message}</p>`;return}
    const{data:rows,error:er}=await d.from('book_chapter').select('*').order('book',{ascending:true}).order('ord',{ascending:true});
    if(er){tcBoardEl.innerHTML=`<p class="exp">${er.message}</p>`;return}
    const{data:bks}=await d.from('book_versions').select('book'); // alle bøker systemet kjenner – alle får en Uplassert
    tcVers={};(vers||[]).forEach(v=>{(tcVers[v.book]=tcVers[v.book]||{})[v.variant]=v});
    tcChapRows=rows||[];
    tcBooks=[...new Set([...(bks||[]).map(b=>b.book),...(vers||[]).map(v=>v.book),...tcChapRows.map(r=>r.book)].filter(Boolean))].sort((a,b)=>String(a).localeCompare(String(b)));
    // alltid fersk kapittelliste fra bokens .md (fanger endringer; «↻» og «Reload» gjør det samme)
    tcChapters={};
    await Promise.all(tcBooks.map(async b=>{tcChapters[b]=await tcBookChapters(b)}));
    tcRender();
    tcMsg(tcChapRows.length+' kapitler · Ctrl-dra = kopi');
    tcReady=true;
  }finally{if(btn)btn.disabled=false}
};
tcBoardEl.addEventListener('blur',e=>{if(e.target.classList&&(e.target.classList.contains('tcName')||e.target.classList.contains('tcInp')))tcSave()},true);
tcLoad();

// === book?media (music link m(id), soundbook v(id), 3d x(id)) – redir rows, group Music ===
// m(id) = sort 5.5xx (music), v(id) = sort 5.699 (soundbook), x(id) = sort 5.7099 (3D).
// Edits update only the changed column on that one row; creates insert only a missing id.
const bmEl=document.getElementById('bmBoard');
const bmMsgEl=document.getElementById('bmMsg');
const BM_M=5.55,BM_V=5.699,BM_X=5.7099;
let bmData=[],bmFiles={},bmFilesTried=false,bmMd=null;
const bmSay=(h,bad)=>{if(!bmMsgEl)return;bmMsgEl.innerHTML=h;bmMsgEl.className=bad?'exp':'tcVarMsg'};
const bmStem=id=>{const m=/^([mvx])([A-Za-z0-9][A-Za-z0-9_]*)$/.exec(String(id||''));return m?m[2].replace(/_+$/,''):''};
const bmEntries=()=>{const map=new Map();
  for(const r of bmData){const stem=bmStem(r.id);if(!stem)continue;let e=map.get(stem);if(!e){e={id:stem,music:[],soundbook:[],x:[]};map.set(stem,e)}
    (r.id[0]==='m'?e.music:r.id[0]==='v'?e.soundbook:e.x).push(r)}
  const key=e=>{const b=e.music.find(r=>r.id==='m'+e.id)||e.music[0];return b&&b.sort!=null?+b.sort:999};
  return [...map.values()].sort((a,b)=>key(a)-key(b)||a.id.localeCompare(b.id))};
const bmUrlParts=u=>{const s=String(u||''),g=n=>{const m=new RegExp('[?&]'+n+'=([^&#]*)').exec(s);if(!m)return '';try{return decodeURIComponent(m[1].replace(/\+/g,' '))}catch(e){return m[1]}};return{lvl:g('level'),ps:g('playerpos')}};
const bmXUrl=(u,lvl,ps)=>{const base=String(u||'').split('?')[0]||'/b/LifeDemandedDeath/Wasm/index_inframe.html';return `${base}?level=${encodeURIComponent(lvl)}&playerpos=${encodeURIComponent(ps)}`};
let bmSort={key:'',dir:1};
const bmCols=[{k:'id',t:'id',c:'bmIdCol'},{k:'music',t:'♪ music link m(id)'},{k:'soundbook',t:'📼 soundbook v(id)'},{k:'x',t:'※ 3d x(id)'},{k:'lvl',t:'LVL',c:'bmLvlCol'},{k:'ps',t:'PS',c:'bmPsCol'}];
const bmSortVal=(e,k)=>{
  if(k==='id')return e.id.toLowerCase();
  if(k==='music'){const b=e.music.find(r=>r.id==='m'+e.id)||e.music[0];return b?String(b.desc||b.url||'').toLowerCase():null}
  if(k==='soundbook'){const r=e.soundbook[0];if(r)return String(r.desc||r.url||'').toLowerCase();const f=bmFiles[e.id];return f?f.toLowerCase():null}
  if(k==='x'){const r=e.x[0];return r?String(r.desc||r.url||'').toLowerCase():null}
  if(k==='lvl'||k==='ps'){const r=e.x[0];if(!r)return null;return bmUrlParts(r.url)[k].toLowerCase()||null}
  return '';
};
const bmSorted=()=>{const es=bmEntries();if(!bmSort.key)return es;const k=bmSort.key,dir=bmSort.dir;
  return es.slice().sort((a,b)=>{const x=bmSortVal(a,k),y=bmSortVal(b,k);if(x==null||y==null){if(x==null&&y==null)return a.id.localeCompare(b.id);return x==null?1:-1}return String(x).localeCompare(String(y),'nb',{numeric:true})*dir||a.id.localeCompare(b.id)*dir})};
const bmHead=()=>'<tr>'+bmCols.map(c=>{const on=bmSort.key===c.k;return `<th class="bmSortable${on?' bmOn':''}${c.c?' '+c.c:''}" onclick="bmSortBy('${c.k}')" title="sorter etter ${esc(c.t)}">${c.t}${on?(bmSort.dir>0?' ▲':' ▼'):' ⇅'}</th>`}).join('')+'</tr>';
window.bmSortBy=k=>{if(bmSort.key===k)bmSort.dir=-bmSort.dir;else{bmSort.key=k;bmSort.dir=1}bmRender()};
const bmItem=r=>`<div class="bmItem" data-id="${esc(r.id)}"><div class="bmTop"><span class="bmTag" title="public.redir id">${esc(r.id)}</span><a class="bmOpen" href="${esc(r.url)||'#'}" target="_blank" rel="noopener" title="åpne lenken">↗</a><input class="bmInp bmD" data-f="desc" value="${esc(r.desc)}" placeholder="beskrivelse" title="desc – lagres i public.redir" spellcheck="false"></div><div class="bmBottom"><input class="bmInp bmU" data-f="url" value="${esc(r.url)}" placeholder="url" title="url – lagres i public.redir" spellcheck="false"><input class="bmInp bmS" data-f="sort" type="number" step="0.0001" value="${r.sort??''}" title="sort i public.redir"></div></div>`;
const bmAdd=(kind,stem,label)=>`<div class="bmMissing"><button type="button" class="bmAdd" onclick="bmCreate('${kind}','${stem}',this)" title="legg inn manglende public.redir-rad ${kind}${stem} (rører ingen eksisterende rader)">＋ ${label}</button></div>`;
const bmXCell=(r,f)=>`<div class="bmXCell" data-id="${esc(r.id)}"><input class="bmInp bmXp" data-f="${f}" value="${esc(bmUrlParts(r.url)[f])}" placeholder="${f==='lvl'?'LVL_…':'PS_…'}" title="${f==='lvl'?'level – bygger url ?level=LVL_…&playerpos=PS_…':'playerpos – bygger url ?level=LVL_…&playerpos=PS_…'}" spellcheck="false"></div>`;
const bmRender=()=>{if(!bmEl)return;
  const es=bmSorted();
  bmEl.innerHTML=es.length?`<table class="bmTable">${bmHead()}`+es.map(e=>{
    const m=e.music.slice().sort((a,b)=>(a.id==='m'+e.id?-1:b.id==='m'+e.id?1:0)||a.id.localeCompare(b.id));
    const v=e.soundbook.slice().sort((a,b)=>a.id.localeCompare(b.id));
    const x=e.x.slice().sort((a,b)=>a.id.localeCompare(b.id));
    const file=bmFiles[e.id];
    const xp=x.length?x.map(r=>bmXCell(r,'lvl')).join(''):'<span class="bmNone">–</span>';
    const xs=x.length?x.map(r=>bmXCell(r,'ps')).join(''):'<span class="bmNone">–</span>';
    return `<tr><td class="bmId">${esc(e.id)}</td><td>${m.map(bmItem).join('')||bmAdd('m',e.id,'m('+esc(e.id)+')')}</td><td>${v.map(bmItem).join('')}${file&&!v.length?`<div class="bmMissing"><span class="bmFile">📼 i/${esc(file)}</span>${bmAdd('v',e.id,'v('+esc(e.id)+')')}</div>`:''}${!v.length&&!file?'<span class="bmNone">–</span>':''}</td><td>${x.map(bmItem).join('')||bmAdd('x',e.id,'x('+esc(e.id)+')')}</td><td>${xp}</td><td>${xs}</td></tr>`}).join('')+'</table>':'<p>(ingen medierader i public.redir)</p>';
};
const bmCount=()=>{const es=bmEntries();let m=0,v=0,x=0,missM=0,missX=0,missV=0;
  es.forEach(e=>{m+=e.music.length;v+=e.soundbook.length;x+=e.x.length;if(!e.music.length)missM++;if(!e.x.length)missX++;if(!e.soundbook.length&&bmFiles[e.id])missV++});
  const miss=[];if(missM)miss.push(missM+' m(id)');if(missV)miss.push(missV+' v(id)');if(missX)miss.push(missX+' x(id)');
  bmSay(`${es.length} id · ${m} m-lenker · ${v} soundbook · ${x} 3D`+(miss.length?` · <b>mangler:</b> ${miss.join(', ')}`:' · alt komplett')+(bmFilesTried?'':' · <span class="soon">henter lydfiler …</span>'))};
const bmSoundFiles=async d=>{ // v*(m4a|mp4|…) files in i/ (best effort, same filtering as i/vlink.py)
  try{
    const{data:cfg}=await d.from('cfg').select('val').eq('id','ghtoken').maybeSingle();
    const tok=cfg&&String(cfg.val||'').trim();
    const h={Accept:'application/vnd.github+json'};if(tok)h.Authorization='Bearer '+tok;
    const r=await fetch('https://api.github.com/repos/gormb/www.aigap.no/contents/i?ref=main',{headers:h});
    if(!r.ok)return {};
    const list=await r.json();if(!Array.isArray(list))return {};
    const pri={mp4:0,m4v:1,mov:2,webm:3,mkv:4,avi:5,m4a:6,mp3:7,aac:8,wav:9,flac:10,ogg:11,oga:12,opus:13},out={};
    for(const f of list){const m=/^v([A-Za-z0-9]+)\.(mp4|m4v|mov|webm|mkv|avi|m4a|mp3|aac|wav|flac|ogg|oga|opus)$/i.exec(f.name||'');if(!m)continue;
      const stem=m[1].toLowerCase(),ext=m[2].toLowerCase();if(!(stem in out)||pri[ext]<out[stem].pri)out[stem]={file:f.name,pri:pri[ext]}}
    return Object.fromEntries(Object.entries(out).map(([k,v])=>[k,v.file]));
  }catch(e){return {}}
};
const bmLoadFiles=async()=>{if(bmFilesTried)return;bmFilesTried=true;bmFiles=await bmSoundFiles(await db());bmRender();bmCount()};
window.bmLoad=async fresh=>{
  if(!bmEl)return;
  const btn=document.getElementById('bm_reload');if(btn)btn.disabled=true;
  if(fresh){bmFilesTried=false;bmFiles={}}
  bmSay('laster …');
  try{
    const d=await db();
    const{data,error}=await d.from('redir').select('id,url,desc,"group",sort,present,qr').eq('group','Music').gte('sort',5.5).lt('sort',5.8).order('sort',{ascending:true}).order('id',{ascending:true});
    if(error)throw error;
    bmData=data||[];
    bmRender();bmCount();
    const sec=document.getElementById('bmSec');
    if(!sec||sec.open)bmLoadFiles();
  }catch(e){bmEl.innerHTML=`<p class="exp">${esc(e.message||e)}</p>`;bmSay('feil',1)}
  finally{if(btn)btn.disabled=false}
};
const bmSecEl=document.getElementById('bmSec');
if(bmSecEl)bmSecEl.addEventListener('toggle',()=>{if(bmSecEl.open&&!bmFilesTried)bmLoadFiles()});
const bmSubchapter=async stem=>{ // same desc as i/vlink.py: nearest ### heading in m.md before aigap.no/m<stem>
  try{
    if(bmMd==null){const r=await fetch('../../m.md',{cache:'no-store'});bmMd=r.ok?await r.text():''}
    if(!bmMd)return '';
    const mid=('m'+stem).replace(/[.*+?^${}()|[\]\\]/g,'\\$&'),pat=new RegExp('aigap\\.no/'+mid+'(?![A-Za-z0-9])','i');
    let sub='';for(const line of bmMd.split(/\r?\n/)){const l=line.trim();if(l.startsWith('### '))sub=l.slice(4).trim();else if(pat.test(l))return sub}
  }catch(e){}
  return '';
};
window.bmCreate=async(kind,stem,btn)=>{
  if(btn)btn.disabled=true;
  try{
    const d=await db(),id=kind+stem;
    const{data:ex,error:qe}=await d.from('redir').select('id').eq('id',id).maybeSingle();
    if(qe)throw qe;
    if(ex)throw new Error(id+' finnes allerede i public.redir – ingenting ble endret');
    const e=bmEntries().find(x=>x.id===stem)||{music:[],soundbook:[],x:[]};let row;
    if(kind==='m')row={id,url:'',desc:(e.soundbook[0]&&e.soundbook[0].desc)||(e.x[0]&&e.x[0].desc)||stem,group:'Music',sort:BM_M,present:'qr',qr:null};
    else if(kind==='x')row={id,url:`/b/LifeDemandedDeath/Wasm/index_inframe.html?level=LVL_blank&playerpos=PS_${stem}`,desc:`wasm i LVL_blank med PS_${stem}`,group:'Music',sort:BM_X,present:'img',qr:null};
    else if(kind==='v'){const file=bmFiles[stem];if(!file)throw new Error('finner ingen lydfil i/ for '+id);
      const desc=(await bmSubchapter(stem))||((e.music[0]&&e.music[0].desc||'').split(';')[0].trim())||stem;
      row={id,url:'https://aigap.no/i/'+file,desc,group:'Music',sort:BM_V,qr:'21M5tu',present:'qr'};}
    else throw new Error('ukjent medietype: '+kind);
    const{error}=await d.from('redir').insert(row);
    if(error)throw error;
    await bmLoad();
    bmSay(`opprettet <b>${esc(row.id)}</b> i public.redir`);
    if(kind==='m'){const inp=bmEl.querySelector(`.bmItem[data-id="${id}"] .bmU`);if(inp){inp.focus();inp.select()}}
  }catch(err){bmSay(esc(err.message||err),1);if(btn)btn.disabled=false}
};
if(bmEl)bmEl.addEventListener('change',async ev=>{
  const inp=ev.target&&ev.target.closest&&ev.target.closest('.bmInp');if(!inp)return;
  const host=inp.closest('[data-id]'),id=host&&host.dataset.id,f=inp.dataset.f;if(!id||!f)return;
  const row=bmData.find(r=>r.id===id);if(!row)return;
  const xp=f==='lvl'||f==='ps',oldInput=inp.value;
  let v=inp.value,col=f,old=row[f];
  if(f==='sort'){v=v.trim();if(v===''||isNaN(+v)){bmSay('sort må være et tall',1);inp.value=row.sort??'';return}v=+v}
  else v=v.trim();
  if(xp){ // LVL/PS build the x-row url: …/index_inframe.html?level=LVL_…&playerpos=PS_…
    if(!v){bmSay(f.toUpperCase()+' kan ikke være tom',1);inp.value=old??'';return}
    const p=bmUrlParts(row.url),lvl=f==='lvl'?v:p.lvl,ps=f==='ps'?v:p.ps;
    if(!lvl||!ps){bmSay('url mangler level/playerpos – rediger url-kolonnen direkte først',1);inp.value=old??'';return}
    v=bmXUrl(row.url,lvl,ps);col='url';old=row.url;
  }
  if(old===v)return;
  try{
    const{error}=await(await db()).from('redir').update({[col]:v}).eq('id',id);
    if(error)throw error;
    row[col]=v;
    if(col==='url'){const a=host.querySelector('.bmOpen');if(a)a.href=v||'#'}
    if(id[0]==='x'&&(col==='url'||xp))bmRender(); // sync the url field and the LVL/PS fields both ways
    bmSay(`lagret <b>${esc(id)}</b> · ${esc(xp?f:col)}`);
  }catch(err){inp.value=oldInput;bmSay(`${esc(id)} (${esc(f)}): ${esc(err.message||err)}`,1)}
});
if(bmEl)bmEl.addEventListener('keydown',ev=>{if(ev.key==='Enter'&&ev.target&&ev.target.classList&&ev.target.classList.contains('bmInp')){ev.preventDefault();ev.target.blur()}});
bmLoad();
