/*
 * Hat outline and H/T/P/F hierarchy data. Base coordinates and placements are
 * transcribed from Craig S. Kaplan's isohedral/hatviz geometry.js and hat.js.
 * The n-super construction follows the same edge-matching substitution.
 */
(function(){
  const hexVertices=[[0,0],[-1,-1],[0,-2],[2,-2],[2,-1],[4,-2],[5,-1],[4,0],[3,0],[2,2],[0,3],[0,2],[-1,2]];
  const points=hexVertices.map(([q,r])=>({q,r,x:q+r/2,y:Math.sqrt(3)*r/2}));
  const edges=points.map((p,i)=>{const n=points[(i+1)%points.length],dq=n.q-p.q,dr=n.r-p.r;return{from:i,to:(i+1)%points.length,length:Math.hypot(dq+dr/2,Math.sqrt(3)*dr/2)};});
  const twiceArea=points.reduce((s,p,i)=>{const n=points[(i+1)%points.length];return s+p.x*n.y-n.x*p.y;},0);
  const hatArea=Math.abs(twiceArea)/2;
  window.HAT_SHAPE={hexVertices,points,edges,area:hatArea,kiteArea:Math.sqrt(3)};

  const h=Math.sqrt(3)/2;
  const apply=(M,p)=>({x:M[0]*p.x+M[1]*p.y+M[2],y:M[3]*p.x+M[4]*p.y+M[5]});
  const multiply=(A,B)=>[A[0]*B[0]+A[1]*B[3],A[0]*B[1]+A[1]*B[4],A[0]*B[2]+A[1]*B[5]+A[2],A[3]*B[0]+A[4]*B[3],A[3]*B[1]+A[4]*B[4],A[3]*B[2]+A[4]*B[5]+A[5]];
  const inverse=M=>{const d=M[0]*M[4]-M[1]*M[3];return[M[4]/d,-M[1]/d,(M[1]*M[5]-M[2]*M[4])/d,-M[3]/d,M[0]/d,(M[2]*M[3]-M[0]*M[5])/d];};
  const segment=(p,q)=>[q.x-p.x,p.y-q.y,p.x,q.y-p.y,q.x-p.x,p.y];
  const match=(p1,q1,p2,q2)=>multiply(segment(p2,q2),inverse(segment(p1,q1)));
  const translate=(x,y)=>[1,0,x,0,1,y],scale=(x,y)=>[x,0,0,0,y,0];
  const add=(a,b)=>({x:a.x+b.x,y:a.y+b.y}),sub=(a,b)=>({x:a.x-b.x,y:a.y-b.y});
  const rotate=(p,a)=>({x:p.x*Math.cos(a)-p.y*Math.sin(a),y:p.x*Math.sin(a)+p.y*Math.cos(a)});
  const rotateAbout=(center,a,p)=>add(center,rotate(sub(p,center),a));
  const intersect=(a,b,c,d)=>{const den=(d.y-c.y)*(b.x-a.x)-(d.x-c.x)*(b.y-a.y),u=((d.x-c.x)*(a.y-c.y)-(d.y-c.y)*(a.x-c.x))/den;return{x:a.x+u*(b.x-a.x),y:a.y+u*(b.y-a.y)};};
  const hat=points.map(p=>({x:p.x,y:p.y}));

  const H=[{x:0,y:0},{x:4,y:0},{x:4.5,y:h},{x:2.5,y:5*h},{x:1.5,y:5*h},{x:-.5,y:h}];
  const T=[{x:0,y:0},{x:3,y:0},{x:1.5,y:3*h}];
  const P=[{x:0,y:0},{x:4,y:0},{x:3,y:2*h},{x:-1,y:2*h}];
  const F=[{x:0,y:0},{x:3,y:0},{x:3.5,y:h},{x:3,y:2*h},{x:-1,y:2*h}];
  const hA=match(hat[5],hat[7],H[5],H[0]),hB=match(hat[9],hat[11],H[1],H[2]),hC=match(hat[5],hat[7],H[3],H[4]);
  const hD=multiply(translate(2.5,h),multiply([-.5,-h,0,h,-.5,0],scale(.5,-.5)));
  const pA=[.5,0,1.5,0,.5,h],pB=multiply(translate(0,2*h),multiply([.5,h,0,-h,.5,0],scale(.5,.5)));
  const fA=[.5,0,1.5,0,.5,h],fB=multiply(translate(0,2*h),multiply([.5,h,0,-h,.5,0],scale(.5,.5)));
  const base={
    H:{type:'H',level:0,outline:H,children:[{type:'Hat',matrix:hA},{type:'Hat',matrix:hB},{type:'Hat',matrix:hC},{type:'Hat',matrix:hD}]},
    T:{type:'T',level:0,outline:T,children:[{type:'Hat',matrix:[.5,0,.5,0,.5,h]}]},
    P:{type:'P',level:0,outline:P,children:[{type:'Hat',matrix:pA},{type:'Hat',matrix:pB}]},
    F:{type:'F',level:0,outline:F,children:[{type:'Hat',matrix:fA},{type:'Hat',matrix:fB}]}
  };

  function constructPatch(source){
    const rules=[['H'],[0,0,'P',2],[1,0,'H',2],[2,0,'P',2],[3,0,'H',2],[4,4,'P',2],[0,4,'F',3],[2,4,'F',3],[4,1,3,2,'F',0],[8,3,'H',0],[9,2,'P',0],[10,2,'H',0],[11,4,'P',2],[12,0,'H',2],[13,0,'F',3],[14,2,'F',1],[15,3,'H',4],[8,2,'F',1],[17,3,'H',0],[18,2,'P',0],[19,2,'H',2],[20,4,'F',3],[20,0,'P',2],[22,0,'H',2],[23,4,'F',3],[23,0,'F',3],[16,0,'P',2],[9,4,0,2,'T',2],[4,0,'F',3]];
    const patch={children:[]};
    for(const r of rules){
      if(r.length===1){patch.children.push({type:r[0],definition:source[r[0]],matrix:[1,0,0,0,1,0]});continue;}
      let P0,Q0,type,edge;
      if(r.length===4){const old=patch.children[r[0]],outline=old.definition.outline;P0=apply(old.matrix,outline[(r[1]+1)%outline.length]);Q0=apply(old.matrix,outline[r[1]]);type=r[2];edge=r[3];}
      else{const a=patch.children[r[0]],b=patch.children[r[2]];P0=apply(b.matrix,b.definition.outline[r[3]]);Q0=apply(a.matrix,a.definition.outline[r[1]]);type=r[4];edge=r[5];}
      const target=source[type],outline=target.outline,matrix=match(outline[edge],outline[(edge+1)%outline.length],P0,Q0);patch.children.push({type,definition:target,matrix});
    }
    return patch;
  }
  function makeSuper(type,outline,indices,patch,level){
    const children=indices.map(i=>({...patch.children[i]})),cx=outline.reduce((s,p)=>s+p.x,0)/outline.length,cy=outline.reduce((s,p)=>s+p.y,0)/outline.length,shift=translate(-cx,-cy);
    return{type,level,outline:outline.map(p=>({x:p.x-cx,y:p.y-cy})),children:children.map(c=>({...c,matrix:multiply(shift,c.matrix)}))};
  }
  function nextSuperSet(source,level){
    const patch=constructPatch(source),pt=(i,j)=>apply(patch.children[i].matrix,patch.children[i].definition.outline[j]);
    const bps1=pt(8,2),bps2=pt(21,2),rbps=rotateAbout(bps1,-2*Math.PI/3,bps2),p72=pt(7,2),p252=pt(25,2),llc=intersect(bps1,rbps,pt(6,2),p72);
    let w=sub(pt(6,2),llc);const hOutline=[llc,bps1];w=rotate(w,-Math.PI/3);hOutline.push(add(hOutline[1],w),pt(14,2));w=rotate(w,-Math.PI/3);hOutline.push(sub(hOutline[3],w),pt(6,2));
    const pOutline=[p72,add(p72,sub(bps1,llc)),bps1,llc],fOutline=[bps2,pt(24,2),pt(25,0),p252,add(p252,sub(llc,bps1))];
    const aaa=hOutline[2],bbb=add(hOutline[1],sub(hOutline[4],hOutline[5])),ccc=rotateAbout(bbb,-Math.PI/3,aaa),tOutline=[bbb,ccc,aaa];
    return{
      H:makeSuper('H',hOutline,[0,9,16,27,26,6,1,8,10,15],patch,level),
      T:makeSuper('T',tOutline,[11],patch,level),
      P:makeSuper('P',pOutline,[7,2,3,4,28],patch,level),
      F:makeSuper('F',fOutline,[21,20,22,23,24,25],patch,level)
    };
  }
  function leafHats(meta,parentMatrix=[1,0,0,0,1,0],path=[]){
    const out=[];
    if(meta.level===0){meta.children.forEach((hat,i)=>out.push({matrix:multiply(parentMatrix,hat.matrix),path:[...path,i],hatType:hat.type}));return out;}
    meta.children.forEach((child,i)=>out.push(...leafHats(child.definition,multiply(parentMatrix,child.matrix),[...path,i])));
    return out;
  }
  function centerChildren(meta){
    const hats=leafHats(meta),centers=hats.map(hat=>{const poly=points.map(p=>apply(hat.matrix,p));return poly.reduce((a,p)=>({x:a.x+p.x/poly.length,y:a.y+p.y/poly.length}),{x:0,y:0});}),mean=centers.reduce((a,p)=>({x:a.x+p.x/centers.length,y:a.y+p.y/centers.length}),{x:0,y:0});
    const records=meta.children.map((child,index)=>{const sourceIndex=child.sourceIndex??index,childHats=child.definition?leafHats(child.definition,child.matrix):[{matrix:child.matrix}],childCenters=childHats.map(hat=>{const poly=points.map(p=>apply(hat.matrix,p));return poly.reduce((a,p)=>({x:a.x+p.x/poly.length,y:a.y+p.y/poly.length}),{x:0,y:0});}),center=childCenters.reduce((a,p)=>({x:a.x+p.x/childCenters.length,y:a.y+p.y/childCenters.length}),{x:0,y:0});return{child:{...child,sourceIndex},distance:(center.x-mean.x)**2+(center.y-mean.y)**2,sourceIndex};});
    records.sort((a,b)=>a.distance-b.distance||b.sourceIndex-a.sourceIndex);meta.children=records.map((r,slot)=>({...r.child,slot}));
  }
  function mainHatFor(meta){const hats=leafHats(meta).map(hat=>{const polygon=points.map(p=>apply(hat.matrix,p)),center=polygon.reduce((s,p)=>({x:s.x+p.x/polygon.length,y:s.y+p.y/polygon.length}),{x:0,y:0});return{...hat,center};});const mean=hats.reduce((s,x)=>({x:s.x+x.center.x/hats.length,y:s.y+x.center.y/hats.length}),{x:0,y:0});let best;for(const hat of hats){const distance=(hat.center.x-mean.x)**2+(hat.center.y-mean.y)**2;if(!best||distance<best.distance)best={path:hat.path,center:hat.center,distance};}return{...best,meanCenter:mean};}
  const levels=[base];
  for(const level of levels)for(const meta of Object.values(level)){centerChildren(meta);meta.mainHat=mainHatFor(meta);}
  for(let n=1;n<=3;n++){const level=nextSuperSet(levels[n-1],n);for(const meta of Object.values(level)){centerChildren(meta);meta.mainHat=mainHatFor(meta);}levels.push(level);}
  window.HAT_METATILES=base;
  window.HAT_SUPERTILE_LEVELS=levels;
  window.HAT_SUPERTILES=levels[1];
  window.HAT_AFFINE={apply,multiply,inverse};
  window.HAT_LEAF_HATS=leafHats;
})();
