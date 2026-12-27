/* charts.js — every chart is hand-written SVG. No library, no external font, no network. */
const NS='http://www.w3.org/2000/svg';
function el(tag,attrs,parent){const e=document.createElementNS(NS,tag);for(const k in attrs)e.setAttribute(k,attrs[k]);if(parent)parent.appendChild(e);return e;}
function txt(parent,x,y,s,attrs){const t=el('text',Object.assign({x:x,y:y,'font-size':11,fill:'#9fb0c6'},attrs||{}),parent);t.textContent=s;return t;}
function svgRoot(box,w,h){const s=el('svg',{viewBox:`0 0 ${w} ${h}`,role:'img',direction:'ltr'},box);return s;}
function niceMax(v){if(v<=0)return 1;const p=Math.pow(10,Math.floor(Math.log10(v)));const n=v/p;const m=n<=1?1:n<=2?2:n<=2.5?2.5:n<=5?5:10;return m*p;}
function yAxis(s,x0,y0,h,max,ticks,fmt){for(let i=0;i<=ticks;i++){const v=max*i/ticks;const y=y0-h*i/ticks;el('line',{x1:x0,y1:y,x2:x0+6,y2:y,stroke:'#2a3546'},s);txt(s,x0-6,y+3.5,fmt?fmt(v):Math.round(v),{'text-anchor':'end'});el('line',{x1:x0,y1:y,x2:s.viewBox.baseVal.width-14,y2:y,stroke:'#1b2432','stroke-dasharray':'2 4'},s);}}
function barChart(box,o){
  const w=o.w||640,h=o.h||260,pad={l:46,r:14,t:14,b:o.rot?54:34};
  box.innerHTML='';const s=svgRoot(box,w,h);
  const max=niceMax(Math.max(...o.data.map(d=>d.value))||1);
  yAxis(s,pad.l,pad.t+h-pad.b,h-pad.b,max,4,o.fmt);
  const n=o.data.length,bw=Math.max(8,(w-pad.l-pad.r)/n*0.62);
  o.data.forEach((d,i)=>{
    const cx=pad.l+(w-pad.l-pad.r)*(i+0.5)/n;
    const bh=(d.value/max)*(h-pad.t-pad.b);
    el('rect',{x:cx-bw/2,y:h-pad.b-bh,width:bw,height:Math.max(1,bh),rx:3,fill:d.color||'#f0a03c'},s);
    txt(s,cx,h-pad.b-bh-4,(o.fmt?o.fmt(d.value):d.value),{'text-anchor':'middle',fill:'#e8eef6','font-size':10.5});
    if(o.rot){const t=txt(s,cx+4,h-pad.b+12,d.label,{'text-anchor':'end','font-size':10.5});t.setAttribute('transform',`rotate(-40 ${cx+4} ${h-pad.b+12})`);}
    else txt(s,cx,h-pad.b+14,d.label,{'text-anchor':'middle','font-size':10.5});
  });
  if(o.yLabel)txt(s,12,pad.t+8,o.yLabel,{'font-size':10.5});
  return s;
}
function groupBars(box,o){
  const w=o.w||640,h=o.h||280,pad={l:46,r:14,t:16,b:52};
  box.innerHTML='';const s=svgRoot(box,w,h);
  const all=o.series.flatMap(x=>x.values);const max=niceMax(Math.max(...all,1));
  yAxis(s,pad.l,pad.t+h-pad.b,h-pad.b,max,4,o.fmt);
  const n=o.categories.length,gn=o.series.length,gw=(w-pad.l-pad.r)/n,bw=Math.min(30,gw*0.8/gn);
  o.categories.forEach((c,i)=>{
    const gx=pad.l+gw*i;
    o.series.forEach((se,j)=>{
      const v=se.values[i],bh=(v/max)*(h-pad.t-pad.b);
      const x=gx+gw*0.1+j*(bw+3);
      el('rect',{x:x,y:h-pad.b-bh,width:bw,height:Math.max(1,bh),rx:2,fill:se.color},s);
      txt(s,x+bw/2,h-pad.b-bh-3,(o.fmt?o.fmt(v):v),{'text-anchor':'middle','font-size':9.5,fill:'#dfe9f5'});
    });
    txt(s,gx+gw/2,h-pad.b+14,c,{'text-anchor':'middle','font-size':10.5});
  });
  let lx=pad.l;
  o.series.forEach(se=>{el('rect',{x:lx,y:h-18,width:10,height:10,rx:2,fill:se.color},s);txt(s,lx+15,h-9,se.name,{'font-size':10.5});lx+=130;});
  return s;
}
function lineChart(box,o){
  const w=o.w||640,h=o.h||270,pad={l:46,r:14,t:16,b:40};
  box.innerHTML='';const s=svgRoot(box,w,h);
  const all=o.series.flatMap(x=>x.points.map(p=>p.y));
  const ymax=niceMax(Math.max(...all,1)),ymin=o.zero?0:Math.min(...all);
  const y0=pad.t+h-pad.b;
  for(let i=0;i<=4;i++){const y=y0-(h-pad.t-pad.b)*i/4;const v=ymin+(ymax-ymin)*i/4;
    el('line',{x1:pad.l,y1:y,x2:w-pad.r,y2:y,stroke:'#1b2432','stroke-dasharray':'2 4'},s);
    txt(s,pad.l-6,y+3.5,o.fmt?o.fmt(v):Math.round(v),{'text-anchor':'end'});}
  const xs=o.series[0].points.map(p=>p.x);const xmin=Math.min(...xs),xmax=Math.max(...xs);
  o.series.forEach(se=>{
    const pts=se.points.map(p=>{
      const x=pad.l+(w-pad.l-pad.r)*((p.x-xmin)/((xmax-xmin)||1));
      const y=y0-(h-pad.t-pad.b)*((p.y-ymin)/((ymax-ymin)||1));
      return [x,y];
    });
    el('polyline',{points:pts.map(p=>p.join(',')).join(' '),fill:'none',stroke:se.color,'stroke-width':2,'stroke-linejoin':'round'},s);
    if(se.dots!==false)pts.forEach(p=>el('circle',{cx:p[0],cy:p[1],r:2.2,fill:se.color},s));
  });
  const ticks=o.xTicks||6;
  for(let i=0;i<=ticks;i++){const x=pad.l+(w-pad.l-pad.r)*i/ticks;const v=xmin+(xmax-xmin)*i/ticks;
    txt(s,x,y0+14,o.xfmt?o.xfmt(v):Math.round(v),{'text-anchor':'middle','font-size':10});}
  let lx=pad.l;o.series.forEach(se=>{el('rect',{x:lx,y:2,width:10,height:10,rx:2,fill:se.color},s);txt(s,lx+15,11,se.name,{'font-size':10.5});lx+=150;});
  return s;
}
function scatter(box,o){
  const w=o.w||640,h=o.h||300,pad={l:52,r:18,t:16,b:44};
  box.innerHTML='';const s=svgRoot(box,w,h);
  const xmax=niceMax(Math.max(...o.points.map(p=>p.x))),ymax=niceMax(Math.max(...o.points.map(p=>p.y)));
  const x0=pad.l,y0=pad.t+h-pad.b;
  for(let i=0;i<=4;i++){const y=y0-(h-pad.t-pad.b)*i/4;el('line',{x1:x0,y1:y,x2:w-pad.r,y2:y,stroke:'#1b2432','stroke-dasharray':'2 4'},s);
    txt(s,x0-6,y+3.5,o.yfmt?o.yfmt(ymax*i/4):Math.round(ymax*i/4),{'text-anchor':'end'});}
  for(let i=0;i<=4;i++){const x=x0+(w-pad.l-pad.r)*i/4;txt(s,x,y0+14,o.xfmt?o.xfmt(xmax*i/4):Math.round(xmax*i/4),{'text-anchor':'middle','font-size':10});}
  el('line',{x1:x0,y1:y0,x2:w-pad.r,y2:y0,stroke:'#2a3546'},s);
  o.points.forEach(p=>{
    const x=x0+(w-pad.l-pad.r)*(p.x/xmax),y=y0-(h-pad.t-pad.b)*(p.y/ymax);
    el('circle',{cx:x,cy:y,r:p.r||3.6,fill:p.color||'#3fa9f5',opacity:.9},s);
    if(p.label)txt(s,x+4,y-4,p.label,{'font-size':9.5,fill:'#9fb0c6'});
  });
  txt(s,w-pad.r,(h-6),o.xLabel||'',{'text-anchor':'end','font-size':10.5});
  txt(s,10,12,o.yLabel||'',{'font-size':10.5});
  return s;
}
function heatRows(box,o){
  /* o.rows=[{label, cells:[{v,label}], max}] */
  const w=o.w||640,rowH=26,lw=o.lw||96;
  const h=o.rows.length*rowH+30;
  box.innerHTML='';const s=svgRoot(box,w,h);
  const n=o.rows[0].cells.length,cw=(w-lw-8)/n;
  o.rows[0].cells.forEach((c,i)=>txt(s,lw+cw*(i+0.5),12,c.label,{'text-anchor':'middle','font-size':10}));
  o.rows.forEach((r,ri)=>{
    txt(s,lw-6,26+ri*rowH+15,r.label,{'text-anchor':'end','font-size':10.5});
    r.cells.forEach((c,ci)=>{
      const t=r.max?c.v/r.max:0;
      const col=c.color||(c.v>=0?`rgba(67,192,122,${0.12+0.75*Math.min(1,t)})`:`rgba(226,87,76,${0.12+0.75*Math.min(1,-t)})`);
      el('rect',{x:lw+cw*ci+1,y:20+ri*rowH,width:cw-2,height:rowH-4,rx:3,fill:col},s);
      txt(s,lw+cw*(ci+0.5),20+ri*rowH+15,c.txt,{'text-anchor':'middle','font-size':10,fill:'#0d1117','font-weight':'600'});
    });
  });
  return s;
}
