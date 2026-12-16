const f=document.querySelector('iframe'),p=document.getElementById('p'),btn=document.getElementById('langBtn'),navs=[...document.querySelectorAll('nav a.sec')];
const q=new URLSearchParams(location.search);
const lv=(q.get('l')||'').toUpperCase();
let lang=lv==='EN'?'en':lv==='NO'?'no':'';
document.documentElement.lang=lang||'no';
const url=id=>lang?'?l='+lang.toUpperCase()+'&p='+id:'?p='+id;
const src=u=>lang?u+(u.indexOf('?')<0?'?':'&')+'l='+lang.toUpperCase():u;
function paint(){
  navs.forEach(a=>{
    const no=a.dataset.no||'',en=a.dataset.en||'',t=a.dataset.t||'';
    a.textContent=lang==='en'?(en||no):lang==='no'?(no||en):(t&&t!==no?t:(no&&en&&no!==en?no+' / '+en:no||en));
  });
  btn.textContent=lang==='en'?'NO':lang==='no'?'EN':'NO / EN';
  const lbl=lang==='en'?'Vis p\u00e5 norsk':'Show in English';
  btn.setAttribute('aria-label',lbl);btn.setAttribute('title',lbl);
}
function applyLang(v,save){
  lang=v==='en'?'en':v==='no'?'no':'';
  document.documentElement.lang=lang||'no';
  if(save){try{localStorage.setItem('h.lang',lang)}catch(e){}}
  paint();
}
paint();
let id=q.get('p')||'a0';if(/^p\d+$/.test(id))id='a'+id.slice(1);
let cur=null;
function show(a,set){
  navs.forEach(x=>x.classList.toggle('on',x===a));
  if(a.dataset.u){p.hidden=1;f.hidden=0;const s=src(a.dataset.u);if(cur!==s){cur=s;f.src=s}document.title=a.dataset.t||a.textContent}
  else{f.hidden=1;p.hidden=0;p.textContent=a.dataset.n+' - coming soon';document.title=a.dataset.t||a.dataset.n+' - coming soon'}
  if(set)history.replaceState(0,'',url(a.id))
}
navs.forEach(a=>a.onclick=()=>show(a,1));
show(navs.find(a=>a.id===id)||navs[0],1);
btn.onclick=()=>{
  applyLang(lang===''?'no':lang==='no'?'en':'no',1);
  const a=navs.find(x=>x.classList.contains('on'))||navs[0];
  show(a,0);history.replaceState(0,'',url(a.id));
};
const root=/^\/(|index\.html|h\.html)$/;
function guard(){
  let d;try{d=f.contentDocument}catch(e){return}
  if(!d||!d.documentElement)return;
  d.documentElement.classList.add('embed');
  if(d.title)document.title=d.title;
  if(d.__g)return;d.__g=1;
  d.addEventListener('click',e=>{
    const a=e.target.closest&&e.target.closest('a[href]');if(!a)return;
    let u;try{u=new URL(a.href,d.baseURI)}catch(_){return}
    if(u.protocol!=='http:'&&u.protocol!=='https:')return;
    if(u.origin===location.origin){
      if(root.test(u.pathname)){e.preventDefault();top.location.href=a.href;return}
      if(u.pathname.indexOf('/h/')===0||u.pathname.indexOf('/bldd/')===0)return
    }
    if(a.target!=='_blank'){a.target='_blank';a.rel='noopener noreferrer'}
  },true)
}
f.addEventListener('load',guard);guard()
addEventListener('storage',e=>{
  if(e.key!=='h.lang')return;
  const v=(e.newValue||'').toLowerCase();
  const nv=v==='en'?'en':v==='no'?'no':'';
  if(nv===lang)return;
  applyLang(nv,0);
  const a=navs.find(x=>x.classList.contains('on'))||navs[0];
  show(a,0);history.replaceState(0,'',url(a.id));
})