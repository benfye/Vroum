(function(){var j=[].slice.call(document.querySelectorAll('script[type="application/ld+json"]')).map(function(s){return s.textContent}).slice(0,6);
var m=function(n){var e=document.querySelector('meta[property="'+n+'"],meta[name="'+n+'"],meta[itemprop="'+n+'"]');return e?e.getAttribute('content'):null};
var t=(document.querySelector('main')||document.body).innerText.replace(/\s+\n/g,'\n');
var h=document.querySelector('h1'),i=h?t.indexOf((h.innerText||'').trim().slice(0,40)):-1;if(i>0)t=t.slice(i);t=t.slice(0,7000);
var c=document.querySelector('link[rel="canonical"]');
var imgs=[].slice.call(document.images).filter(function(i){return i.naturalWidth>=300}).length;
var d={adresse:location.href.split('#')[0],onglet:document.title,canonique:c?c.href:null,url:(m('og:url')||location.href).split('#')[0],titre:m('og:title')||document.title,jsonld:j,texte:t,photos:imgs||null,prix_meta:m('product:price:amount')||m('og:price:amount')||m('price'),devise_meta:m('product:price:currency')||m('og:price:currency')||m('priceCurrency')};
var s=JSON.stringify(d);var b=btoa(unescape(encodeURIComponent(s)));
window.open('__ORIGINE__/ajouter#'+b,'vroum','width=560,height=640');})();
