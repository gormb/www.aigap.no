const req=async(u,o={})=>{
    try{const r=await fetch(u,o);return r.ok?await r.json():null;}catch(e){return null;}
};
const qs=(o={})=>Object.entries(o).filter(([,v])=>v!=null&&v!=='').map(([k,v])=>k+'='+encodeURIComponent(v)).join('&');
const NO_CRED=(()=>{const u=navigator.userAgent||'';return /iPhone|iPad|iPod|Firefox|FxiOS/.test(u)||(/Safari/i.test(u)&&!/Chrome|Chromium|CriOS|Edg|OPR|Android/i.test(u));})(); // no COEP/iframe credentialless
// Links to the public site's own files (aigap.no/i/..., aigap.no/b/...) are loaded from this origin instead,
// so they also work when the reader is opened on a LAN host such as https://192.168.0.7 under COEP: require-corp.
const ownUrl=u=>{ try{ const x=new URL(u,location.href); if(/^(?:www\.)?aigap\.no$/i.test(x.hostname)) return x.pathname+x.search+x.hash; }catch(e){} return u; };

// The game page (index_inframe.html) runs in an iframe: its error card is inside that small frame and its
// console/error bridge posts {lddLog:1, level, text} to the parent. Mirror fatal errors above the reader so a
// crash, a failed load (404 "file not found"), or a bad experience URL is readable instead of silent.
const xpErrors={
    el:null,timer:null,shownFor:'',dismissed:''
    ,ensure(){
        if(this.el)return this.el;
        const d=document.createElement('div');d.id='_xpError';d.hidden=true;d.setAttribute('role','alert');
        d.innerHTML='<div class="_xpErrHead"><strong id="_xpErrTitle">Experience error</strong><button type="button" id="_xpErrClose" aria-label="Close">\u2715</button></div>'
            +'<pre id="_xpErrText"></pre>'
            +'<div class="_xpErrBtns"><button type="button" id="_xpErrReload">\u21BB Reload experience</button></div>';
        document.body.appendChild(d);
        d.querySelector('#_xpErrClose').addEventListener('click',()=>xpErrors.dismiss());
        d.querySelector('#_xpErrReload').addEventListener('click',()=>{
            const f=document.getElementById('_xpPlayer');xpErrors.reset();
            if(f){delete f.dataset.loading;f.style.visibility='';try{f.contentWindow.location.reload();}catch(e){f.src=f.src;}}
        });
        return this.el=d;
    }
    ,show(title,text,sig){
        if(sig&&this.dismissed===sig)return;
        const d=this.ensure();
        this.shownFor=sig||'';
        d.querySelector('#_xpErrTitle').textContent=title||'Experience error';
        d.querySelector('#_xpErrText').textContent=text||'';
        d.hidden=false;
    }
    ,hide(){if(this.el)this.el.hidden=true;}
    ,dismiss(){this.dismissed=this.shownFor||'';this.hide();}
    ,reset(){this.dismissed='';this.shownFor='';this.hide();}
    ,fromDoc(f){ // the visible error inside the iframe, or an error/404 page where the game should be
        let d=null;try{d=f.contentDocument;}catch(e){d=null;}
        if(!d)return f.dataset.loading==='1'?null:{title:'Experience could not be loaded',text:'The experience page could not be read (missing, blocked, or returned an error).\n\n'+(f.src||'')};
        try{
            if(!d.documentElement)return f.dataset.loading==='1'?null:{title:'Experience could not be loaded',text:'The experience page returned no document.\n\n'+(f.src||'')};
            const err=d.getElementById('error');
            if(err&&(err.style.display==='block'||(err.hidden===false&&err.style.display!=='none'))){
                const det=d.getElementById('error-details');if(det)det.open=true; // let the frame's own card show it too
                const t=((d.getElementById('error-title')||{}).textContent||'').trim();
                const x=((d.getElementById('error-text')||{}).textContent||'').trim();
                return {title:t||'The experience stopped',text:x};
            }
            if(!d.getElementById('canvas')){
                const title=(d.title||'').trim(),body=((d.body&&d.body.innerText)||'').trim().slice(0,1200);
                if(!title&&!body)return null; // blank/about:blank while loading
                if(/(?:404|file not found|not found|page not found|error)/i.test(title+' '+body)||f.dataset.loading!=='1')
                    return {title:'Experience could not be loaded',text:'The experience page returned an error instead of the game (file not found or server error).\n\n'+(f.src||'')+(body?'\n\n'+body.slice(0,800):'')};
            }
            return null;
        }catch(e){return null;}
    }
    ,inspect(f){
        if(!f||!f.isConnected||f.dataset.kind!=='experience'){if(f&&f._xpTimer){clearInterval(f._xpTimer);f._xpTimer=null;}return;}
        const e=this.fromDoc(f);
        if(e)this.show(e.title,e.text,(f.dataset.u||'')+'|'+e.title+'|'+e.text);
    }
    ,watch(f){
        if(f._xpTimer)clearInterval(f._xpTimer);
        f._xpTimer=setInterval(()=>this.inspect(f),400);
    }
};
window.addEventListener('message',ev=>{
    const d=ev.data;if(!d||d.lddLog!==1)return;
    const f=document.getElementById('_xpPlayer');if(!f||ev.source!==f.contentWindow)return;
    const text=String(d.text==null?'':d.text);
    if(d.level==='error'||/(?:^|\n)\s*(?:UE_RUN ERROR|PAGE CRASH|PAGE UNSUPPORTED|PAGE ERROR)\b|not cross-origin isolated|Fatal error:/i.test(text)){
        const card=xpErrors.fromDoc(f);
        if(card)xpErrors.show(card.title,card.text,(f.dataset.u||'')+'|'+card.title+'|'+card.text);
        else xpErrors.show('Experience error',text.slice(0,4000),(f.dataset.u||'')+'|'+text.slice(0,4000));
    }
});

