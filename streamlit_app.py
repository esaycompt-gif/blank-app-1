import streamlit as st

st.set_page_config(
    page_title="Studio Pro",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
header[data-testid="stHeader"], footer, #MainMenu {display:none !important;}
.stApp, [data-testid="stAppViewContainer"] {background:#282828 !important;}
.block-container {padding:0 !important; max-width:100% !important;}
[data-testid="stVerticalBlock"] {gap:0 !important;}
iframe {border:0 !important; display:block;}
</style>
""",
    unsafe_allow_html=True,
)

EDITOR_HTML = r'''<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Pacifico&family=Lobster&family=Oswald:wght@500&family=Montserrat:wght@700&family=Permanent+Marker&display=swap" rel="stylesheet">
<style>
:root{--bg:#282828;--p:#3c3c3c;--ph:#2f2f2f;--bd:#1b1b1b;--tx:#d8d8d8;--mu:#9a9a9a;--ac:#2d8ceb}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0;height:100%;background:var(--bg);color:var(--tx);font:12px/1.3 system-ui,"Segoe UI",Arial,sans-serif;overflow:hidden;-webkit-user-select:none;user-select:none}
#app{display:flex;flex-direction:column;height:100%}
button,select,input,textarea{font:inherit;color:var(--tx)}
button{background:#4b4b4b;border:1px solid #2a2a2a;border-radius:4px;padding:6px 10px}
button:active{background:#5a5a5a}
select,input[type=number],input[type=text],textarea{background:#2a2a2a;border:1px solid #1b1b1b;border-radius:3px;padding:5px;min-width:0}
textarea{width:100%;resize:vertical;-webkit-user-select:text;user-select:text}
input[type=range]{accent-color:var(--ac);min-width:0}
input[type=color]{width:34px;height:26px;padding:0;border:1px solid #111;background:none}
#menubar{display:flex;align-items:center;gap:2px;height:34px;background:var(--ph);border-bottom:1px solid var(--bd);overflow-x:auto;white-space:nowrap;padding:0 4px;flex:none}
#menubar button{background:none;border:0;padding:7px 10px}
#menubar button:hover{background:#4a4a4a}
.brand{background:#001e36;color:#31a8ff;font-weight:700;padding:3px 7px;border-radius:3px;margin-right:6px}
#optbar{height:40px;background:var(--p);border-bottom:1px solid var(--bd);display:flex;align-items:center;padding:0 8px;overflow-x:auto;white-space:nowrap;flex:none}
.grp{display:none;align-items:center;gap:12px}
.grp.show{display:flex}
.mu{color:var(--mu)}
label{display:flex;align-items:center;gap:6px;margin:4px 0}
label>span{min-width:62px}
#optbar label{margin:0}
#optbar label>span{min-width:0}
label>input[type=range]{flex:1}
label b{min-width:34px;text-align:right;font-weight:400;color:var(--mu)}
label.ck{gap:4px}
#main{flex:1;display:flex;min-height:0}
#tools{width:48px;background:var(--p);border-right:1px solid var(--bd);display:flex;flex-direction:column;align-items:center;gap:3px;padding:6px 0;overflow-y:auto;flex:none}
.tb{width:40px;height:36px;border:0;border-radius:4px;background:none;font-size:18px;padding:0}
.tb.on{background:#1f6fc5}
.sw{position:relative;width:38px;height:38px;margin-top:8px;flex:none}
.sw input{position:absolute;width:24px;height:24px;border:1px solid #fff}
#fgc{left:0;top:0;z-index:2}
#bgc2{right:0;bottom:0}
#center{flex:1;display:flex;flex-direction:column;min-width:0}
#tab{height:26px;background:var(--ph);border-bottom:1px solid var(--bd);padding:6px 12px;font-size:11px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex:none}
#vp{flex:1;overflow:auto;display:flex;padding:20px;background:var(--bg);min-height:0}
#stage{margin:auto;flex:none;position:relative;touch-action:none;box-shadow:0 0 0 1px #000,0 6px 24px #0008;background:repeating-conic-gradient(#cfcfcf 0 25%,#fff 0 50%) 0 0/16px 16px}
#stage canvas{position:absolute;left:0;top:0}
#ov{pointer-events:none}
#status{height:28px;background:var(--ph);border-top:1px solid var(--bd);display:flex;align-items:center;gap:8px;padding:0 8px;font-size:11px;flex:none;white-space:nowrap;overflow:hidden}
#status button{padding:2px 9px}
#right{width:272px;background:var(--p);border-left:1px solid var(--bd);overflow-y:auto;flex:none}
details>summary{background:var(--ph);padding:8px 10px;font-weight:600;border-bottom:1px solid var(--bd);cursor:pointer}
.pad{padding:8px 10px;border-bottom:1px solid var(--bd)}
#layers{background:#2a2a2a;border:1px solid #1b1b1b;max-height:230px;overflow-y:auto;min-height:70px}
.ly{display:flex;align-items:center;gap:6px;padding:4px 6px;border-bottom:1px solid #1b1b1b}
.ly.sel{background:#1f5da8}
.ly .eye{width:20px;text-align:center}
.ly canvas{width:36px;height:36px;border:1px solid #111;flex:none}
.ly .nm{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.lbtns{display:flex;gap:4px;margin-top:6px}
.lbtns button{flex:1;padding:6px 0}
#pal{display:flex;flex-wrap:wrap;gap:5px}
#pal i{width:26px;height:26px;border:1px solid #111;border-radius:3px;display:block}
#dd{display:none;position:fixed;z-index:99;background:#303030;border:1px solid #111;min-width:210px;box-shadow:0 6px 20px #000a;max-height:75%;overflow-y:auto}
#dd div{padding:10px 14px}
#dd div:hover{background:#1f6fc5}
#dd hr{border:0;border-top:1px solid #111;margin:2px 0}
#modal{display:none;position:fixed;inset:0;background:#000a;z-index:100;align-items:center;justify-content:center}
#mbox{background:var(--p);border:1px solid #000;border-radius:6px;width:min(92vw,360px);max-height:90%;overflow:auto;box-shadow:0 10px 40px #000}
#mbox h3{margin:0;padding:10px 14px;background:var(--ph);font-size:13px}
.mb{padding:10px 14px}
.mf{display:flex;gap:8px;justify-content:flex-end;padding:10px 14px}
.pri{background:#1f6fc5;border-color:#14508f}
#toast{position:fixed;left:50%;top:80px;transform:translateX(-50%);background:#000c;color:#fff;padding:8px 14px;border-radius:6px;z-index:120;display:none;max-width:90vw}
#pbtn{display:none;position:fixed;right:12px;bottom:44px;z-index:30;width:48px;height:48px;border-radius:50%;background:#1f6fc5;color:#fff;border:0;font-size:20px;align-items:center;justify-content:center;box-shadow:0 2px 10px #000a;padding:0}
@media(max-width:760px){
 #right{position:fixed;left:0;right:0;bottom:0;width:auto;height:58%;z-index:20;display:none;border-top:2px solid #000}
 #right.open{display:block}
 #pbtn{display:flex}
 #vp{padding:8px}
}
</style></head><body>
<div id="app">
 <div id="menubar"></div>
 <div id="optbar">
  <div class="grp" data-t="move"><label class="ck"><input type="checkbox" id="oAuto" checked>Sélection auto</label><span class="mu">Glissez pour déplacer le calque</span></div>
  <div class="grp" data-t="brush eraser"><label><span>Taille</span><input type="range" id="oSize" min="1" max="300" value="24"><b></b></label></div>
  <div class="grp" data-t="bucket"><label><span>Tolérance</span><input type="range" id="oTol" min="0" max="128" value="32"><b></b></label></div>
  <div class="grp" data-t="rect ellipse line"><label class="ck"><input type="checkbox" id="oFill" checked>Remplir</label><label class="ck"><input type="checkbox" id="oStroke">Contour</label><label><span>Épaisseur</span><input type="range" id="oSw" min="1" max="60" value="6"><b></b></label></div>
  <div class="grp" data-t="text"><select id="oFont"></select><label><span>Taille</span><input type="range" id="oTs" min="8" max="400" value="72"><b></b></label><label class="ck"><input type="checkbox" id="oBold" checked>Gras</label><span class="mu">Touchez le canevas</span></div>
  <div class="grp" data-t="crop"><span class="mu">Tracez un cadre</span><button id="bCropOk" class="pri">✔ Valider</button><button id="bCropNo">✖ Annuler</button></div>
  <div class="grp" data-t="hand eyedrop"><span class="mu">Main : faire glisser. Pipette : touchez une couleur.</span></div>
  <div class="grp" data-t="brush eraser bucket rect ellipse line" style="margin-left:12px"><label><span>Opacité</span><input type="range" id="oOp" min="1" max="100" value="100"><b></b></label></div>
 </div>
 <div id="main">
  <div id="tools"></div>
  <div id="center">
   <div id="tab"></div>
   <div id="vp"><div id="stage"><canvas id="cv"></canvas><canvas id="ov"></canvas></div></div>
   <div id="status"><span id="stat"></span><span style="flex:1"></span><button id="zout">−</button><button id="zin">+</button><button id="zfit">Ajuster</button><button id="z100">100%</button></div>
  </div>
  <div id="right">
   <details open><summary>Calques</summary><div class="pad">
    <div id="layers"></div>
    <div class="lbtns"><button id="bNew" title="Nouveau calque">＋</button><button id="bDup" title="Dupliquer">⧉</button><button id="bUp" title="Monter">▲</button><button id="bDn" title="Descendre">▼</button><button id="bMrg" title="Fusionner vers le bas">⤓</button><button id="bDel" title="Supprimer">🗑</button></div>
   </div></details>
   <details open><summary>Propriétés</summary><div class="pad">
    <label><span>Opacité</span><input type="range" id="pOp" min="0" max="100"><b></b></label>
    <label><span>Fusion</span><select id="pBl" style="flex:1"></select></label>
    <label><span>Position X</span><input type="range" id="pX" min="-750" max="750"><b></b></label>
    <label><span>Position Y</span><input type="range" id="pY" min="-1334" max="1334"><b></b></label>
    <label><span>Échelle %</span><input type="range" id="pSc" min="5" max="500"><b></b></label>
    <label><span>Rotation °</span><input type="range" id="pRot" min="-180" max="180"><b></b></label>
   </div></details>
   <details open id="dText"><summary>Texte</summary><div class="pad">
    <textarea id="tTxt" rows="2"></textarea>
    <label><span>Police</span><select id="tFont" style="flex:1"></select></label>
    <label><span>Taille</span><input type="range" id="tSize" min="6" max="600"><b></b></label>
    <label><span>Couleur</span><input type="color" id="tColor"></label>
    <div style="display:flex;gap:10px;align-items:center"><label class="ck"><input type="checkbox" id="tBold">Gras</label><label class="ck"><input type="checkbox" id="tItal">Italique</label><select id="tAlign"><option value="left">Gauche</option><option value="center">Centré</option><option value="right">Droite</option></select></div>
    <label><span>Contour</span><input type="range" id="tSw" min="0" max="40"><b></b></label>
    <label><span>Coul. contour</span><input type="color" id="tSc"></label>
    <button id="bFont" style="margin-top:4px">Importer une police…</button>
   </div></details>
   <details><summary>Effets : ombre portée</summary><div class="pad">
    <label class="ck"><input type="checkbox" id="sOn">Activer</label>
    <label><span>Flou</span><input type="range" id="sBl" min="0" max="100"><b></b></label>
    <label><span>Décalage X</span><input type="range" id="sX" min="-100" max="100"><b></b></label>
    <label><span>Décalage Y</span><input type="range" id="sY" min="-100" max="100"><b></b></label>
    <label><span>Opacité</span><input type="range" id="sA" min="0" max="100"><b></b></label>
    <label><span>Couleur</span><input type="color" id="sCol"></label>
   </div></details>
   <details><summary>Ajustements</summary><div class="pad">
    <label><span>Luminosité</span><input type="range" id="aB" min="0" max="300"><b></b></label>
    <label><span>Contraste</span><input type="range" id="aC" min="0" max="300"><b></b></label>
    <label><span>Saturation</span><input type="range" id="aS" min="0" max="300"><b></b></label>
    <label><span>Teinte</span><input type="range" id="aH" min="-180" max="180"><b></b></label>
    <label><span>Flou</span><input type="range" id="aBl" min="0" max="40"><b></b></label>
    <div style="display:flex;gap:12px"><label class="ck"><input type="checkbox" id="aG">N&amp;B</label><label class="ck"><input type="checkbox" id="aSe">Sépia</label><label class="ck"><input type="checkbox" id="aIv">Négatif</label></div>
    <button id="bAdjReset" style="margin-top:4px">Réinitialiser</button>
   </div></details>
   <details><summary>Nuancier</summary><div class="pad"><div id="pal"></div></div></details>
  </div>
 </div>
</div>
<button id="pbtn">☰</button>
<div id="dd"></div>
<div id="modal"><div id="mbox"></div></div>
<div id="toast"></div>
<input type="file" id="fileOpen" accept="image/*" hidden>
<input type="file" id="filePlace" accept="image/*" hidden>
<input type="file" id="fontFile" accept=".ttf,.otf,.woff,.woff2" hidden>

<script>
(function(){
'use strict';
const $=s=>document.querySelector(s),$$=s=>Array.from(document.querySelectorAll(s));
const hexRgb=h=>{h=h.replace('#','');return[parseInt(h.slice(0,2),16),parseInt(h.slice(2,4),16),parseInt(h.slice(4,6),16)];};
const rgbHex=(r,g,b)=>'#'+[r,g,b].map(v=>v.toString(16).padStart(2,'0')).join('');
const rgba=(h,a)=>{const[r,g,b]=hexRgb(h);return'rgba('+r+','+g+','+b+','+a+')';};
const mkCanvas=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c;};
const clone=c=>{const n=mkCanvas(c.width,c.height);n.getContext('2d').drawImage(c,0,0);return n;};

let W=750,H=1334,zoom=1,docName='Sans titre-1';
let layers=[],sel=null,uid=1,nlayer=0;
let fg='#000000',bgc='#ffffff',tool='move';
const O={size:24,op:100,tol:32,fill:true,stroke:false,sw:6,auto:true,font:'Montserrat',ts:72,bold:true};
let hist=[],redo=[],crop=null;
const cv=$('#cv'),ctx=cv.getContext('2d'),ov=$('#ov'),octx=ov.getContext('2d'),vp=$('#vp'),stage=$('#stage');
const FONTS=['Montserrat','Bebas Neue','Oswald','Pacifico','Lobster','Permanent Marker','Impact','Arial','Georgia','Courier New','Comic Sans MS','serif','monospace','cursive'];
const BLENDS=[['source-over','Normal'],['multiply','Produit'],['screen','Écran'],['overlay','Incrustation'],['darken','Obscurcir'],['lighten','Éclaircir'],['color-dodge','Densité couleur -'],['color-burn','Densité couleur +'],['hard-light','Lumière crue'],['soft-light','Lumière tamisée'],['difference','Différence'],['exclusion','Exclusion'],['hue','Teinte'],['saturation','Saturation'],['color','Couleur'],['luminosity','Luminosité']];
const PRESETS=[['iPhone 8/7/6 (750×1334)',750,1334],['Instagram carré (1080×1080)',1080,1080],['Instagram portrait (1080×1350)',1080,1350],['Story / TikTok (1080×1920)',1080,1920],['Miniature YouTube (1280×720)',1280,720],['Facebook couverture (1640×624)',1640,624],['A4 150 dpi (1240×1754)',1240,1754],['Full HD (1920×1080)',1920,1080]];
const PAL=['#000000','#ffffff','#ff3b30','#ff9500','#ffcc00','#34c759','#00c7be','#32ade6','#007aff','#5856d6','#af52de','#ff2d55','#8e8e93','#a2845e','#1c1c1e','#f2f2f7'];
const DEF_F=()=>({b:100,c:100,s:100,h:0,bl:0,g:false,se:false,iv:false});

/* ---------- utilitaires UI ---------- */
function toast(t){const e=$('#toast');e.textContent=t;e.style.display='block';clearTimeout(toast._t);toast._t=setTimeout(()=>e.style.display='none',2200);}
function dlg(title,html,ok,label){const m=$('#modal'),b=$('#mbox');b.innerHTML='<h3>'+title+'</h3><div class="mb">'+html+'</div><div class="mf"><button id="mc">Annuler</button><button id="mo" class="pri">'+(label||'OK')+'</button></div>';m.style.display='flex';const close=()=>{m.style.display='none';};$('#mc').onclick=close;$('#mo').onclick=()=>{close();ok(b);};}
function ask(title,label,def,min,max,cb){dlg(title,'<label><span>'+label+'</span><input id="qn" type="number" value="'+def+'" min="'+min+'" max="'+max+'" style="flex:1"></label>',()=>cb(Math.min(max,Math.max(min,+$('#qn').value||def))));}
const narrow=()=>window.innerWidth<=760;
function openPanel(v){const r=$('#right');r.classList.toggle('open',v===undefined?!r.classList.contains('open'):v);}

/* ---------- calques ---------- */
function mkLayer(type,name,o){
 const l=Object.assign({id:uid++,type:type,name:name,vis:true,op:100,blend:'source-over',x:0,y:0,scale:100,rot:0,locked:false,shared:false,
  f:DEF_F(),sh:{on:false,bl:12,x:6,y:6,c:'#000000',a:60},canvas:null},o||{});
 if(type!=='text'&&!l.canvas)l.canvas=mkCanvas(W,H);
 return l;}
function mkText(px,py){return mkLayer('text','Texte',{text:'Texte',font:O.font,size:O.ts,color:fg,bold:O.bold,italic:false,align:'center',tsw:0,tsc:'#000000',x:px-W/2,y:py-H/2});}
function fstr(f){const a=[];if(f.b!=100)a.push('brightness('+f.b+'%)');if(f.c!=100)a.push('contrast('+f.c+'%)');if(f.s!=100)a.push('saturate('+f.s+'%)');if(f.h)a.push('hue-rotate('+f.h+'deg)');if(f.bl)a.push('blur('+f.bl+'px)');if(f.g)a.push('grayscale(100%)');if(f.se)a.push('sepia(100%)');if(f.iv)a.push('invert(100%)');return a.length?a.join(' '):'none';}
const fontStr=l=>(l.italic?'italic ':'')+(l.bold?'bold ':'')+l.size+'px "'+l.font+'",sans-serif';
function xform(g,l){g.translate(W/2+l.x,H/2+l.y);g.rotate(l.rot*Math.PI/180);g.scale(l.scale/100,l.scale/100);}
function drawText(g,l){const lines=l.text.split('\n');g.font=fontStr(l);g.textAlign=l.align;g.textBaseline='middle';g.lineJoin='round';const lh=l.size*1.2,y0=-(lines.length-1)*lh/2;
 lines.forEach((t,i)=>{const y=y0+i*lh;if(l.tsw>0){g.lineWidth=l.tsw*2;g.strokeStyle=l.tsc;g.strokeText(t,0,y);}g.fillStyle=l.color;g.fillText(t,0,y);});}
function renderLayer(g,l){
 if(!l.vis)return;
 g.save();
 g.globalAlpha=l.op/100;g.globalCompositeOperation=l.blend;
 const fs=fstr(l.f);if(fs!=='none')g.filter=fs;
 xform(g,l);
 if(l.sh.on){g.shadowColor=rgba(l.sh.c,l.sh.a/100);g.shadowBlur=l.sh.bl;g.shadowOffsetX=l.sh.x;g.shadowOffsetY=l.sh.y;}
 if(l.type==='text')drawText(g,l);else g.drawImage(l.canvas,-W/2,-H/2);
 g.restore();}
function tbox(l){octx.save();octx.font=fontStr(l);const lines=l.text.split('\n');let w=0;lines.forEach(t=>{w=Math.max(w,octx.measureText(t).width);});octx.restore();const h=lines.length*l.size*1.2;const x=l.align==='center'?-w/2:(l.align==='left'?0:-w);return{x:x-6,y:-h/2-6,w:w+12,h:h+12};}
function toLocal(l,px,py){const x=px-(W/2+l.x),y=py-(H/2+l.y);const a=-l.rot*Math.PI/180,c=Math.cos(a),s=Math.sin(a);const k=100/l.scale;return[(x*c-y*s)*k,(x*s+y*c)*k];}
const loc=(l,x,y)=>{const p=toLocal(l,x,y);return[p[0]+W/2,p[1]+H/2];};
function hit(l,px,py){if(!l.vis)return false;const p=toLocal(l,px,py);if(l.type==='text'){const b=tbox(l);return p[0]>=b.x&&p[0]<=b.x+b.w&&p[1]>=b.y&&p[1]<=b.y+b.h;}
 const ix=Math.round(p[0]+W/2),iy=Math.round(p[1]+H/2);if(ix<0||iy<0||ix>=W||iy>=H)return false;return l.canvas.getContext('2d').getImageData(ix,iy,1,1).data[3]>8;}
function cow(l){if(l.shared){l.canvas=clone(l.canvas);l.shared=false;}return l.canvas.getContext('2d');}
function bake(l){if(l.type==='text')return;if(l.x||l.y||l.rot||l.scale!==100){const c=mkCanvas(W,H),g=c.getContext('2d');g.save();xform(g,l);g.drawImage(l.canvas,-W/2,-H/2);g.restore();l.canvas=c;l.shared=false;l.x=0;l.y=0;l.rot=0;l.scale=100;}}
function rasterize(l){if(l.type!=='text')return;const c=mkCanvas(W,H),g=c.getContext('2d');g.save();xform(g,l);if(l.sh.on){g.shadowColor=rgba(l.sh.c,l.sh.a/100);g.shadowBlur=l.sh.bl;g.shadowOffsetX=l.sh.x;g.shadowOffsetY=l.sh.y;}drawText(g,l);g.restore();l.type='raster';l.canvas=c;l.shared=false;l.x=0;l.y=0;l.rot=0;l.scale=100;l.sh.on=false;}
function ensureRaster(){if(sel.type!=='text')return sel;const l=mkLayer('raster','Calque '+(++nlayer));layers.splice(layers.indexOf(sel)+1,0,l);sel=l;refreshLayers();syncProps();return l;}
function baseOf(l){const s=hist[hist.length-1];const q=s&&s.layers.find(a=>a.id===l.id);return q?q.canvas:mkCanvas(W,H);}

/* ---------- historique (copie à l'écriture) ---------- */
function snap(){return{W:W,H:H,sel:sel?sel.id:null,layers:layers.map(l=>Object.assign({},l,{f:Object.assign({},l.f),sh:Object.assign({},l.sh)}))};}
function push(){hist.push(snap());if(hist.length>40)hist.shift();redo=[];layers.forEach(l=>{l.shared=true;});}
function restore(s){const rs=W!==s.W||H!==s.H;W=s.W;H=s.H;layers=s.layers.map(l=>Object.assign({},l,{f:Object.assign({},l.f),sh:Object.assign({},l.sh),shared:true}));sel=layers.find(l=>l.id===s.sel)||layers[layers.length-1];if(rs){resizeCv();fit();}refreshAll();}
function undo(){if(!hist.length)return toast('Rien à annuler');redo.push(snap());restore(hist.pop());}
function redoF(){if(!redo.length)return toast('Rien à rétablir');hist.push(snap());restore(redo.pop());}
fu
