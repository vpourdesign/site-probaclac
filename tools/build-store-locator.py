#!/usr/bin/env python3
"""Génère ou-acheter.html (FR) et en/where-to-buy.html (EN).

Coque (head, nav, méga-menus, pied de page, scripts du menu) reprise des pages FAQ,
pour rester identique au reste du site. Le contenu propre au localisateur est ici.
Données : assets/stores/stores.json (export de l'ancienne table `locations`).

Usage : python3 tools/build-store-locator.py   (depuis site-2026/)
"""
import json, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
STORES_V = json.loads((ROOT / "assets/stores/stores.json").read_text(encoding="utf-8"))["v"].replace("-", "")

LEAFLET = (
    '<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css">\n'
    '<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet.markercluster/1.5.3/MarkerCluster.min.css">\n'
)
LEAFLET_JS = (
    '<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script>\n'
    '<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet.markercluster/1.5.3/leaflet.markercluster.min.js"></script>\n'
)

CSS = r"""
/* ─── Où acheter / Where to buy ─────────────────────────────────── */
.sl-head{ padding-top:clamp(7rem,11vh,10rem); padding-bottom:clamp(1.5rem,3vw,2.5rem); }
.sl-head__grid{
  display:grid; gap:clamp(1.5rem,3vw,3rem) var(--gutter);
  grid-template-columns:repeat(12,minmax(0,1fr));
  grid-template-areas:"title title title title title title title lead lead lead lead lead";
  align-items:end;
}
.sl-head__title{ grid-area:title; }
.sl-head__lead{ grid-area:lead; }
.sl-head h1{ font-weight:700; letter-spacing:-.045em; font-size:var(--t-h1); line-height:.95; margin:.6rem 0 0; max-width:14ch; }
.sl-head__lead p{ color:var(--mute); font-size:var(--t-lead); line-height:1.5; max-width:44ch; margin:0; }

.sl-search{ display:flex; flex-wrap:wrap; gap:.6rem; margin-top:clamp(1.75rem,3vw,2.5rem); }
.sl-field{ position:relative; flex:1 1 22rem; }
.sl-field svg{ position:absolute; left:1.2rem; top:50%; width:1.15rem; height:1.15rem; transform:translateY(-50%); color:var(--mute); pointer-events:none; }
.sl-field input{
  width:100%; font:inherit; font-size:1.05rem; color:var(--ink);
  background:#fff; border:1px solid var(--rule-strong); border-radius:999px;
  padding:1.05rem 1.4rem 1.05rem 3.1rem; outline:none;
  transition:border-color .25s var(--ease);
}
.sl-field input::placeholder{ color:var(--mute); }
.sl-field input:focus{ border-color:var(--ink); }
.sl-field input:focus-visible{ outline:2px solid var(--ink); outline-offset:2px; }
.sl-search .btn{ font:inherit; font-weight:700; cursor:pointer; }
.sl-search .btn:focus-visible, .sl-chip:focus-visible, .sl-item__go:focus-visible, .sl-item__dir:focus-visible, .sl-tabs button:focus-visible, .sl-more:focus-visible, .sl-area:focus-visible, .sl-filter select:focus-visible{ outline:2px solid var(--accent); outline-offset:3px; }
.sl-locate svg{ width:1.05rem; height:1.05rem; }

.sl-body{ padding:0 var(--margin) clamp(4rem,8vw,7rem); }
.sl-bar{
  display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:.75rem 1.5rem;
  padding:1rem 0; border-top:1px solid var(--rule); margin-bottom:1rem;
}
.sl-status{ margin:0; font-size:.95rem; color:var(--mute); font-variant-numeric:tabular-nums; }
.sl-status strong{ color:var(--ink); font-weight:700; }
.sl-filter{ display:flex; align-items:center; gap:.6rem; font-size:.9rem; color:var(--mute); }
.sl-filter select{
  font:inherit; color:var(--ink); background:#fff; border:1px solid var(--rule-strong); border-radius:999px;
  padding:.55rem 2.2rem .55rem 1rem; appearance:none; cursor:pointer;
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%230a0a0a' stroke-width='2'%3E%3Cpath d='M6 9l6 6 6-6'/%3E%3C/svg%3E");
  background-repeat:no-repeat; background-position:right .8rem center; background-size:.9rem;
}

.sl-split{
  display:grid; gap:var(--gutter);
  grid-template-columns:repeat(12,minmax(0,1fr));
  grid-template-areas:"list list list list list map map map map map map map";
  align-items:start;
}
.sl-list{ grid-area:list; min-width:0; }
.sl-mapcol{ grid-area:map; position:sticky; top:5.5rem; height:calc(100vh - 7rem); min-height:30rem; }
.sl-map{
  width:100%; height:100%; border-radius:22px; overflow:hidden; background:#ecebe6;
  border:1px solid var(--rule);
  box-shadow:0 1px 2px rgba(10,10,10,.05), 0 10px 30px rgba(10,10,10,.07), 0 30px 60px rgba(10,10,10,.05);
}
.sl-map .leaflet-tile-pane{ filter:grayscale(1) contrast(1.02) brightness(1.02); }
.sl-map .leaflet-control-attribution{ font-size:.66rem; background:rgba(250,250,247,.85); }
.sl-map .leaflet-control-zoom{ border:0; box-shadow:0 2px 10px rgba(10,10,10,.12), 0 1px 2px rgba(10,10,10,.08); border-radius:14px; overflow:hidden; }
.sl-map .leaflet-control-zoom a{ color:var(--ink); background:var(--paper); width:2.4rem; height:2.4rem; line-height:2.4rem; border-color:var(--rule); }
.sl-map .leaflet-control-zoom a:hover{ background:var(--ink); color:var(--paper); }

.sl-area{
  position:absolute; z-index:500; top:1rem; left:50%; transform:translateX(-50%);
  font:inherit; font-size:.9rem; font-weight:700; cursor:pointer;
  background:var(--ink); color:var(--paper); border:0; border-radius:999px; padding:.75rem 1.2rem;
  box-shadow:0 4px 14px rgba(10,10,10,.22), 0 1px 3px rgba(10,10,10,.16);
  transition:background-color .25s var(--ease), color .25s var(--ease);
}
.sl-area:hover{ background:var(--accent); color:var(--ink); }
.sl-area[hidden]{ display:none; }

/* Marqueurs */
.sl-pin{ width:14px; height:14px; border-radius:50%; background:var(--ink); border:2px solid var(--paper); box-shadow:0 1px 3px rgba(10,10,10,.35); transition:transform .25s var(--ease); }
.sl-pin.is-on{ background:var(--accent); transform:scale(1.5); }
.sl-you{ width:16px; height:16px; border-radius:50%; background:var(--paper); border:4px solid var(--ink); box-shadow:0 0 0 6px rgba(10,10,10,.10); }
.sl-cluster span{ display:flex; align-items:center; justify-content:center; width:100%; height:100%; }
.sl-cluster{ border-radius:50%; background:var(--ink); color:var(--paper); font-weight:700; font-size:.78rem; font-variant-numeric:tabular-nums; border:2px solid var(--paper); box-shadow:0 2px 8px rgba(10,10,10,.25); }
.sl-map .leaflet-popup-content-wrapper{ border-radius:14px; box-shadow:0 8px 24px rgba(10,10,10,.16), 0 2px 6px rgba(10,10,10,.1); }
.sl-map .leaflet-popup-content{ margin:.9rem 1.1rem; font:inherit; font-size:.9rem; line-height:1.4; }
.sl-pop strong{ display:block; font-size:1rem; }
.sl-pop span{ color:var(--mute); }
.sl-pop a{ display:inline-block; margin-top:.5rem; font-weight:700; color:var(--ink); text-decoration:underline; text-decoration-color:var(--accent); text-underline-offset:3px; }

/* Liste */
.sl-items{ list-style:none; margin:0; padding:0; border-top:1px solid var(--rule); }
.sl-item{ position:relative; display:grid; grid-template-columns:minmax(0,1fr) auto; gap:.25rem 1rem; padding:1.15rem .25rem 1.15rem 0; border-bottom:1px solid var(--rule); }
.sl-item.is-on{ border-bottom-color:var(--ink); }
.sl-item.is-on::before{ content:""; position:absolute; left:-1rem; top:1.45rem; width:.42rem; height:.42rem; border-radius:50%; background:var(--accent); }
.sl-item__go{ all:unset; cursor:pointer; display:block; min-width:0; }
.sl-item__go::after{ content:""; position:absolute; inset:0; }
.sl-item__name{ display:block; font-weight:700; font-size:1.08rem; letter-spacing:-.015em; }
.sl-item__addr{ display:block; color:var(--mute); font-size:.95rem; line-height:1.45; margin-top:.2rem; }
.sl-item__side{ display:flex; flex-direction:column; align-items:flex-end; gap:.35rem; text-align:right; }
.sl-item__km{ font-weight:700; font-size:.95rem; font-variant-numeric:tabular-nums; white-space:nowrap; }
.sl-item__dir{ position:relative; z-index:1; font-size:.88rem; font-weight:700; color:var(--ink); text-decoration:underline; text-decoration-color:var(--rule-strong); text-underline-offset:3px; transition:text-decoration-color .25s var(--ease); white-space:nowrap; }
.sl-item__dir:hover{ text-decoration-color:var(--accent); }
.sl-item:hover .sl-item__name{ text-decoration:underline; text-decoration-color:var(--accent); text-underline-offset:4px; }

.sl-more{ margin-top:1.25rem; font:inherit; font-weight:700; cursor:pointer; }
.sl-more[hidden]{ display:none; }

.sl-empty{ padding:clamp(1.5rem,3vw,2.5rem) 0; border-top:1px solid var(--rule); }
.sl-empty h2{ font-size:var(--t-h3); font-weight:700; letter-spacing:-.03em; line-height:1.1; margin:0 0 .6rem; }
.sl-empty p{ color:var(--mute); margin:0 0 1.25rem; max-width:40ch; line-height:1.55; }
.sl-chips{ display:flex; flex-wrap:wrap; gap:.5rem; }
.sl-chip{ font:inherit; font-size:.92rem; cursor:pointer; color:var(--ink); background:transparent; border:1px solid var(--rule-strong); border-radius:999px; padding:.55rem 1rem; transition:background-color .25s var(--ease), color .25s var(--ease), border-color .25s var(--ease); }
.sl-chip:hover{ background:var(--ink); color:var(--paper); border-color:var(--ink); }

.sl-note{ margin:1.75rem 0 0; font-size:.88rem; line-height:1.55; color:var(--mute); max-width:52ch; }

.sl-tabs{ display:none; }

@media (max-width: 900px){
  .sl-head__grid{ grid-template-areas:"title title title title title title title title title title title title" "lead lead lead lead lead lead lead lead lead lead lead lead"; }
  .sl-split{ display:block; }
  .sl-tabs{ display:inline-flex; padding:.25rem; border:1px solid var(--rule-strong); border-radius:999px; }
  .sl-tabs button{ font:inherit; font-size:.9rem; font-weight:700; cursor:pointer; border:0; border-radius:999px; padding:.55rem 1.1rem; background:transparent; color:var(--ink); transition:background-color .25s var(--ease), color .25s var(--ease); }
  .sl-tabs button[aria-selected="true"]{ background:var(--ink); color:var(--paper); }
  .sl-split[data-view="list"] .sl-mapcol{ display:none; }
  .sl-split[data-view="map"] .sl-list{ display:none; }
  .sl-mapcol{ position:relative; top:auto; height:70vh; min-height:22rem; }
  .sl-item.is-on::before{ left:-.75rem; }
}
@media (max-width: 560px){
  .sl-search .btn{ flex:1 1 auto; justify-content:center; }
}
@media (prefers-reduced-motion: reduce){
  .sl-pin, .sl-area, .sl-chip, .sl-tabs button{ transition:none; }
}
"""

