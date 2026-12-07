const f=document.querySelector('iframe'),p=document.getElementById('p');
document.querySelectorAll('nav a.sec').forEach(a=>a.onclick=()=>{
  document.querySelector('.on')?.classList.remove('on');a.classList.add('on');
  if(a.dataset.u){p.hidden=1;f.hidden=0;f.src=a.dataset.u;document.title=a.dataset.t||a.textContent}
  else{f.hidden=1;p.hidden=0;p.textContent=a.dataset.n+' — coming soon';document.title=a.dataset.t||a.dataset.n+' — coming soon'}
})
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
