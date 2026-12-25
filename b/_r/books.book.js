(function(){
window.books=window.books||{};
const book=window.books.book={
                s:async(pdf,src,pno=1)=>{
                    window.music?.Park();
                    nav.DisButtons();
                    book.pdf=pdf;
                    book.src=src;
                    uishow(_fBook, !uishow(_cBook, pdf))
                    nav.UpdButtons();
                    if(pdf){_iBook.src=book.srcBase()+".jpg"; uishow(_iBook, pno==1);} // the poster is page 1 – only show it when page 1 is what opens
                    return pdf ? await book.sPdf(src,pno) : book.sExt(src);
                }
                ,sExt:src=>_fBook.src=src
                ,sPdf:async(src,pno=1)=>await window.cBook.DoShow(src, pno, false) // load without render – uisz() renders once after
                ,aRatio:(2*4.13)/5.83 // Golden ratio
                ,zoom:{
                    mode:'w' // 'w' fit width · 'h' fit height · 'm' manual (pinch / ctrl+wheel)
                    ,k:1 // manual zoom factor relative to fit width
                    ,_w:0 // last rendered canvas width (px) – kept across a window resize while in manual
                    ,glyph:{w:'↔️',h:'↕️',m:'🔎'}
                    ,title:{w:'Fit width',h:'Fit height',m:'Manual zoom – pinch or Ctrl+wheel'}
                    ,ui:function(){const b=document.getElementById('nZm');if(b){b.textContent=this.glyph[this.mode];b.title=this.title[this.mode];}return this.mode;}
                    ,W:function(){ // canvas render width in px (the canvas is the full spread = 2× one sheet)
                        const z=book.zoom, H=_dBook.clientHeight||window.innerHeight;
                        if(z.mode==='h') return Math.max(1,H*book.aRatio); // sheet height = viewport height
                        return Math.max(1,2*(window.innerWidth||1)*(z.mode==='m'?z.k:1)); // fit width, or manual factor × fit width
                    }
                    ,panX:function(){return book.zoom.W()/2 > (window.innerWidth||1)+.5;} // sheet wider than the window → horizontal pan instead of page flip
                    ,_center:function(){ // remember relative center of the current view before a resize/zoom
                        const d=_dBook, cw=d.clientWidth||0, ch=d.clientHeight||0
                            ,mx=Math.max(0,d.scrollWidth-cw), my=Math.max(0,d.scrollHeight-ch);
                        return {x:mx?(d.scrollLeft+cw/2)/(d.scrollWidth||1):.5, y:my?(d.scrollTop+ch/2)/(d.scrollHeight||1):.5};
                    }
                    ,_restore:function(c){
                        if(!c)return; const d=_dBook
                            ,mx=Math.max(0,d.scrollWidth-d.clientWidth), my=Math.max(0,d.scrollHeight-d.clientHeight);
                        d.scrollLeft=mx?Math.max(0,Math.min(mx,c.x*d.scrollWidth-d.clientWidth/2)):0;
                        d.scrollTop=my?Math.max(0,Math.min(my,c.y*d.scrollHeight-d.clientHeight/2)):0;
                    }
                    ,SetMode:async function(m){
                        const z=book.zoom;
                        if(m==='m'&&z.mode!=='m') z.k=z.W()/(2*(window.innerWidth||1)); // entering manual keeps the current size
                        if(m==='w') z.k=1;
                        z.mode=m; z.ui();
                        await book.sz(window.innerWidth,window.innerHeight);
                        nav?.UpdButtons?.();
                    }
                    ,Next:function(){const z=book.zoom;return z.SetMode(z.mode==='w'?'h':z.mode==='h'?'m':'w');} // ↔️ → ↕️ → 🔎 → ↔️
                    ,_raf:0
                    ,SetK:function(k){ // absolute manual factor relative to fit width (coalesced to one render per frame)
                        const z=book.zoom;
                        z.k=Math.max(.25,Math.min(8,k));
                        z.mode='m'; z.ui();
                        if(z._raf)return;
                        z._raf=requestAnimationFrame(()=>{z._raf=0;book.sz(window.innerWidth,window.innerHeight).then(()=>nav?.UpdButtons?.());});
                    }
                    ,Scale:function(f){const z=book.zoom,k0=z.mode==='m'?z.k:z.W()/(2*(window.innerWidth||1));z.SetK(k0*f);}
                }
                ,szWH:(w,h)=>{
                    const H=_dBook.clientHeight||window.innerHeight; // the book's own viewport height (the page never scrolls)
                    if(nMt.innerText!='⏶') 
                        _fBook.style.top = (H-h)/2+'px';
                    _fBook.style.width = w+'px';
                    _fBook.style.height = h+'px';
                    const cw=Math.round(w), ch=Math.round(h); // only set when changed – else canvas clears (blink)
                    if(_cBook.width!=cw)_cBook.width=cw;
                    if(_cBook.height!=ch)_cBook.height=ch;
                    if(_cBookWrap){
                        _cBookWrap.style.display=book.pdf?'':'none'; // iframe/external books have no canvas wrapper
                        if(book.pdf){
                            _cBookWrap.style.width=(cw/2)+'px'; _cBookWrap.style.height=ch+'px'; // clip to one language half
                            const wl=_cBookWrap.offsetLeft; // centred sheet → overlays follow it (never widen the scroll area to the full spread)
                            for(const o of [window._dPlay,window._dPage]) if(o){o.style.width=(cw/2)+'px'; o.style.left=wl+'px';}
                        }
                    }
                    book.whole = h <= H; // whole sheet fits → left/right page nav
                    _dBook.style.paddingTop = book.whole ? Math.max(0,(H-h)/2)+'px' : ''; // whole sheet → centered in the middle
                    // zoomed wider than the window: pan horizontally (native scroll) instead of flipping pages
                    const panX=book.zoom.panX();
                    _dBook.style.overflowX=panX?'auto':'';
                    _dBook.style.touchAction=panX?'pan-x pan-y':'';
                    book.hAlign.Scroll();
                }
                ,szW:w=>book.szWH(w,w/book.aRatio)
                ,sz:async (w,h)=>{
                    const z=book.zoom, c=z._center(), W=z.W();
                    z._w=W;
                    book.szWH(W,W/book.aRatio);
                    z._restore(c);
                    if(!z.panX()) _dBook.scrollLeft=0; // not zoomed wider than the window → no horizontal offset
                    z.ui();
                    if(book.pdf) await window.cBook.Width(W,true); // re-render at new size – return promise for load chain
                }
                ,hAlign:{
                    _:true
                    ,L:l=>{
                        const changed=book.hAlign._!==l;
                        book.hAlign._=l;
                        nav.memSet('lang', l);
                        nLg.innerText=l?'🇳🇴':'🇬🇧';
                        book.hAlign.Scroll();
                        _dTocList.innerHTML=''; // invalidate TOC cache (rebuilt with new language on open)
                        if(changed&&_dBook.style.display!=='none')window.music?.Play?.().catch(e=>console.error('[music] Play',e));
                    }
                    ,Load:async()=>{
                        let v=(await nav.memGet('lang', new String(book.hAlign._))=="true") ;
                        if (book.hAlign._!=v)
                            book.hAlign.L(v);
                    }
                    ,Place:()=>{ // PDF: the wrapper clips to one sheet and the canvas slides to the chosen language half; iframe: as before
                        if(book.pdf&&window._cBookWrap) _cBook.style.left=(book.hAlign._?0:-_cBookWrap.offsetWidth)+'px';
                        else _fBook.style.left=(book.hAlign._?0:(_dBook.clientWidth-_fBook.offsetWidth))+'px';
                    }
                    ,Scroll:()=>{
                        if(book.pdf&&window._cBookWrap){
                            const max=Math.max(0,_dBook.scrollWidth-_dBook.clientWidth);
                            _dBook.scrollLeft=book.zoom.panX()?Math.max(0,Math.min(max,_dBook.scrollLeft)):0; // pan only when zoomed wider than the window
                            book.hAlign.Place();
                        }else _dBook.scrollLeft=book.hAlign._?0:_dBook.scrollWidth-_dBook.clientWidth;
                    }
                }
                ,prem:{
                    _:false // true=premium, false=freemium
                    ,ui:(l=book.prem._)=>{ // button-only UI, no re-render / TOC work (used at load, before first paint)
                        nPr.innerText=l?'👑':'🔓';
                        nPr.style.display=(l&&nMt.innerText!='⏶')?'none':'inline'; // premium hides the button outside the open menu
                        return l;
                    }
                    ,L:async l=>{
                        book.prem._=l;
                        nav.memSet('prem', l);
                        book.prem.ui(l);
                        if(_dToc.style.display!='none')_dTocList.innerHTML=await nav.Toc(); // TOC open → rebuild with new mode
                        else _dTocList.innerHTML=''; // invalidate cache → rebuilt on next open
                        if(_dToc.style.display!='none')nFdTxt.value=''; // the box is a filter only in the TOC – clear it there (list was rebuilt unfiltered)
                        nav.UpdButtons();
                        window.cBook&&window.cBook.pdf&&window.cBook.Page(window.cBook.pn, true); // re-render in new mode (PDF must be loaded)
                    }
                    ,Load:async()=>{
                        // Re-validate stored code against server in background (never blocks first view); revoke if over device limit.
                        const code=await nav.memGet('code','');
                        if(!code)return; // no stored code – keep current mode (backward compatible)
                        const r=await nav.StillValid(code); // "still OK?" – rolling window / limit
                        if(r===undefined||r===null)return; // db.js unavailable – don't conclude
                        const ok=r===true||!!(r&&r.ok); // supports old bool and new {ok} object
                        if(ok){if(!book.prem._)book.prem.L(true);return;} // still OK → premium (silent)
                        if(r.reason==='error'||r.reason==='connection'||r.reason==='noconfig')return; // technical failure → keep premium, no PIN
                        if(book.prem._){ // definitively not OK (over limit / expired) → revoke + ask for code again
                            nav.memSet('code',''); // revoke stored code → must re-enter
                            book.prem.L(false);
                            nav.PinOpen();
                        }
                    }
                }
                ,Page:async pn=>{                    
                    nGoTxt.value = pn;
                    await cBook.Page(pn, true);
                }
                ,src:"../LifeDemandedDeath/LifeDemandedDeath.pdf"
                ,srcBase:()=>{ return book.src.replace(/\.pdf$/i,"");} // keep folder (b/...) so sidecars (.jpg/.png) sit next to the book
                ,name:()=>{const p=book.src.split("/");return p.length>2?p[p.length-2]:p[p.length-1].replace(/\.pdf$/i,"")} // nested: identity = parent folder
                ,pn:()=>window.cBook?.pn||1
                ,np:()=>window.cBook?.pdf?Math.max(1,window.cBook.pdf.numPages-4):1 // last 4 pages are template slides – hidden (min 1 for small PDFs)
            };
})();