T = {
 "fr": {
  "lang":"fr-CA", "file":"ou-acheter.html", "shell":"foire-aux-questions.html",
  "url":"https://probaclac.ca/ou-acheter", "alt":"https://probaclac.ca/en/where-to-buy",
  "title":"Où acheter Probaclac | Trouver une pharmacie près de chez vous",
  "desc":"Trouvez une pharmacie ou un magasin qui vend les probiotiques Probaclac près de chez vous : Jean Coutu, Familiprix, Uniprix, Pharmaprix, Brunet, Proxim et plus.",
  "lang_swap":('<div class="nav__lang"><span class="cur">FR</span><span class="sep">/</span><a href="en/faq.html">EN</a></div>',
               '<div class="nav__lang"><span class="cur">FR</span><span class="sep">/</span><a href="en/where-to-buy.html">EN</a></div>'),
  "data":"assets/stores/stores.js?v=" + STORES_V,
  "eyebrow":"Où acheter",
  "h1":"Trouvez Probaclac près de chez vous.",
  "lead":"Nos probiotiques sont offerts dans des milliers de pharmacies au Canada. Entrez votre code postal ou votre ville pour voir les plus proches.",
  "ph":"Code postal, ville ou adresse",
  "label":"Rechercher une pharmacie",
  "go":"Rechercher",
  "locate":"Utiliser ma position",
  "filter":"Bannière",
  "all":"Toutes",
  "list":"Liste", "map":"Carte",
  "area":"Rechercher dans cette zone",
  "more":"Afficher plus de pharmacies",
  "empty_h":"Par où commencer?",
  "empty_p":"Entrez un code postal, ou choisissez une ville pour voir les pharmacies les plus proches.",
  "note":"La liste des points de vente est fournie à titre indicatif. Les formats offerts varient d’un magasin à l’autre : téléphonez avant de vous déplacer, ou demandez à votre pharmacien de commander le produit.",
  "crumb":"Où acheter", "home":"Accueil",
 },
 "en": {
  "lang":"en-CA", "file":"en/where-to-buy.html", "shell":"en/faq.html",
  "url":"https://probaclac.ca/en/where-to-buy", "alt":"https://probaclac.ca/ou-acheter",
  "title":"Where to buy Probaclac | Find a pharmacy near you",
  "desc":"Find a pharmacy or store that carries Probaclac probiotics near you: Shoppers Drug Mart, Rexall, Jean Coutu, London Drugs, Familiprix, Uniprix and more.",
  "lang_swap":('<div class="nav__lang"><a href="../foire-aux-questions.html">FR</a><span class="sep">/</span><span class="cur">EN</span></div>',
               '<div class="nav__lang"><a href="../ou-acheter.html">FR</a><span class="sep">/</span><span class="cur">EN</span></div>'),
  "data":"../assets/stores/stores.js?v=" + STORES_V,
  "eyebrow":"Where to buy",
  "h1":"Find Probaclac near you.",
  "lead":"Our probiotics are sold in thousands of pharmacies across Canada. Enter your postal code or city to see the closest ones.",
  "ph":"Postal code, city or address",
  "label":"Search for a pharmacy",
  "go":"Search",
  "locate":"Use my location",
  "filter":"Banner",
  "all":"All",
  "list":"List", "map":"Map",
  "area":"Search this area",
  "more":"Show more pharmacies",
  "empty_h":"Where to start?",
  "empty_p":"Enter a postal code, or pick a city to see the closest pharmacies.",
  "note":"This list of retailers is provided as a guide. Available formats vary from store to store: call ahead, or ask your pharmacist to order the product for you.",
  "crumb":"Where to buy", "home":"Home",
 },
}

