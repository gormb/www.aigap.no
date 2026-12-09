// adm; musikk / Spotify - se music.html.
// Alt går mot Supabase (db.js → SUPABASE, same publike site-nøkkel som resten av adm).
let _db;
const db=()=>_db||(_db=import('https://cdn.jsdelivr.net/npm/@supabase/supabase-js/+esm').then(m=>m.createClient(SUPABASE.url,SUPABASE.publishableKey))); // single client (avoid "Multiple GoTrueClient instances")
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const q=s=>String(s??'').replace(/\\/g,'\\\\').replace(/'/g,"\\'");
const msg=(el,t,bad)=>{const e=document.getElementById(el);if(e){e.textContent=t;e.className=bad?'exp':'ok'}};
const RADIO='Radio';

// == cfg (id/val) ==================================================
const cfgGet=async id=>{const{data}=await(await db()).from('cfg').select('val').eq('id',id).maybeSingle();return (data&&data.val)||''};
const cfgSet=async(id,val)=>{const{error}=await(await db()).from('cfg').upsert({id,val:String(val??'')});if(error)throw new Error('cfg: '+error.message)};

// == 1. Spotify-app / nøkler / token ==============================
const defScopes='streaming user-read-email user-read-private user-read-playback-state user-modify-playback-state playlist-modify-public playlist-modify-private';
const TOKEN='https://accounts.spotify.com/api/token';
window.loadS=async(force)=>{
  const[id,secret,redir,scopes,tok,ttl]=await Promise.all(['spotify_client_id','spotify_client_secret','spotify_redirect','spotify_scopes','spotify','spotify_ttl'].map(cfgGet));
  s_id.value=id; s_secret.value=secret;
  s_redir.value=redir||(location.origin+'/b/_adm/music.html');
  suredirTxt.textContent=s_redir.value;
  s_scopes.value=scopes||defScopes;
  s_tok.value=tok; s_ttl.value=ttl?('til '+ttl.slice(0,16).replace('T',' ')):'';
  if(force)msg('sMsg','lastet');
};
window.saveS=async e=>{e.preventDefault();
  try{
    await cfgSet('spotify_client_id',s_id.value.trim());
    await cfgSet('spotify_client_secret',s_secret.value.trim());
    await cfgSet('spotify_redirect',s_redir.value.trim());
    await cfgSet('spotify_scopes',s_scopes.value.trim());
    if(s_tok.value.trim())await cfgSet('spotify',s_tok.value.trim());
    msg('sMsg','lagret');suredirTxt.textContent=s_redir.value.trim();
  }catch(err){msg('sMsg',err.message,1)}};
window.fetchToken=async btn=>{btn.disabled=true;msg('sMsg','henter …');
  try{
    const id=s_id.value.trim()||await cfgGet('spotify_client_id'),secret=s_secret.value.trim()||await cfgGet('spotify_client_secret');
    if(!id||!secret)throw new Error('mangler client id/secret');
    const r=await fetch(TOKEN,{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded','Authorization':'Basic '+btoa(id+':'+secret)},body:'grant_type=client_credentials'});
    const j=await r.json().catch(()=>({}));
    if(!r.ok)throw new Error((j.error_description||j.error||r.status)+'');
    const until=new Date(Date.now()+(j.expires_in||3600)*1000).toISOString();
    await cfgSet('spotify',j.access_token);await cfgSet('spotify_ttl',until);
    s_tok.value=j.access_token;s_ttl.value='til '+until.slice(0,16).replace('T',' ');
    msg('sMsg',`token hentet (gyldig ${Math.round((j.expires_in||3600)/60)} min)`);
  }catch(err){msg('sMsg',err.message,1)}
  finally{btn.disabled=false}};
window.testToken=async btn=>{btn.disabled=true;msg('sMsg','tester …');
  try{
    const tok=(s_tok.value.trim()||await cfgGet('spotify')).replace(/^Bearer\s+/i,'');
    if(!tok)throw new Error('mangler token');
    const r=await fetch('https://api.spotify.com/v1/search?type=track&limit=1&q=aigap',{headers:{Authorization:'Bearer '+tok}});
    const j=await r.json().catch(()=>({}));
    if(!r.ok)throw new Error((j.error&&j.error.message)||r.status);
    msg('sMsg','OK - '+(j.tracks&&j.tracks.items&&j.tracks.items[0]?('“'+j.tracks.items[0].name+'”'):'svar mottatt'));
  }catch(err){msg('sMsg','feil: '+err.message,1)}
  finally{btn.disabled=false}};

// == 2. Radioer (redir group=Radio, id r…) ========================
let RROWS=[];
const radBookKey=b=>'r'+String(b||'').split(/(?=[A-Z])/).map(w=>w[0]||'').join('').toLowerCase(); // LifeDemandedDeath→rldd
const radVarKey=v=>'r'+String(v||'').toLowerCase();                                              // LddInnovKi→rlddinnovki
window.mkKey=()=>{const v=r_from.value.trim();if(!v)return;
  r_id.value=v.includes('/')?radVarKey(v.split('/').pop().trim()):radBookKey(v)};
window.loadR=async()=>{const{data,error}=await(await db()).from('redir').select('*')
    .or(`"group".eq.${RADIO},id.like.r*`).order('sort',{ascending:true}).order('id',{ascending:true});
  if(error){document.getElementById('gridR').innerHTML=`<p class="exp">${error.message}</p>`;return}
  RROWS=(data||[]).filter(r=>r.group===RADIO||/^r/.test(r.id));drawR()};
window.drawR=()=>{const k=rQ.value.trim().toLowerCase();
  const rows=RROWS.filter(r=>!k||[r.id,r.desc,r.url].some(v=>String(v??'').toLowerCase().includes(k)));
  document.getElementById('gridR').innerHTML=rows.length?`<table><tr><th>id</th><th>tittel</th><th>spotify</th><th>sort</th><th>present</th><th></th></tr>`+
    rows.map(r=>`<tr><td>${esc(r.id)}</td><td>${esc(r.desc)}</td>
      <td>${r.url?`<a href="${esc(r.url)}" target="_blank">${esc(r.url)}</a>`:'-'}</td>
      <td>${r.sort??'-'}</td><td>${esc(r.present)||'-'}</td>
      <td>${r.id?`<a href="https://aigap.no/${esc(r.id)}" target="_blank" title="shortlenke">↗</a> `:''}<button onclick="editR('${q(r.id)}')">✎</button> <button onclick="delR('${q(r.id)}')">×</button></td></tr>`).join('')+'</table>'
    :'<p>(ingen radioer)</p>'};
window.resetR=()=>{fR.reset()};
window.editR=async id=>{const{data}=await(await db()).from('redir').select('*').eq('id',id).single();
  if(data){r_id.value=data.id;r_url.value=data.url||'';r_desc.value=data.desc||'';r_sort.value=data.sort??'';r_present.value=data.present||''}};
window.delR=async id=>{if(confirm('Slett radioen '+id+'?')){const{error}=await(await db()).from('redir').delete().eq('id',id);
  if(error)return msg('rMsg',error.message,1);msg('rMsg','slettet '+id);loadR()}};
window.saveR=async e=>{e.preventDefault();
  const id=r_id.value.trim();if(!id)return msg('rMsg','mangler id',1);
  const row={id,url:r_url.value.trim(),desc:r_desc.value.trim(),group:RADIO
    ,sort:r_sort.value===''?null:+r_sort.value,present:r_present.value.trim()};
  const{error}=await(await db()).from('redir').upsert(row);
  if(error)return msg('rMsg',error.message,1);
  msg('rMsg','lagret '+id+' → https://aigap.no/'+id);loadR()};

// == 3. Sanger (music) – bare oversikt ============================
const loadM=async()=>{const el=document.getElementById('gridM');
  const[mu,ro]=await Promise.all([
    (await db()).from('music').select('*',{count:'exact',head:true}),
    (await db()).from('redir').select('*',{count:'exact',head:true}).or('"group".eq.Music,id.like.m*')]);
  const books=await(await db()).from('music_vw').select('book');const byBook={};
  (books.data||[]).forEach(r=>byBook[r.book||'(uten bok)']=(byBook[r.book||'(uten bok)']||0)+1);
  el.innerHTML=`<p><b>${mu.count??'?'}</b> sanger i <code>music</code> · <b>${ro.count??'?'}</b> rader i <code>redir</code> (Music/m…) · <a href="../_r/music.html">rediger ✎</a></p>`+
    (Object.keys(byBook).length?`<table><tr><th>bok</th><th>sanger</th></tr>`+Object.entries(byBook).map(([b,n])=>`<tr><td>${esc(b)}</td><td>${n}</td></tr>`).join('')+'</table>':'')};

// == 4. Leser-innlogging (PKCE) ===================================
const b64u=b=>btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
const sha=async s=>b64u(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(s)));
window.login=async()=>{msg('uMsg','');
  try{
    const id=s_id.value.trim()||await cfgGet('spotify_client_id'),redir=s_redir.value.trim()||await cfgGet('spotify_redirect')
      ,scopes=s_scopes.value.trim()||await cfgGet('spotify_scopes')||defScopes;
    if(!id)throw new Error('mangler client id');
    const verifier=b64u(crypto.getRandomValues(new Uint8Array(48))),challenge=await sha(verifier);
    sessionStorage.setItem('sp.v',verifier);
    location.href='https://accounts.spotify.com/authorize?'+new URLSearchParams({client_id:id,response_type:'code',redirect_uri:redir,scope:scopes,code_challenge_method:'S256',code_challenge:challenge,state:'aigap'});
  }catch(err){msg('uMsg',err.message,1)}};
const showUser=()=>{try{const u=JSON.parse(localStorage.getItem('sp.user')||'null');
  uWho.textContent=u?`innlogget som ${u.display_name||u.id}`:'ikke innlogget'}catch(e){uWho.textContent='ikke innlogget'}};
const handleRedirect=async()=>{const p=new URLSearchParams(location.search);const code=p.get('code'),err=p.get('error');
  if(err)return msg('uMsg','Spotify: '+err,1);if(!code)return;
  const v=sessionStorage.getItem('sp.v');
  try{
    const id=s_id.value.trim()||await cfgGet('spotify_client_id'),redir=s_redir.value.trim()||await cfgGet('spotify_redirect');
    const r=await fetch(TOKEN,{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},
      body:new URLSearchParams({grant_type:'authorization_code',code,redirect_uri:redir,client_id:id,code_verifier:v||''})});
    const j=await r.json().catch(()=>({}));
    if(!r.ok)throw new Error(j.error_description||j.error||r.status);
    localStorage.setItem('sp.tok',j.access_token);if(j.refresh_token)localStorage.setItem('sp.ref',j.refresh_token);
    const me=await fetch('https://api.spotify.com/v1/me',{headers:{Authorization:'Bearer '+j.access_token}}).then(x=>x.ok?x.json():null);
    if(me)localStorage.setItem('sp.user',JSON.stringify(me));
    history.replaceState(null,'',location.pathname);showUser();msg('uMsg','innlogget ✓');
  }catch(e){msg('uMsg','innlogging feilet: '+e.message,1)}};
window.logout=()=>{['sp.tok','sp.ref','sp.user'].forEach(k=>localStorage.removeItem(k));showUser();msg('uMsg','utlogget')};
window.saveUserToCfg=async()=>{
  try{
    await cfgSet('spotify_user_token',localStorage.getItem('sp.tok')||'');
    await cfgSet('spotify_refresh_token',localStorage.getItem('sp.ref')||'');
    await cfgSet('spotify_user',localStorage.getItem('sp.user')||'');
    msg('uMsg','lagret til cfg');
  }catch(e){msg('uMsg',e.message,1)}};

// == 5. basm (UE5.9 WASM) – config ================================
window.buildBasm=async btn=>{btn.disabled=true;msg('bMsg','bygger …');
  try{
    const radios=RROWS.filter(r=>r.id&&r.url).map(r=>({id:r.id,title:r.desc||r.id,url:r.url}));
    const cfg={generated:new Date().toISOString(),supabase:{url:SUPABASE.url,publishableKey:SUPABASE.publishableKey}
      ,defaultR:'rldd',radios};
    const txt=JSON.stringify(cfg,null,2);
    b_out.value=txt;
    await cfgSet('spotify_music',txt);
    msg('bMsg',`${radios.length} radioer · lagret i cfg id=spotify_music`);
  }catch(e){msg('bMsg',e.message,1)}
  finally{btn.disabled=false}};
window.downloadBasm=()=>{if(!b_out.value)return msg('bMsg','bygg først',1);
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([b_out.value],{type:'application/json'}));a.download='spotify-music.json';a.click();URL.revokeObjectURL(a.href)};

// == boot =========================================================
(async()=>{
  await loadS();await loadR();loadM();showUser();
  if(new URLSearchParams(location.search).has('code'))await handleRedirect();
})();
