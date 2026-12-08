const f=document.querySelector('iframe'),p=document.getElementById('p'),navs=[...document.querySelectorAll('nav a.sec')];
const q=new URLSearchParams(location.search);
let lang=(q.get('l')||'').toUpperCase()==='EN'?'en':'no';
const url=id=>'?l='+lang.toUpperCase()+'&p='+id;
const src=u=>u+(u.indexOf('?')<0?'?':'&')+'l='+lang.toUpperCase();
function setLang(v){lang=v==='en'?'en':'no';document.documentElement.lang=lang;try{localStorage.setItem('h.lang',lang)}catch(e){}}
setLang(lang);
let id=q.get('p')||'a0';if(/^p\d+$/.test(id))id='a'+id.slice(1);
let cur=null;
function show(a,set){
  navs.forEach(x=>x.classList.toggle('on',x===a));
  if(a.dataset.u){p.hidden=1;f.hidden=0;const s=src(a.dataset.u);if(cur!==s){cur=s;f.src=s}document.title=a.dataset.t||a.textContent}
  else{f.hidden=1;p.hidden=0;p.textContent=a.dataset.n+' — coming soon';document.title=a.dataset.t||a.dataset.n+' — coming soon'}
  if(set)history.replaceState(0,'',url(a.id))
}
navs.forEach(a=>a.onclick=()=>show(a,1));
show(navs.find(a=>a.id===id)||navs[0],1);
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
    if(u.origin===location.origin&&root.test(u.pathname)){e.preventDefault();top.location.href=a.href}
  },true)
}
f.addEventListener('load',guard);guard()
addEventListener('storage',e=>{
  if(e.key!=='h.lang')return;
  const v=(e.newValue||'').toLowerCase();
  if(v!=='en'&&v!=='no'||v===lang)return;
  setLang(v);
  history.replaceState(0,'',url((navs.find(x=>x.classList.contains('on'))||navs[0]).id))
})