JS_STR = {
 "fr": {"near":"{n} pharmacies à moins de 25 km de {p}", "near1":"1 pharmacie à moins de 25 km de {p}", "far":"Aucune pharmacie à moins de 25 km de {p}. Voici les plus proches.",
        "none":"Adresse introuvable. Essayez un code postal complet, par exemple H2X 1Y4.", "loading":"Recherche en cours…",
        "here":"votre position", "load_err":"La liste des pharmacies n’a pas pu se charger. Rechargez la page.", "area":"cette zone", "geo_err":"Votre position n’est pas disponible. Entrez plutôt votre code postal.",
        "dir":"Itinéraire", "km":"km", "total":"{n} points de vente au Canada", "you":"Vous êtes ici", "dec":","},
 "en": {"near":"{n} pharmacies within 25 km of {p}", "near1":"1 pharmacy within 25 km of {p}", "far":"No pharmacy within 25 km of {p}. Here are the closest ones.",
        "none":"We couldn’t find that address. Try a full postal code, for example M5V 2T6.", "loading":"Searching…",
        "here":"your location", "load_err":"The pharmacy list couldn’t load. Please reload the page.", "area":"this area", "geo_err":"Your location isn’t available. Enter your postal code instead.",
        "dir":"Directions", "km":"km", "total":"{n} retailers across Canada", "you":"You are here", "dec":"."},
}

