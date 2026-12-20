/* GrainTrust prototype — shared helpers: icons, status bar, navigation, grain overlays */
(function(){
const P={
 back:'<path d="M19 12H5.5M11.5 5.5L5 12l6.5 6.5"/>',
 close:'<path d="M6 6l12 12M18 6L6 18"/>',
 check:'<path d="M5 12.6l4.6 4.6L19 7.4"/>',
 chev:'<path d="M9.5 6l6 6-6 6"/>',
 flag:'<path d="M6 21V4.2M6 4.5h11.2l-2.3 4 2.3 4H6"/>',
 flask:'<path d="M9.3 3h5.4M10 3v6.3L4.7 18a2 2 0 0 0 1.7 3h11.2a2 2 0 0 0 1.7-3L14 9.3V3M7.4 15h9.2"/>',
 camera:'<path d="M4 9a2.5 2.5 0 0 1 2.5-2.5h1.3l1.4-2.1h5.6l1.4 2.1h1.3A2.5 2.5 0 0 1 20 9v7.5a2.5 2.5 0 0 1-2.5 2.5h-11A2.5 2.5 0 0 1 4 16.5z"/><circle cx="12" cy="12.6" r="3.4"/>',
 cloudoff:'<path d="M8.2 7.6A5.4 5.4 0 0 1 17 10a4.1 4.1 0 0 1 2.6 6.9M16.6 18.5H7a4 4 0 0 1-1.4-7.7M4 4l16 16"/>',
 share:'<circle cx="17.5" cy="5.5" r="2.5"/><circle cx="6.5" cy="12" r="2.5"/><circle cx="17.5" cy="18.5" r="2.5"/><path d="M8.7 10.7l6.6-3.9M8.7 13.3l6.6 3.9"/>',
 download:'<path d="M12 4v11M7.5 10.5L12 15l4.5-4.5M5 19.5h14"/>',
 doc:'<path d="M7 3h7l5 5v11a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2zM14 3v5h5M9 13h6M9 17h6"/>',
 grain:'<ellipse cx="12" cy="12" rx="4" ry="9" transform="rotate(38 12 12)"/>',
 map:'<ellipse cx="7.5" cy="8" rx="2" ry="4.6" transform="rotate(-30 7.5 8)"/><ellipse cx="16.5" cy="8.5" rx="2" ry="4.6" transform="rotate(40 16.5 8.5)"/><ellipse cx="11.5" cy="17" rx="2" ry="4.6" transform="rotate(75 11.5 17)"/>',
 lock:'<path d="M7.5 11V8a4.5 4.5 0 0 1 9 0v3"/><rect x="5" y="11" width="14" height="10" rx="2.6"/>',
 shield:'<path d="M12 3l7 2.8v5.4c0 4.500-2.9 8-7 9.800-4.100-1.800-7-5.300-7-9.800V5.800z"/><path d="M8.8 12.2l2.300 2.300 4.200-4.400"/>',
 info:'<circle cx="12" cy="12" r="9"/><path d="M12 11v5.500M12 7.500v.3"/>',
 sun:'<circle cx="12" cy="12" r="3.8"/><path d="M12 2.8V5M12 19v2.2M2.800 12H5M19 12h2.200M5.500 5.500l1.600 1.600M16.900 16.900l1.600 1.600M5.500 18.500l1.600-1.600M16.900 7.100l1.600-1.600"/>',
 level:'<rect x="3" y="8" width="18" height="8" rx="4"/><circle cx="12" cy="12" r="2"/><path d="M8 8v8M16 8v8"/>',
 ruler:'<rect x="3" y="8" width="18" height="8" rx="1.6"/><path d="M7 8v3M11 8v4M15 8v3"/>',
 space:'<ellipse cx="6.5" cy="12" rx="2.2" ry="5.500"/><ellipse cx="17.500" cy="12" rx="2.200" ry="5.500"/><path d="M10.500 12h3"/>',
 home:'<path d="M4 11l8-6.5 8 6.500v7.500a1.500 1.500 0 0 1-1.500 1.500H5.500A1.500 1.500 0 0 1 4 18.500z"/><path d="M9.500 20v-5.500h5V20"/>',
 history:'<path d="M4.5 12a7.500 7.500 0 1 0 2.300-5.400L4.500 8.800M4.500 4.800v4h4M12 8v4.300l3 1.800"/>',
 settings:'<path d="M4 7.500h9M18.500 7.500H20M4 16.500h1.500M11 16.500h9"/><circle cx="15.800" cy="7.500" r="2.400"/><circle cx="8.200" cy="16.500" r="2.400"/>',
 bolt:'<path d="M13 3L5.500 13.500H11L10 21l8.500-10.500H13z"/>',
 hash:'<path d="M9.500 4l-2 16M16.500 4l-2 16M4.500 9H20M4 15h15.500"/>',
 help:'<circle cx="12" cy="12" r="9"/><path d="M9.500 9.300a2.600 2.600 0 1 1 3.700 2.400c-.8.400-1.200 1-1.200 1.900M12 16.800v.2"/>',
 table:'<rect x="4" y="5" width="16" height="14" rx="2"/><path d="M4 10h16M4 14.500h16M10 5v14"/>',
 plus:'<path d="M12 5v14M5 12h14"/>',
 link:'<path d="M10 14a4.2 4.2 0 0 0 6 0l3-3a4.2 4.2 0 0 0-6-6l-1.2 1.2"/><path d="M14 10a4.2 4.2 0 0 0-6 0l-3 3a4.2 4.2 0 0 0 6 6l1.200-1.200"/>',
 phone:'<rect x="6.5" y="2.5" width="11" height="19" rx="2.800"/><path d="M10.500 18.300h3"/>',
 pen:'<path d="M4 20l1-4.500L16.500 4a2.100 2.100 0 0 1 3 3L8 18.500z"/><path d="M14.500 6l3 3"/>',
 eyeoff:'<path d="M4 4l16 16M9.900 5.800A9.600 9.600 0 0 1 12 5.500c5 0 8.500 4.300 9.500 6.500a12.500 12.500 0 0 1-2.700 3.600M6.300 7.700A12.300 12.300 0 0 0 2.500 12c1 2.200 4.500 6.500 9.500 6.500a9.300 9.300 0 0 0 3.800-.8"/><path d="M9.900 10a3 3 0 0 0 4.100 4.200"/>',
 layers:'<path d="M12 3.500l8.500 4.500-8.500 4.500L3.500 8z"/><path d="M3.500 12.200l8.500 4.500 8.500-4.500M3.500 16.200l8.500 4.500 8.500-4.500" opacity=".55"/>',
 send:'<path d="M20.500 3.500L3.500 10.500l6.500 3 3 6.500z"/><path d="M20.500 3.500L10 13.500"/>',
 refresh:'<path d="M19.500 12a7.500 7.500 0 1 1-2.300-5.400l2.300 2.200M19.500 4.800v4h-4"/>',
 cpu:'<rect x="6" y="6" width="12" height="12" rx="2.5"/><path d="M10 3.500V6M14 3.500V6M10 18v2.500M14 18v2.500M3.500 10H6M3.500 14H6M18 10h2.500M18 14h2.500"/>'
};
function icons(root){(root||document).querySelectorAll('[data-i]').forEach(e=>{
  const n=e.getAttribute('data-i');const s=document.createElementNS('http://www.w3.org/2000/svg','svg');
  s.setAttribute('viewBox','0 0 24 24');s.setAttribute('class','i '+(e.getAttribute('class')||''));s.innerHTML=P[n]||'';
  if(e.getAttribute('style'))s.setAttribute('style',e.getAttribute('style'));e.replaceWith(s);});}
function chrome(){
  document.querySelectorAll('.sb').forEach(sb=>{
    const t=sb.getAttribute('data-t')||'10:42',off=sb.hasAttribute('data-off');
    const wifi=off
      ?'<svg width="17" height="14" viewBox="0 0 17 14"><path d="M8.5 13L.8 4.2a11.3 11.3 0 0 1 15.400 0z" fill="currentColor" opacity=".28"/><path d="M2.500 1.500l12 11.500" stroke="currentColor" stroke-width="1.500" stroke-linecap="round"/></svg>'
      :'<svg width="17" height="14" viewBox="0 0 17 14"><path d="M8.5 13L.8 4.2a11.3 11.3 0 0 1 15.400 0z" fill="currentColor"/></svg>';
    sb.innerHTML='<span class="num">'+t+'<i style="font-style:normal;font-size:9.5px;font-weight:560;opacity:.5;margin-left:9px;letter-spacing:.02em">Illustrative mock-up</i></span><span class="r">'+wifi+
      '<svg width="15" height="14" viewBox="0 0 15 14"><path d="M14 1v12H1z" fill="currentColor" opacity="'+(off?'.28':'1')+'"/></svg>'+
      '<svg width="12" height="15" viewBox="0 0 12 15" style="margin-left:1px"><path d="M4 0h4v1.600h1.500A1.500 1.500 0 0 1 11 3.100v10.400A1.500 1.500 0 0 1 9.500 15h-7A1.500 1.500 0 0 1 1 13.500V3.100a1.500 1.500 0 0 1 1.500-1.500H4z" fill="currentColor" opacity=".3"/><path d="M1 6h10v7.500A1.500 1.500 0 0 1 9.500 15h-7A1.500 1.500 0 0 1 1 13.500z" fill="currentColor"/></svg></span>';
  });
  document.querySelectorAll('.screen').forEach(s=>{if(!s.querySelector('.gb')){const g=document.createElement('div');g.className='gb';s.appendChild(g);}});
}
function nav(){
  document.addEventListener('click',e=>{const t=e.target.closest('[data-go]');if(!t)return;location.href=t.getAttribute('data-go')+location.hash;});
}
const COL={c:'#3C8D5A',o:'#3F6FB5',f:'#2A2A2A',u:'#D2443B'};
/* SVG overlay of grains. opts.mode: 'outline' (segmentation) | 'class' (predicted-class tint) */
function grainSVG(svg,opts){
  const G=window.GT;svg.setAttribute('viewBox','0 0 '+G.W+' '+G.H);svg.setAttribute('preserveAspectRatio','xMidYMid slice');
  let h='';
  G.grains.forEach(g=>{
    const [id,x,y,a,L,W,p]=g;if(opts.filter&&!opts.filter(g))return;
    const rx=(L/2+3).toFixed(1),ry=(W/2+3).toFixed(1);
    const base='<ellipse data-id="'+id+'" cx="'+x+'" cy="'+y+'" rx="'+rx+'" ry="'+ry+'" transform="rotate('+a+' '+x+' '+y+')" vector-effect="non-scaling-stroke" ';
    if(opts.mode==='outline') h+=base+'fill="rgba(120,230,165,.16)" stroke="#8DF0B6" stroke-width="1"/>';
    else if(p==='b') h+=base+'fill="rgba(255,255,255,.05)" stroke="#D7DCD8" stroke-width="1.2" stroke-dasharray="3 2.2"/>';
    else if(p==='f') h+=base+'fill="rgba(42,42,42,.88)" stroke="#F6F2E4" stroke-width="1.4"/>';
    else h+=base+'fill="'+COL[p]+'" fill-opacity=".66" stroke="'+COL[p]+'" stroke-width="1.2"/>';
  });
  svg.innerHTML=h;
}
window.GTUI={icons,grainSVG,COL};
function hs(){const out=[...document.querySelectorAll('[data-hs]')].map(e=>{const r=e.getBoundingClientRect(),cs=getComputedStyle(e),a=k=>e.hasAttribute(k)?e.getAttribute(k):undefined;
  return {l:a('data-hs'),r:[r.left,r.top,r.width,r.height].map(v=>Math.round(v*10)/10),br:Math.round(Math.min(parseFloat(cs.borderTopLeftRadius)||0,r.height/2)),
    go:(a('data-go')||'').replace('.html','')||undefined,back:a('data-back'),toast:a('data-toast'),info:a('data-info'),stay:e.hasAttribute('data-stay')||undefined,grains:e.hasAttribute('data-grains')||undefined};});
  const card={};['sdot','scls','sid','crop','cam','camlab','k1','v1','v2','v3','v4','ver','vtxt'].forEach(k=>{const e=document.getElementById(k);if(e){const r=e.getBoundingClientRect();card[k]=[r.left,r.top,r.width,r.height].map(v=>Math.round(v*10)/10);}});
  document.documentElement.setAttribute('data-hsjson',JSON.stringify(out));document.documentElement.setAttribute('data-cardjson',JSON.stringify(card));}
document.addEventListener('DOMContentLoaded',()=>{icons();chrome();nav();if(location.hash==='#hs')hs();
  if(window.parent!==window)try{parent.postMessage({gt:location.pathname.split('/').pop()},'*');}catch(e){}});
})();
