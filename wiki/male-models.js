(function(){
var d=document,r=d.documentElement,calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
if(!('IntersectionObserver' in window))return;
var q=function(s){return [].slice.call(d.querySelectorAll(s))};
if(!calm){
 var els=q('.mm-body .mi-num,.mm-body blockquote,.mm-fig,.article-image-wrap,.mm-body h2.section-header,.mm-faces');
 els.forEach(function(e){if(e.getBoundingClientRect().top>innerHeight*.9)e.classList.add('mr');else e.classList.add('in')});
 r.classList.add('mm-js');
 var count=function(b){
  var t=b.textContent,m=t.match(/^(#?)([\d,]+)(\+?)$/);if(!m)return;
  var n=+m[2].replace(/,/g,'');if(n<3||(n>1700&&n<2100&&m[2].indexOf(',')<0))return;
  var s=null,f=function(k){if(s===null)s=k;var p=Math.min(1,(k-s)/1100),v=Math.round(n*(1-Math.pow(1-p,3)));
   if(p<1){b.textContent=m[1]+(m[2].indexOf(',')<0?v:v.toLocaleString('en-US'))+m[3];requestAnimationFrame(f)}else b.textContent=t};
  requestAnimationFrame(f)};
 var o=new IntersectionObserver(function(a){a.forEach(function(x){if(!x.isIntersecting)return;o.unobserve(x.target);x.target.classList.add('in');[].forEach.call(x.target.querySelectorAll('.mi-g b'),count)})},{threshold:.12});
 els.forEach(function(e){o.observe(e)});
}
var L=q('.mm-nav a'),H=L.map(function(a){return d.getElementById(a.hash.slice(1))}),nav=d.querySelector('.mm-nav ol'),cur=-1;
if(nav){var go=function(){var c=-1;H.forEach(function(h,i){if(h&&h.getBoundingClientRect().top<140)c=i});
 if(c===cur)return;cur=c;L.forEach(function(a,i){a.classList.toggle('on',i===c)});
 nav.scrollTo({left:c<0?0:L[c].offsetLeft-nav.offsetLeft-60,behavior:calm?'auto':'smooth'})};
 addEventListener('scroll',go,{passive:true});go()}
})();