CITIES = [
 ("Montréal",45.5019,-73.5674),("Québec",46.8139,-71.2080),("Laval",45.6066,-73.7124),
 ("Gatineau",45.4765,-75.7013),("Sherbrooke",45.4042,-71.8929),("Trois-Rivières",46.3430,-72.5430),
 ("Toronto",43.6532,-79.3832),("Ottawa",45.4215,-75.6972),("Vancouver",49.2827,-123.1207),
]

def markup(t):
    pin = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'
    loc = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/></svg>'
    chips = "".join(f'<button type="button" class="sl-chip" data-lat="{la}" data-lng="{ln}">{n}</button>' for n,la,ln in CITIES)
    return f"""
<header class="section sl-head">
  <div class="wrap">
    <div class="sl-head__grid">
      <div class="sl-head__title">
        <div class="eyebrow"><span class="dot"></span>{t['eyebrow']}</div>
        <h1>{t['h1']}</h1>
      </div>
      <div class="sl-head__lead"><p>{t['lead']}</p></div>
    </div>
    <form class="sl-search" id="slForm" role="search" autocomplete="off">
      <label class="sl-field">
        <span class="visually-hidden" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">{t['label']}</span>
        {pin}
        <input type="search" id="slQ" name="q" placeholder="{t['ph']}" enterkeyhint="search">
      </label>
      <button class="btn btn--solid" type="submit">{t['go']}</button>
      <button class="btn btn--ghost sl-locate" type="button" id="slLocate">{loc}{t['locate']}</button>
    </form>
  </div>
</header>

<main class="sl-body">
  <div class="wrap">
    <div class="sl-bar">
      <p class="sl-status" id="slStatus" aria-live="polite"></p>
      <div style="display:flex;gap:.75rem;align-items:center;flex-wrap:wrap">
        <label class="sl-filter">{t['filter']}
          <select id="slBanner"><option value="">{t['all']}</option></select>
        </label>
        <div class="sl-tabs" role="tablist" aria-label="{t['list']} / {t['map']}">
          <button type="button" role="tab" aria-selected="true" data-view="list">{t['list']}</button>
          <button type="button" role="tab" aria-selected="false" data-view="map">{t['map']}</button>
        </div>
      </div>
    </div>
    <div class="sl-split" id="slSplit" data-view="list">
      <div class="sl-list">
        <div class="sl-empty" id="slEmpty">
          <h2>{t['empty_h']}</h2>
          <p>{t['empty_p']}</p>
          <div class="sl-chips">{chips}</div>
        </div>
        <ul class="sl-items" id="slItems" hidden></ul>
        <button class="btn btn--ghost sl-more" id="slMore" type="button" hidden>{t['more']}</button>
        <p class="sl-note">{t['note']}</p>
      </div>
      <div class="sl-mapcol">
        <div class="sl-map" id="slMap" role="region" aria-label="{t['map']}"></div>
        <button class="sl-area" id="slArea" type="button" hidden>{t['area']}</button>
      </div>
    </div>
  </div>
</main>
"""