const sp={
    tok:''
    ,id:''
    ,secret:''
    ,url:'https://api.spotify.com/v1'
    ,Re:/^https:\/\/(?:gormb\.github\.io\/_\/?\?m|aigap\.no\/m)(?!.*qr$)\S*/i
    ,Key:u=>{
        if(!u)return '';
        try{
            const p=new URL(u);
            if(/^https:\/\/gormb\.github\.io\//.test(u))return p.search.slice(1);
            if(/^https:\/\/aigap\.no\//.test(u))return p.pathname.replace(/^\//,'');
        }catch(e){}
        return '';
    }
    ,Api:(p,o={})=>req(sp.url+p,{...o,headers:{Authorization:'Bearer '+sp.tok,Accept:'application/json',...(o.headers||{})}})
    ,Auth:async()=>null
    ,Search:async(q,lim=10)=>sp.Api('/search?type=track&limit='+lim+'&q='+encodeURIComponent(q))
    ,Track:async id=>sp.Api('/tracks/'+encodeURIComponent(id))
    ,Album:async id=>sp.Api('/albums/'+encodeURIComponent(id))
    ,Playlist:async id=>sp.Api('/playlists/'+encodeURIComponent(id))
    ,Embed:u=>String(u).replace('open.spotify.com/','open.spotify.com/embed/')
    ,OEmbed:async u=>req('https://open.spotify.com/oembed?url='+encodeURIComponent(u))
    ,Play:async u=>u
};

const jz={
    id:''
    ,url:'https://api.jamendo.com/v3.0'
    ,Api:(p,o={})=>req(jz.url+p+(p.includes('?')?'&':'?')+'client_id='+encodeURIComponent(jz.id)+'&format=json'+(qs(o)?'&'+qs(o):''))
    ,Search:async(q,lim=10)=>jz.Api('/tracks/',{limit:lim,search:q,include:'musicinfo'})
    ,Track:async id=>jz.Api('/tracks/',{id})
    ,Album:async id=>jz.Api('/albums/',{id})
    ,Playlist:async id=>jz.Api('/playlists/',{id})
    ,Stream:u=>u
    ,Embed:u=>u
    ,Play:async u=>u
};

const fma={
    key:''
    ,url:'https://freemusicarchive.org/api'
    ,Api:(p,o={})=>req(fma.url+p+(p.includes('?')?'&':'?')+'api_key='+encodeURIComponent(fma.key)+(qs(o)?'&'+qs(o):''))
    ,Search:async(q,lim=10)=>fma.Api('/get/tracks.json',{limit:lim,q})
    ,Track:async id=>fma.Api('/get/tracks.json',{track_id:id})
    ,Album:async id=>fma.Api('/get/albums.json',{album_id:id})
    ,Stream:u=>u
    ,Embed:u=>u
    ,Play:async u=>u
};

const music={
    api:{spotify:sp,jamendo:jz,fma}
    ,Re:sp.Re
    ,Key:sp.Key
    ,Map:null
    ,Redir:null // every redir row by lowercase id – used to check that other media (v…) really exists
    ,_redirLoaded:false
    ,_videos:{}
    ,_rec:null
    ,_publishing:''
    ,Load:async function(force=false){
        if(music.Map&&!force)return music.Map;
        const m={},cfg=window.SUPABASE||{};
        if(cfg.url&&!cfg.url.includes('YOUR-')){
            try{
                const{createClient}=await import('https://cdn.jsdelivr.net/npm/@supabase/supabase-js/+esm');
                const{data,error}=await createClient(cfg.url,cfg.publishableKey).from('redir').select('id,url,"group"');
                if(error)throw error;
                const all={};
                (data||[]).forEach(r=>{if(r.id)all[String(r.id).toLowerCase()]=ownUrl((r.url||'').trim());});
                music.Redir=all;music._redirLoaded=true;
                const mus=(data||[]).filter(r=>/music|playlist/i.test(String(r.group||'').trim())&&r.id);
                mus.forEach(r=>{m[r.id]=ownUrl((r.url||'').trim());}); // exact ids first – a short id like mg must not be shadowed by another row's m-alias (mmg)
                mus.forEach(r=>{
                    const alias=[];
                    if(r.id[0]==='m')alias.push(r.id.slice(1));
                    else alias.push('m'+r.id);
                    if(r.id.endsWith('qr'))alias.push(r.id.slice(0,-2));
                    if(r.id.endsWith('qra'))alias.push(r.id.slice(0,-3));
                    alias.forEach(k=>{if(k&&!(k in m))m[k]=ownUrl((r.url||'').trim());});
                });
            }catch(e){console.error('[music] supabase',e);}
        }
        return music.Map=m;
    }
    ,Url:async function(u){
        if(!u)return u;
        await music.Load();
        const k=music.Key(u),r=music.Now(u);
        console.log('[music] resolve',{key:k,resolved:r,found:r!==u});
        return r;
    }
    ,Now:u=>{
        const k=music.Key(u);
        return k?(music.Map?.[k]||music.Redir?.[k.toLowerCase()]||u):u;
    }
    ,VideoKey:k=>/^m/i.test(k||'')?'v'+String(k).slice(1):'' // same short url with the initial m changed to v
    ,XKey:k=>/^m/i.test(k||'')?'x'+String(k).slice(1):'' // experience: same short url with the initial m changed to x
    ,VideoExists:async(key,force=false)=>{
        if(!force&&Object.prototype.hasOwnProperty.call(music._videos,key))return music._videos[key];
        const url='/i/'+key+'.m4a';
        try{
            const r=await fetch(url+'?t='+Date.now(),{method:'HEAD',cache:'no-store'});
            return music._videos[key]=r.ok?url:r.status===404?'':null;
        }catch(e){return music._videos[key]=null;}
    }
    ,EmbedVideo:u=>{
        const s=String(u||'').trim();
        const m=s.match(/(?:youtube\.com\/(?:shorts\/|watch\?(?:.*&)?v=|embed\/|live\/)|youtu\.be\/)([A-Za-z0-9_-]{6,})/i);
        return m?'https://www.youtube.com/embed/'+m[1]+'?autoplay=1&playsinline=1':s;
    }
    ,Stop:()=>{
        document.querySelectorAll('[data-mplay]').forEach(b=>{b.style.visibility='';b.removeAttribute('data-mplay');});
        const f=document.getElementById('_spPlayer'),c=document.getElementById('_spCollapse');
        if(f){if(f.tagName==='AUDIO'){f.pause();f.removeAttribute('src');f.load();}else f.src='about:blank';f.style.display='none';f.title='';f.dataset.kind=f.dataset.mk=f.dataset.where='';}
        if(c)c.style.display='none';
        music.Btn();
    }
    ,Park:()=>{
        const f=document.getElementById('_spPlayer');
        if(!f||f.dataset.where!=='page')return false;
        f.dataset.where='parked';f.classList.add('parked');
        music.Btn();return true;
    }
    ,Frame:audio=>{
        let f=document.getElementById('_spPlayer');
        if(f&&audio!==undefined&&f.tagName!==(audio?'AUDIO':'IFRAME')){f.remove();f=null;}
        if(!f){
            f=document.createElement(audio?'audio':'iframe');
            f.id='_spPlayer';f.className='spotify-inline';
            if(audio){f.controls=true;f.preload='auto';}
            else{f.allow='autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture';f.allowFullscreen=true;}
            document.body.appendChild(f);
        }
        let c=document.getElementById('_spCollapse');
        if(!c){
            c=document.createElement('button');
            c.id='_spCollapse';c.textContent='🎶';c.title='Stop music';
            c.style.display='none';c.onclick=music.Stop;
            document.body.appendChild(c);
        }
        return f;
    }
    ,Anchor:el=>{
        const f=el||document.getElementById('_spPlayer');
        if(!f||f.style.display==='none'||!f.dataset.u)return;
        f.classList.remove('onpage');
        const b=[...document.querySelectorAll('#_dTocList a.toc-play')].find(a=>a.dataset.u===f.dataset.u);
        if(b)b.closest('li').insertAdjacentElement('afterend',f);
        const size=/^https:\/\/open\.spotify\.com\//i.test(f.dataset.u)
            ?'width:calc(24mm*(100vw/105mm));height:calc(10.4mm*(100vw/105mm));'
            :'width:calc(35mm*(100vw/105mm));height:calc(10mm*(100vw/105mm));';
        f.style.cssText='display:block;'+size+'margin:.4em 0 .5em 1.5em;border:0;border-radius:1vw;';
    }
    ,Attach:(el,f)=>{
        const type=f.dataset.kind==='video'?'video-file':/^https:\/\/open\.spotify\.com\//i.test(f.dataset.u)?'':'audio-file';
        f.className='spotify-inline onpage'+(type?' '+type:'');
        f.dataset.where='page';f.dataset.pn=String(books.book.pn());
        music.Pos(f,el);
    }
    ,Pos:(f,el)=>{ // on-page frame follows the button: left/top as CSS % of the page box; size lives in index.css (page-width virtual units)
        f.style.setProperty('--fx',(Math.min(.5,Math.max(0,parseFloat(el.dataset.x)||.095))*100)+'%');
        f.style.setProperty('--fy',(parseFloat(el.dataset.top)||0)+'%');
    }
    ,Show:(el,kind,key,src,u,compact=false,audio=false,toc=false)=>{
        const ext=!audio&&(()=>{try{return new URL(src,location.href).origin!==location.origin;}catch(e){return false;}})();
        if(NO_CRED&&ext){const w=window.open(u||src,'_blank');if(w)w.opener=null;return null;} // Safari/Firefox: require-corp blocks third-party iframes
        const f=music.Frame(audio),box=document.getElementById('_dPlay');
        if(toc)f.className='spotify-inline';
        else{box.appendChild(f);f.className='spotify-inline onpage'+(kind==='video'?' video-file':compact?' audio-file':'');}
        f.removeAttribute('style');
        if(audio)f.controls=true;
        f.dataset.kind=kind;f.dataset.mk=key||'';f.dataset.u=u||'';f.dataset.where=toc?'toc':'page';f.dataset.pn=String(books.book.pn());
        try{const cross=f.tagName==='IFRAME'&&new URL(src,location.href).origin!==location.origin;if(cross)f.setAttribute('credentialless','');else f.removeAttribute('credentialless');}catch(e){}
        f.src=src;f.title='';
        if(toc){el.style.setProperty('visibility','hidden','important');el.setAttribute('data-mplay','');f.style.display='block';document.getElementById('_spCollapse').style.display='block';music.Anchor(f);}
        else music.Pos(f,el);
        if(audio){const p=f.play();if(p?.catch)p.catch(e=>console.warn('[music] play',e));}
        return f;
    }
    ,Tgl:async e=>{
        const u=e.dataset?.u||e.href||'',toc=!!e.closest('.toc-play'),f=document.getElementById('_spPlayer'),key=e.dataset?.mk||music.Key(u)||'';
        if(NO_CRED){
            const fast=music.Now(u);let cross=false;try{cross=new URL(fast,location.href).origin!==location.origin;}catch(err){}
            if(cross){const w=window.open(fast,'_blank');if(w)w.opener=null;return;} // Safari/Firefox: third-party embeds cannot load under require-corp
        }
        if(!toc&&f?.dataset.where==='parked'&&f.dataset.kind==='music'&&f.dataset.mk===key){music.Attach(e,f);music.Btn();return;}
        if(f&&f.dataset.kind==='music'&&f.dataset.mk===key&&((!toc&&f.dataset.where==='page')||(toc&&f.dataset.where==='toc'))){music.Stop();return;}
        const fast=music.Now(u),spotify=/^https:\/\/open\.spotify\.com\//i.test(fast);
        if(!spotify){
            music.Stop();
            const a=music.Show(e,'music',key,fast,fast,true,true,toc);
            music.Btn();
            if(fast===u&&music.Key(u))music.Url(u).then(url=>{
                if(url===fast||document.getElementById('_spPlayer')!==a||a.dataset.where!==(toc?'toc':'page'))return;
                if(/^https:\/\/open\.spotify\.com\//i.test(url)){
                    music.Stop();music.Show(e,'music',key,sp.Embed(url),url,false,false,toc);
                }else{a.dataset.u=url;a.src=url;const p=a.play();if(p?.catch)p.catch(e=>console.warn('[music] play',e));}
                music.Btn();
            });
            return;
        }
        music.Stop();
        const url=await music.Url(u),useSpotify=/^https:\/\/open\.spotify\.com\//i.test(url);
        music.Show(e,'music',key,useSpotify?sp.Embed(url):url,url,!useSpotify,!useSpotify,toc);
        music.Btn();
    }
    ,Media:el=>{ // "other media": toggles the same on-page frame as the music note
        const v=el&&el.dataset&&el.dataset.v;if(!v)return;
        if(/\/i\/v[a-z0-9]+\.m4a(?:$|\?)/i.test(v)){
            const f=document.getElementById('_spPlayer');
            if(f?.dataset.where==='parked'&&f.dataset.kind==='audio'&&f.dataset.mk===el.dataset.mk){music.Attach(el,f);music.Btn();return;}
            if(f?.dataset.where==='page'&&f.style.display!=='none'&&f.dataset.kind==='audio'&&f.dataset.mk===el.dataset.mk){music.Stop();return;}
            music.Stop();music.Show(el,'audio',el.dataset.mk||'',v,v,true,true);music.Btn();return;
        }
        const f=music.Frame();
        if(f.dataset.where==='parked'&&f.dataset.kind==='video'&&f.dataset.mk===el.dataset.mk){
            music.Attach(el,f);music.Btn();return;
        }
        if(f.dataset.where==='page'&&f.style.display!=='none'&&f.dataset.kind==='video'&&f.dataset.mk===el.dataset.mk){music.Stop();return;}
        music.Stop();music.Show(el,'video',el.dataset.mk||'',music.EmbedVideo(v),'');
    }
    ,Experience:el=>{ // experience: an independent 16:9 iframe, toggled only by its own button
        try{
            const u=el&&el.dataset&&String(el.dataset.u||'').trim();
            if(!u){xpErrors.show('Experience unavailable','No experience URL is set for this page.');return;}
            let a;
            try{a=new URL(u,location.href);}catch(e){xpErrors.show('Experience URL is invalid',u);return;}
            if(a.protocol!=='http:'&&a.protocol!=='https:'){xpErrors.show('Experience URL is not supported',u);return;}
            const box=document.getElementById('_dPlay');if(!box){xpErrors.show('Experience failed to open','The reader overlay is missing.');return;}
            const mk=el.dataset.mk||'';
            const xk=el.dataset.xk||music.XKey(mk);
            if(/^x/i.test(xk)){try{a.searchParams.set('img','/i/'+xk+'.jpg');}catch(e){}} // poster shown by index_inframe while the game loads
            const src=a.href;
            let f=document.getElementById('_xpPlayer');
            const same=!!f&&f.dataset.u===u&&f.dataset.mk===mk;
            if(same){
                if(f.dataset.loading==='1')return; // still loading – leave the empty frame hidden until it is ready
                if(f.dataset.where==='page'&&f.style.display!=='none'&&f.style.visibility!=='hidden'){f.style.display='none';xpErrors.hide();if(f.dataset.maxed==='1')music.XMaxSet(f,false);else music.XMaxBtns();return;}
                f.dataset.where='page';f.dataset.pn=String(books.book.pn());f.dataset.book=books.book.src; // same url: show it again as it was – no reload
                f.style.display='block';f.style.visibility='';music.Pos(f,el);music.XMaxBtns();xpErrors.inspect(f);return;
            }
            xpErrors.reset();
            if(f){if(f._xpTimer)clearInterval(f._xpTimer);f.remove();} // different url: drop the old frame so its contents never show while the new one loads
            f=document.createElement('iframe');f.id='_xpPlayer';f.className='spotify-inline onpage';
            f.allow='autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture; cross-origin-isolated';f.allowFullscreen=true;
            f.dataset.kind='experience';f.dataset.mk=mk;f.dataset.u=u;f.dataset.where='page';f.dataset.pn=String(books.book.pn());f.dataset.book=books.book.src;
            f.dataset.loading='1';
            f.style.visibility='hidden'; // keep the layout size, but don't paint until the new page has loaded – no old/blank flash
            f.addEventListener('load',()=>{
                if(!f.isConnected||f.dataset.kind!=='experience')return;
                if(f.dataset.loading==='1'){delete f.dataset.loading;f.style.visibility='';if(f.dataset.where==='page'){f.style.display='block';music.XMaxBtns();}}
                xpErrors.inspect(f);
            });
            f.src=src;
            box.appendChild(f);
            music.Pos(f,el);
            music.XMaxBtns();
            xpErrors.watch(f); // the frame may fail after its load event (runtime crash, error card)
        }catch(e){
            console.error('[music] Experience',e);
            xpErrors.show('Experience failed to open',String(e&&(e.stack||e.message)||e));
        }
    }
    ,XMaxBtns:()=>{ // show the toggle only for the open game; it is the restore glyph only while maximized
        const f=document.getElementById('_xpPlayer');
        const open=!!f&&f.dataset.kind==='experience'&&f.dataset.where==='page'&&f.style.display!=='none'&&f.style.visibility!=='hidden';
        const maxed=open&&f.dataset.maxed==='1';
        document.body.classList.toggle('xpMaxed',maxed); // lifts the overlay above the reader controls while maximized
        document.querySelectorAll('#_dPlay a.xmax').forEach(m=>{
            const show=open&&f.dataset.mk===m.dataset.mk&&f.dataset.u===m.dataset.u;
            const on=show&&f.dataset.maxed==='1';
            m.style.display=show?'block':'none';
            m.classList.toggle('maxed',on);
            m.textContent=on?'\u{1F5D7}':'\u26F6';
            m.title=on?'Restore':'Maximize';m.setAttribute('aria-label',m.title);
        });
    }
    ,XMaxSet:(f,on)=>{ // toggle the maximized layout of the experience frame
        if(!f)return;
        if(on)f.dataset.maxed='1';else delete f.dataset.maxed;
        f.classList.toggle('maxed',!!on);
        music.XMaxBtns();
    }
    ,XMaxToggle:x=>{
        const u=x.dataset.u,mk=x.dataset.mk||'';
        let f=document.getElementById('_xpPlayer');
        const open=!!f&&f.dataset.kind==='experience'&&f.dataset.where==='page'&&f.style.display!=='none'&&f.style.visibility!=='hidden'&&f.dataset.u===u&&f.dataset.mk===mk;
        if(open&&f.dataset.maxed==='1'){music.XMaxSet(f,false);return;}
        if(!open){music.Experience(x);f=document.getElementById('_xpPlayer');if(!f)return;}
        music.XMaxSet(f,true);
    }
    ,Record:async el=>{
        const key=el.dataset.vk;
        if(music._rec){
            if(music._rec.key===key)music._rec.recorder.stop();
            return;
        }
        if(!books.book.prem._||!confirm('Ta opp lyd?'))return;
        if(!window.isSecureContext){
            alert('Opptak krever en sikker HTTPS-forbindelse.');
            return;
        }
        if(!navigator.mediaDevices?.getUserMedia||!window.MediaRecorder){
            alert('Opptak av audio/mp4 støttes ikke i denne nettleseren.');
            return;
        }
        if(!MediaRecorder.isTypeSupported('audio/mp4')){
            alert('Opptak av audio/mp4 støttes ikke i denne nettleseren.');
            return;
        }
        let stream;
        const session=navigator.audioSession, prevSession=session?session.type:null; // iOS WebKit: a playback audio session blocks mic capture
        const restoreSession=()=>{ try{ if(session&&prevSession!==null) session.type=prevSession; }catch(e){} };
        try{
            try{ music.Stop(); }catch(e){} // release any playing audio before opening the microphone
            try{ if(session) session.type='play-and-record'; }catch(e){}
            stream=await navigator.mediaDevices.getUserMedia({audio:true});
            const chunks=[],recorder=new MediaRecorder(stream,{mimeType:'audio/mp4'});
            music._rec={key,recorder};
            el.classList.add('recording');
            recorder.ondataavailable=e=>{if(e.data.size)chunks.push(e.data);};
            recorder.onerror=e=>{console.error('[music] recording',e.error||e);if(recorder.state!=='inactive')recorder.stop();};
            recorder.onstop=()=>{
                stream.getTracks().forEach(t=>t.stop());
                restoreSession();
                document.querySelectorAll('.vplay.recording').forEach(b=>b.classList.remove('recording'));
                music._rec=null;
                const blob=new Blob(chunks,{type:'audio/mp4'});
                if(!blob.size){alert('Ingen lyd ble tatt opp.');return;}
                if(confirm('Lagre for alle?')){
                    music._publishing=key;
                    el.classList.remove('recording');el.classList.add('publishing');
                    music.SaveAudio(key,blob).catch(e=>{
                        console.error('[music] upload',e);
                        music._publishing='';
                        el.classList.remove('publishing');
                        music.Play().catch(x=>console.error('[music] Play',x));
                        alert('Kunne ikke lagre lyd: '+e.message);
                    });
                }else music.Play().catch(e=>console.error('[music] Play',e));
            };
            recorder.start();
        }catch(e){
            stream?.getTracks().forEach(t=>t.stop());
            restoreSession();
            music._rec=null;
            console.error('[music] recording',e);
            const policy=document.permissionsPolicy||document.featurePolicy;
            const policyBlocksMic=!!policy&&typeof policy.allowsFeature==='function'&&!policy.allowsFeature('microphone');
            const denied=e.name==='NotAllowedError'||e.name==='SecurityError';
            const help=policyBlocksMic
                ?'Nettleseren blokkerer mikrofonen i denne innebygde visningen. Åpne leseren direkte, eller be vertssiden tillate microphone.'
                :denied
                    ?'Tillat mikrofontilgang for aigap.no i nettleserens nettstedinnstillinger. Hvis leseren er innebygd, åpne den direkte i nettleseren og prøv igjen.'
                    :'Kontroller at en mikrofon er tilkoblet og tilgjengelig.';
            const audioHint=/AudioSession|audio capture/i.test(e.message||'')?'\n\nStop other audio/video that is playing (also in other tabs or apps), then try again.': '';
            alert('Kunne ikke starte opptak: '+(e.message||e.name)+'\n\n'+help+audioHint);
        }
    }
    ,SaveAudio:async(key,blob)=>{
        const cfg=window.SUPABASE;
        if(!cfg?.url||!cfg.publishableKey)throw new Error('Supabase configuration is missing');
        const r=await fetch(cfg.url+'/rest/v1/cfg?select=val&id=eq.ghtoken',{headers:{apikey:cfg.publishableKey,Authorization:'Bearer '+cfg.publishableKey}});
        if(!r.ok)throw new Error('GitHub token lookup failed: '+r.status);
        const token=(await r.json())[0]?.val;
        if(!token)throw new Error('No GitHub token is configured');
        const path='i/'+key+'.m4a',api='https://api.github.com/repos/gormb/www.aigap.no/contents/'+path;
        const headers={Authorization:'Bearer '+token,Accept:'application/vnd.github+json','Content-Type':'application/json'};
        const existing=await fetch(api+'?ref=main',{headers});
        if(existing.ok)throw new Error('A sound book already exists for this music link');
        if(existing.status!==404)throw new Error('GitHub file check failed: '+existing.status);
        const content=await new Promise((resolve,reject)=>{
            const reader=new FileReader();
            reader.onload=()=>resolve(reader.result.split(',')[1]);
            reader.onerror=()=>reject(reader.error||new Error('Could not read recording'));
            reader.readAsDataURL(blob);
        });
        const r2=await fetch(api,{method:'PUT',headers,body:JSON.stringify({message:'Add sound book '+key,content,branch:'main'})});
        if(!r2.ok)throw new Error('GitHub upload failed: '+((await r2.json().catch(()=>({}))).message||r2.status));
        for(let i=0;i<120;i++){
            const url=await music.VideoExists(key,true);
            if(url){
                music._publishing='';
                music.Play().catch(e=>console.error('[music] Play',e));
                return url;
            }
            await new Promise(resolve=>setTimeout(resolve,5000));
        }
        music._publishing='';
        music.Play().catch(e=>console.error('[music] Play',e));
        throw new Error('GitHub accepted the file, but the published audio was not found yet');
    }
    ,Page:async key=>{
        // resolve a song key → page from the .md sidecar (never the pdf): one cheap string pass
        const md=await window.cBook?.data?.mdRaw?.();
        if(!md)return;
        const want=key.replace(/qr$/i,''), alt=want.replace(/^m/,'');
        let cur=1,page=0;
        for(const raw of md.text.split(/\r?\n/)){
            const l=raw.trim(); if(!l)continue; let m;
            if(m=/^####\s*p\.\s*(\d+)/.exec(l)) cur=+m[1];
            else if(m=/^🎵\s*(?:\[[^\]]*\]\((\S+?)\)|.+?\s+\((\S+?)\))/.exec(l)){ // 🎵 [name](url) – or 🎵 name (url)
                const kk=music.Key(m[1]||m[2]).replace(/qr$/i,'');
                if(kk===want||kk.replace(/^m/,'')===alt){page=cur;break;}
            }
        }
        if(page&&books.book.pn()!==page)await nav.Page(page,0);
    }
    ,Playing:()=>{const f=document.getElementById('_spPlayer');return !!(f&&f.dataset.where&&f.style.display!='none');}
    ,Link:()=>[...document.querySelectorAll('a.play[id^="m"], a.toc-play[id^="m"]')].find(a=>a.offsetParent!==null&&a.style.visibility!='hidden')||null
    ,Btn:()=>{
        const b=document.getElementById('nMu');if(!b)return false;
        const on=music.Playing(),a=on?null:music.Link();
        b.textContent=on?'🎶':'🎵';
        b.dataset.act=on?'stop':a?'play':'none';
        b.dataset.u=a?(a.dataset.u||a.href):'';
        if(typeof nav!=='undefined'&&nav.Able)nav.Able(b,on||!!a);
        return on||!!a;
    }
    ,BtnTgl:async()=>{
        if(music.Playing())music.Stop();
        else{const a=music.Link();if(a)await music.Tgl(a);}
        music.Btn();
    }
    ,_spots:null
    ,Play:async function(){
        const b=window.cBook,box=document.getElementById('_dPlay');
        const clearNotes=()=>box.querySelectorAll('a.play,a.vplay,a.xplay,a.xmax,a.mlink').forEach(a=>a.remove());
        const tok=music._playTok=(music._playTok||0)+1; // only the newest Play may draw
        const f=document.getElementById('_spPlayer');
        if(f&&f.dataset.where==='page'&&Number(f.dataset.pn)!==Number(b.pn))music.Park();
        const xp0=document.getElementById('_xpPlayer');
        if(xp0){
            if(xp0.dataset.book!==books.book.src){xpErrors.hide();xp0.style.display='none';xp0.classList.remove('maxed');delete xp0.dataset.maxed;delete xp0.dataset.loading;xp0.src='about:blank';xp0.dataset.where=xp0.dataset.kind=xp0.dataset.mk=xp0.dataset.u=xp0.dataset.pn=xp0.dataset.book='';}
            else if(xp0.dataset.where==='page'&&Number(xp0.dataset.pn)!==Number(b.pn)){xpErrors.hide();xp0.style.display='none';xp0.classList.remove('maxed');delete xp0.dataset.maxed;xp0.dataset.where='parked';}
        }
        if(b.view){box.style.width=(window._cBookWrap?_cBookWrap.offsetWidth:b.view.width)+'px'; box.style.left=(window._cBookWrap?_cBookWrap.offsetLeft:0)+'px';}
        if(!b.page||!b.view||_cBook.style.display=='none'){clearNotes();return;}
        const mapPromise=music.Load();
        if(!music._spots||music._spots.pn!==b.pn||music._spots.lg!==books.book.hAlign._){
            const pn=b.pn,lg=books.book.hAlign._;                 // the page + language this scan is for (a deep-link jump may change b.pn while we await)
            const md=await b.data.mdRaw(),list=[];                // the 🎵 lines come from the .md sidecar – never from the pdf
            if(tok!==music._playTok||b.pn!==pn||books.book.hAlign._!==lg)return; // stale scan – the new page's Play scans it instead
            if(md){
                let page=1,at=0,total=0;
                for(const raw of md.text.split(/\r?\n/)){
                    const l=raw.trim(); if(!l)continue; let m;
                    if(m=/^####\s*p\.\s*(\d+)/.exec(l)){if(page===pn)total=at;page=+m[1];at=0;continue;}
                    if(page!==pn||/^#\s/.test(l))continue;
                    if(/^\u{1F3B5}/u.test(l)){
                        const u=(l.match(/\((\S+?)\)/)||[])[1];
                        if(u)list.push({url:u,key:music.Key(u),at});   // where the song stands among the page's lines
                        continue;
                    }
                    at++;
                }
                if(page===pn)total=at;
                const n=total+list.length||1;                     // lines on this page + the song lines on it (not the last page's count)
                list.forEach(s=>s.fr=Math.min(.92,Math.max(.08,0.08+0.84*((s.at+0.5)/n)))); // fallback estimate when the pdf has no link rectangle
            }
            // the pdf's own link rectangles give the exact height of the music URL on the page
            const kOf=u=>music.Key(u||'').replace(/qr$/i,'').toLowerCase();
            let anns=[];
            try{
                const raw=await b.page.getAnnotations();
                if(tok!==music._playTok||b.pn!==pn||books.book.hAlign._!==lg)return;
                anns=(raw||[]).filter(a=>a.subtype==='Link'&&(a.url||a.unsafeUrl)&&a.rect&&a.rect.length>=4).map(a=>{
                    const r=a.rect,[vx,vy]=b.view.convertToViewportPoint((r[0]+r[2])/2,(r[1]+r[3])/2),[vx0,vy0]=b.view.convertToViewportPoint(r[0],r[3]),[vx1,vy1]=b.view.convertToViewportPoint(r[2],r[1]);
                    return {key:kOf(a.url||a.unsafeUrl),x:vx,x0:vx0,x1:vx1,y0:vy0,y1:vy1,y:vy/b.view.height};
                });
            }catch(e){}
            const half=b.view.width/2,left=books.book.hAlign._;
            const used=new Set();
            list.forEach(s=>{ // repeated songs on the same page (e.g. «Just like heaven») pair with their own annotation, top to bottom
                const hits=anns.filter(a=>a.key===kOf(s.url));
                const side=hits.filter(a=>left?a.x<half:a.x>=half).sort((a,b)=>a.y-b.y);
                const pick=side.find(a=>!used.has(a))||(!side.length&&hits.length===1?hits[0]:null);
                if(pick){
                    used.add(pick);
                    s.y=Math.min(.98,Math.max(.02,pick.y));
                    s.xl=Math.min(.98,Math.max(0,(left?pick.x0:pick.x0-half)/half)); // where the URL starts on the visible sheet
                    s.link={y0:pick.y0,h:pick.y1-pick.y0,w:(pick.x1-pick.x0)/half}; // the printed URL's clickable rectangle
                }
            });
            music._spots={pn,lg,list};
        }
        if(tok!==music._playTok)return;
        clearNotes();
        if(!music._spots.list.length)return;
        await mapPromise;
        if(tok!==music._playTok)return;
        music._spots.list.forEach(s=>s.url=music.Now(s.url));
        const videos=await Promise.all(music._spots.list.map(s=>{
            const key=music.VideoKey(s.key),url=key&&music.Redir&&music.Redir[key.toLowerCase()];
            return url?url:key?music.VideoExists(key):'';
        }));
        const experiences=await Promise.all(music._spots.list.map(s=>{
            const key=music.XKey(s.key);
            return key?music.Redir?.[key.toLowerCase()]||'':'';
        }));
        if(tok!==music._playTok)return;
        const right=!books.book.hAlign._; // the English copy is the right half
        const top0=_cBook.offsetTop,h=box.clientHeight||1; // % of the overlay – the same relative measure the reader uses elsewhere
        for(const s of music._spots.list){
            const a=document.createElement('a');
            a.className=right?'play right':'play';a.id=`${s.key}_${right?'r':'l'}`;a.dataset.u=s.url;a.dataset.mk=s.key;a.dataset.x=s.xl??.095;
            a.dataset.top=((top0+(s.y??s.fr)*b.view.height)/h)*100;a.style.setProperty('--top',a.dataset.top+'%');
            const vx=s.link?s.xl+s.link.w:(s.xl??.095)+.36;
            a.dataset.vx=(Math.min(.94,Math.max(0,vx))*100)+'%';
            if(s.url)a.href=s.url;else{a.setAttribute('role','button');a.tabIndex=0;}
            a.textContent='\u266A';
            a.addEventListener('click',ev=>{ev.preventDefault();ev.stopPropagation();music.Tgl(a);});
            if(s.link){ // pressing the printed URL does the same as pressing the note
                const l=document.createElement('a');
                l.className='mlink';if(s.url)l.href=s.url;else{l.setAttribute('role','button');l.tabIndex=0;}
                l.dataset.u=s.url;l.dataset.mk=s.key;l.dataset.x=a.dataset.x;l.dataset.top=a.dataset.top;
                l.style.setProperty('--lx',(s.xl*100)+'%');l.style.setProperty('--ly',(((top0+s.link.y0)/h)*100)+'%');
                l.style.setProperty('--lw',(s.link.w*100)+'%');l.style.setProperty('--lh',((s.link.h/h)*100)+'%');
                l.addEventListener('click',ev=>{ev.preventDefault();ev.stopPropagation();music.Tgl(l);});
                box.appendChild(l);
            }
            box.appendChild(a);
        }
        music.Load().then(map=>{
            if(tok!==music._playTok)return;
            const notes=[...box.querySelectorAll('a.play')];
            notes.forEach(a=>{a.dataset.u=music.Now(a.dataset.u||a.href);});
            for(let i=0;i<notes.length;i++){
                const a=notes[i],mk=a.dataset.mk||'',vk=music.VideoKey(mk),vu=videos[i];
                const recordable=music._redirLoaded&&vu===''&&(books.book.prem._||music._rec?.key===vk||music._publishing===vk);
                if(!vu&&!recordable)continue;
                const v=document.createElement('a');
                v.className='vplay'+(recordable?' recordable':'');v.id=`${mk}_v_${right?'r':'l'}`;
                const vurl=vu||map[mk]||a.dataset.u||'';
                if(vurl&&!recordable)v.href=vurl;else{v.setAttribute('role','button');v.tabIndex=0;}
                v.dataset.u=vurl;v.dataset.v=vu||'';v.dataset.vk=vk;v.dataset.recordable=recordable?'1':'';
                v.dataset.mk=mk;v.dataset.x=a.dataset.x;v.dataset.top=a.dataset.top;
                v.style.setProperty('--top',a.dataset.top+'%');
                v.style.setProperty('--vx',a.dataset.vx||'45%'); // right of the printed URL
                if(music._rec?.key===vk)v.classList.add('recording');
                if(music._publishing===vk)v.classList.add('publishing');
                v.title=recordable?'Record sound book':'Other media';v.setAttribute('aria-label',v.title);v.textContent='\u221E';
                const vAct=()=>v.dataset.recordable?music.Record(v):music.Media(v);
                v.addEventListener('click',ev=>{ev.preventDefault();ev.stopPropagation();vAct();});
                v.addEventListener('keydown',ev=>{if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();ev.stopPropagation();vAct();}});
                box.appendChild(v);
            }
            for(let i=0;i<notes.length;i++){
                const a=notes[i],mk=a.dataset.mk||'',xu=experiences[i];
                if(!xu)continue;
                const x=document.createElement('a');
                x.className='xplay'+(!right?' right':'');x.id=`${mk}_x_${right?'r':'l'}`;x.href=xu; // real href: even if JS fails, no '#' navigation
                x.dataset.u=xu;x.dataset.mk=mk;x.dataset.xk=music.XKey(mk);x.dataset.x=a.dataset.x;x.dataset.top=a.dataset.top;
                x.style.setProperty('--top',a.dataset.top+'%');
                x.title='Experience';x.setAttribute('aria-label',x.title);x.textContent='\u203B';
                x.addEventListener('click',ev=>{ev.preventDefault();ev.stopPropagation();music.Experience(x);});
                const m=document.createElement('a'); // maximize/restore toggle: only visible while a game is open, just left of the right-hand button
                m.className='xmax';m.style.display='none';m.setAttribute('role','button');m.tabIndex=0;
                m.dataset.u=xu;m.dataset.mk=mk;m.dataset.x=a.dataset.x;m.dataset.top=a.dataset.top;
                m.style.setProperty('--top',a.dataset.top+'%');
                m.title='Maximize';m.setAttribute('aria-label',m.title);m.textContent='\u26F6';
                const mAct=()=>music.XMaxToggle(x);
                m.addEventListener('click',ev=>{ev.preventDefault();ev.stopPropagation();mAct();});
                m.addEventListener('keydown',ev=>{if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();ev.stopPropagation();mAct();}});
                box.appendChild(m);box.appendChild(x);
            }
            const f=document.getElementById('_spPlayer'); // an open frame follows the re-laid-out buttons on resize/zoom
            if(f&&f.dataset.where==='page'&&f.style.display!=='none'){
                const el=[...box.querySelectorAll('.play,.vplay')].find(a=>a.dataset.mk===f.dataset.mk);
                if(el)music.Pos(f,el);
            }
            const xp=document.getElementById('_xpPlayer'); // the experience frame follows its own button too
            if(xp&&xp.dataset.where==='page'&&xp.style.display!=='none'){
                const el=[...box.querySelectorAll('a.xplay')].find(a=>a.dataset.mk===xp.dataset.mk);
                if(el)music.Pos(xp,el);
            }
            music.XMaxBtns(); // restored glyph/position after the buttons were rebuilt
        });
    }
};

// Unreal Wasm: ?music=/i/mod.m4a autoplays; Unreal calls ueMusicToggle() through LddMusicBridge.cpp.
const ueAudio=new Audio;
let ueMusicWanted=false;
const ueStartAudio=()=>ueAudio.play().catch(e=>{
    if(e.name==='NotAllowedError')console.info('[ue music] playback awaits a user gesture');
    else console.error('[ue music] playback failed',e);
});
window.uePlay=(url,volume=1)=>{
    if(!url)return;
    ueMusicWanted=true;
    ueAudio.src=new URL(url,location.href).href;
    ueAudio.volume=Math.max(0,Math.min(1,Number.isFinite(Number(volume))?Number(volume):1));
    ueStartAudio();
};
window.ueStop=()=>{
    ueMusicWanted=false;
    ueAudio.pause();
    ueAudio.currentTime=0;
};
window.ueMusicPlay=()=>{
    if(!ueAudio.src)return;
    ueMusicWanted=true;
    ueStartAudio();
};
window.ueMusicToggle=()=>ueMusicWanted?window.ueStop():window.ueMusicPlay();
for(const type of ['pointerdown','keydown','touchend'])window.addEventListener(type,()=>{
    if(ueMusicWanted&&ueAudio.paused)ueStartAudio();
},{capture:true});
const ueMusicUrl=new URLSearchParams(location.search).get('music');
if(ueMusicUrl)window.uePlay(ueMusicUrl);

if(NO_CRED){ // require-corp blocks the static Spotify playlist iframe on Safari/Firefox: give a link instead
    const f=document.querySelector('iframe[data-testid="embed-iframe"]');
    if(f){const a=document.createElement('a');a.href='https://open.spotify.com/playlist/06f9iQGV6mSzWo4pz20hQB';a.target='_blank';a.rel='noopener';a.textContent='Open Spotify playlist ↗';f.replaceWith(a);}
}
window.music=music;
export {music,sp,jz,fma};
export default music;