JS = r"""
<script>
(function(){
  const S = __STR__, DATA_URL = __DATA__;
  const $ = id => document.getElementById(id);
  const form=$('slForm'), q=$('slQ'), status=$('slStatus'), items=$('slItems'), empty=$('slEmpty'),
        more=$('slMore'), sel=$('slBanner'), split=$('slSplit'), areaBtn=$('slArea');
  const fmt = (s,o) => s.replace(/\{(\w+)\}/g,(_,k)=>o[k]);
  const esc = s => String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const R=25;
  let banners=[], stores=[], fsa={}, origin=null, originLabel='', shown=15, list=[], markers=[], activeIdx=-1, youMarker=null, userMoved=false;

  const map = L.map('slMap',{zoomControl:true, scrollWheelZoom:true, maxZoom:16, attributionControl:true}).setView([47.5,-79],4);
  const ESRI='https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/';
  L.tileLayer(ESRI+'World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}',{ maxZoom:16,
    attribution:'Tiles &copy; Esri &mdash; Esri, HERE, Garmin, &copy; OpenStreetMap contributors'
  }).addTo(map);
  L.tileLayer(ESRI+'World_Light_Gray_Reference/MapServer/tile/{z}/{y}/{x}',{ maxZoom:16, pane:'overlayPane' }).addTo(map);
  const cluster = L.markerClusterGroup({
    showCoverageOnHover:false, maxClusterRadius:48, spiderfyOnMaxZoom:true,
    iconCreateFunction:c=>{ const n=c.getChildCount(), d=n<10?30:n<100?38:n<1000?46:54;
      return L.divIcon({html:'<span>'+n+'</span>', className:'sl-cluster', iconSize:[d,d]}); }
  });
  map.addLayer(cluster);
  const pinIcon = on => L.divIcon({className:'', html:'<div class="sl-pin'+(on?' is-on':'')+'"></div>', iconSize:[14,14], iconAnchor:[7,7], popupAnchor:[0,-8]});

  const rad = d => d*Math.PI/180;
  function dist(a,b,c,d){ const x=Math.sin(rad(c-a)/2)**2+Math.cos(rad(a))*Math.cos(rad(c))*Math.sin(rad(d-b)/2)**2; return 12742*Math.asin(Math.sqrt(x)); }
  const kmTxt = k => (k<10 ? k.toFixed(1) : Math.round(k).toString()).replace('.',S.dec)+' '+S.km;
  const addrLine = s => [s.a, s.pc].filter(Boolean).join(', ');
  const dirUrl = s => 'https://www.google.com/maps/dir/?api=1&destination='+encodeURIComponent(s.b+' '+s.a+' '+s.pc);
  const popup = s => '<div class="sl-pop"><strong>'+esc(s.b)+'</strong><span>'+esc(addrLine(s))+'</span><br><a href="'+dirUrl(s)+'" target="_blank" rel="noopener">'+S.dir+'</a></div>';

  const ready = new Promise((ok,ko)=>{
    if(window.PBL_STORES) return ok(window.PBL_STORES);
    const sc=document.createElement('script'); sc.src=DATA_URL; sc.async=true;
    sc.onload=()=>window.PBL_STORES?ok(window.PBL_STORES):ko(); sc.onerror=ko; document.head.appendChild(sc);
  });
  ready.then(j=>{
    banners=j.b;
    stores=j.s.map((r,i)=>({i, b:j.b[r[0]], a:r[1], pc:r[2], pr:r[3], lat:r[4], lng:r[5]}));
    const acc={};
    stores.forEach(s=>{ if(!s.pc) return; const k=s.pc.slice(0,3); (acc[k]=acc[k]||[0,0,0]); acc[k][0]+=s.lat; acc[k][1]+=s.lng; acc[k][2]++; });
    for(const k in acc) fsa[k]=[acc[k][0]/acc[k][2], acc[k][1]/acc[k][2]];
    const counts={}; stores.forEach(s=>counts[s.b]=(counts[s.b]||0)+1);
    [...banners].sort((a,b)=>a.localeCompare(b,'fr')).forEach(b=>{ const o=document.createElement('option'); o.value=b; o.textContent=b+' ('+counts[b]+')'; sel.appendChild(o); });
    status.textContent = fmt(S.total,{n:stores.length.toLocaleString(document.documentElement.lang)});
    drawMarkers();
    const p=new URLSearchParams(location.search).get('q'); if(p){ q.value=p; search(p); }
  }).catch(()=>{ status.textContent=S.load_err; });

  function pool(){ return sel.value ? stores.filter(s=>s.b===sel.value) : stores; }
  function drawMarkers(){
    cluster.clearLayers();
    markers = [];
    const ms = pool().map(s=>{ const m=L.marker([s.lat,s.lng],{icon:pinIcon(false)}).bindPopup(popup(s)); m._sid=s.i; markers[s.i]=m; return m; });
    cluster.addLayers(ms);
  }

  function setOrigin(lat,lng,label,fit){
    if(!stores.length){ status.textContent=S.load_err; return; }
    origin=[lat,lng]; originLabel=label; shown=15; activeIdx=-1;
    if(youMarker) youMarker.remove();
    youMarker=L.marker(origin,{icon:L.divIcon({className:'',html:'<div class="sl-you"></div>',iconSize:[16,16],iconAnchor:[8,8]}), interactive:false, keyboard:false, zIndexOffset:1000}).addTo(map);
    rank(fit!==false);
  }
  function rank(fit){
    if(!origin) return;
    list = pool().map(s=>({s, d:dist(origin[0],origin[1],s.lat,s.lng)})).sort((a,b)=>a.d-b.d);
    const near = list.filter(x=>x.d<=R);
    render();
    if(fit){
      const pts=(near.length?near:list).slice(0,Math.min(shown,8)).map(x=>[x.s.lat,x.s.lng]); pts.push(origin);
      userMoved=false; map.fitBounds(pts,{padding:[50,50], maxZoom:14}); setTimeout(()=>userMoved=false,600);
    }
    areaBtn.hidden=true;
  }
  function render(){
    const near = list.filter(x=>x.d<=R);
    const src = near.length ? near : list.slice(0,10);
    const view = src.slice(0,shown);
    status.innerHTML = near.length
      ? (near.length===1 ? fmt(S.near1,{p:'<strong>'+esc(originLabel)+'</strong>'}) : fmt(S.near,{n:'<strong>'+near.length+'</strong>', p:'<strong>'+esc(originLabel)+'</strong>'}))
      : fmt(S.far,{p:'<strong>'+esc(originLabel)+'</strong>'});
    empty.hidden=true; items.hidden=false;
    items.innerHTML = view.map((x,k)=>`<li class="sl-item" data-i="${x.s.i}">
      <button type="button" class="sl-item__go"><span class="sl-item__name">${esc(x.s.b)}</span><span class="sl-item__addr">${esc(addrLine(x.s))}</span></button>
      <div class="sl-item__side"><span class="sl-item__km">${kmTxt(x.d)}</span><a class="sl-item__dir" href="${dirUrl(x.s)}" target="_blank" rel="noopener">${S.dir}</a></div>
    </li>`).join('');
    more.hidden = src.length<=shown;
  }
  function activate(i, fly){
    if(activeIdx>-1 && markers[activeIdx]) markers[activeIdx].setIcon(pinIcon(false));
    document.querySelectorAll('.sl-item.is-on').forEach(e=>e.classList.remove('is-on'));
    activeIdx=i; const m=markers[i]; if(!m) return;
    m.setIcon(pinIcon(true));
    const li=items.querySelector('[data-i="'+i+'"]'); if(li) li.classList.add('is-on');
    if(fly){ cluster.zoomToShowLayer(m,()=>m.openPopup()); }
  }

  items.addEventListener('click',e=>{
    const go=e.target.closest('.sl-item__go'); if(!go) return;
    const i=+go.closest('.sl-item').dataset.i;
    if(matchMedia('(max-width: 900px)').matches) setView('map');
    activate(i,true);
  });
  cluster.on('click', e=>activate(e.layer._sid,false));
  more.addEventListener('click',()=>{ shown+=15; render(); if(activeIdx>-1) activate(activeIdx,false); });
  sel.addEventListener('change',()=>{ drawMarkers(); if(origin) rank(true); else status.textContent=fmt(S.total,{n:pool().length.toLocaleString(document.documentElement.lang)}); });

  map.on('movestart',()=>{ userMoved=true; });
  map.on('moveend',()=>{ if(origin && userMoved && map.distance(map.getCenter(),origin)>3000) areaBtn.hidden=false; });
  areaBtn.addEventListener('click',()=>{ const c=map.getCenter(); setOrigin(c.lat,c.lng,S.area,false); });

  function setView(v){
    split.dataset.view=v;
    document.querySelectorAll('.sl-tabs button').forEach(b=>b.setAttribute('aria-selected', b.dataset.view===v?'true':'false'));
    if(v==='map') setTimeout(()=>map.invalidateSize(),30);
  }
  document.querySelectorAll('.sl-tabs button').forEach(b=>b.addEventListener('click',()=>setView(b.dataset.view)));

  document.querySelectorAll('.sl-chip').forEach(c=>c.addEventListener('click',()=>{ q.value=c.textContent; setOrigin(+c.dataset.lat,+c.dataset.lng,c.textContent); }));

  async function search(raw){
    const v=raw.trim(); if(!v) return;
    await ready.catch(()=>{});
    const pc=v.toUpperCase().replace(/\s+/g,'');
    status.textContent=S.loading;
    if(/^[A-Z]\d[A-Z](\d[A-Z]\d)?$/.test(pc)){
      const label = pc.length===6 ? pc.slice(0,3)+' '+pc.slice(3) : pc;
      if(pc.length===6){ const g=await geocode(label); if(g) return setOrigin(g[0],g[1],label); }
      if(fsa[pc.slice(0,3)]) return setOrigin(fsa[pc.slice(0,3)][0], fsa[pc.slice(0,3)][1], label);
    }
    const g=await geocode(v);
    if(g) setOrigin(g[0],g[1],v); else status.textContent=S.none;
  }
  async function geocode(text){
    try{
      const r=await fetch('https://nominatim.openstreetmap.org/search?format=jsonv2&limit=1&countrycodes=ca&accept-language='+document.documentElement.lang.slice(0,2)+'&q='+encodeURIComponent(text));
      const j=await r.json(); return j[0] ? [+j[0].lat, +j[0].lon] : null;
    }catch(e){ return null; }
  }
  form.addEventListener('submit',e=>{ e.preventDefault(); search(q.value); });

  $('slLocate').addEventListener('click',()=>{
    if(!navigator.geolocation){ status.textContent=S.geo_err; return; }
    status.textContent=S.loading;
    navigator.geolocation.getCurrentPosition(p=>{ q.value=''; setOrigin(p.coords.latitude,p.coords.longitude,S.here); },
      ()=>{ status.textContent=S.geo_err; }, {enableHighAccuracy:false, timeout:8000, maximumAge:600000});
  });
})();
</script>
"""

def schema(t):
    return ('<script type="application/ld+json" data-pbl-schema>\n' + json.dumps({
      "@context":"https://schema.org",
      "@graph":[
        {"@type":"WebPage","@id":t["url"]+"#webpage","url":t["url"],"name":t["title"],"description":t["desc"],
         "inLanguage":t["lang"],"isPartOf":{"@id":"https://probaclac.ca/#website"},"about":{"@id":"https://probaclac.ca/#organization"}},
        {"@type":"BreadcrumbList","itemListElement":[
          {"@type":"ListItem","position":1,"name":t["home"],"item":"https://probaclac.ca/" + ("en/" if t["lang"]=="en-CA" else "")},
          {"@type":"ListItem","position":2,"name":t["crumb"],"item":t["url"]}]}
      ]}, ensure_ascii=False, indent=2) + '\n</script>')

def build(key):
    t = T[key]
    src = (ROOT / t["shell"]).read_text(encoding="utf-8")
    fr = key == "fr"
    # head
    src = re.sub(r"<title>.*?</title>", f"<title>{t['title']}</title>", src, count=1, flags=re.S)
    src = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{t["url"]}">', src, count=1)
    frurl, enurl = (t["url"], t["alt"]) if fr else (t["alt"], t["url"])
    src = re.sub(r'<link rel="alternate" hreflang="fr-CA" href="[^"]*">', f'<link rel="alternate" hreflang="fr-CA" href="{frurl}">', src, count=1)
    src = re.sub(r'<link rel="alternate" hreflang="en-CA" href="[^"]*">', f'<link rel="alternate" hreflang="en-CA" href="{enurl}">', src, count=1)
    src = re.sub(r'<link rel="alternate" hreflang="x-default" href="[^"]*">', f'<link rel="alternate" hreflang="x-default" href="{frurl}">', src, count=1)
    src = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{t["desc"]}">', src, count=1)
    src = re.sub(r'<script type="application/ld\+json" data-pbl-schema>.*?</script>', lambda m: schema(t), src, count=1, flags=re.S)
    src = src.replace("</style>", CSS + "</style>\n" + LEAFLET.rstrip(), 1)
    a, b = t["lang_swap"]
    assert a in src, "lang switch not found"
    src = src.replace(a, b, 1)
    # body
    start = src.index("<header class=\"section faqhead\">")
    end = src.index("<footer class=\"pbl-foot\">")
    src = src[:start] + markup(t).lstrip() + "\n" + src[end:]
    js = JS.replace("__STR__", json.dumps(JS_STR[key], ensure_ascii=False)).replace("__DATA__", json.dumps(t["data"]))
    m = re.search(r'<script defer src="' + ('' if fr else r'\.\./') + r'assets/mobile-nav\.js(?:\?v=[^"]*)?"></script>', src)
    assert m, "mobile-nav script not found"
    tail = m.group(0)
    src = src.replace(tail, LEAFLET_JS + js.strip() + "\n" + tail, 1)
    (ROOT / t["file"]).write_text(src, encoding="utf-8")
    print("wrote", t["file"], len(src))

# Données en script (window.PBL_STORES) : se charge aussi en file://, contrairement à fetch()
_d = ROOT / "assets/stores"
(_d / "stores.js").write_text("window.PBL_STORES=" + (_d / "stores.json").read_text(encoding="utf-8").strip() + ";\n", encoding="utf-8")
print("wrote assets/stores/stores.js")

for k in T: build(k)
