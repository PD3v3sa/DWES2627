(function(){
try{var t=localStorage.getItem('theme');if(t)document.documentElement.dataset.theme=t;}catch(e){}
var th=document.getElementById('th');
if(th)th.onclick=function(){var r=document.documentElement,d=r.dataset.theme==='dark'||(!r.dataset.theme&&matchMedia('(prefers-color-scheme: dark)').matches);r.dataset.theme=d?'light':'dark';try{localStorage.setItem('theme',r.dataset.theme);}catch(e){}};
})();

(function(){
var secs=[].slice.call(document.querySelectorAll('section')),nv=document.getElementById('nv'),q=document.getElementById('q'),nada=document.getElementById('nada');
secs.forEach(function(s){var li=document.createElement('li'),a=document.createElement('a');a.href='#'+s.id;a.textContent=s.querySelector('h2').textContent;li.appendChild(a);nv.appendChild(li);s._li=li;s._a=a;s._x=(s.textContent+' '+s.dataset.t).toLowerCase();});
q.addEventListener('input',function(){var v=q.value.trim().toLowerCase(),n=0;secs.forEach(function(s){var ok=!v||s._x.indexOf(v)>-1;s._li.classList.toggle('h',!ok);if(ok)n++;});nada.style.display=n?'none':'block';});
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){secs.forEach(function(s){s._a.classList.toggle('on',s===e.target);});}});},{rootMargin:'-10% 0px -80% 0px'});secs.forEach(function(s){io.observe(s);});}
document.querySelectorAll('pre').forEach(function(p){var w=document.createElement('div');w.className='pw';p.parentNode.insertBefore(w,p);w.appendChild(p);var b=document.createElement('button');b.type='button';b.className='cp';b.textContent='Copiar';b.onclick=function(){try{navigator.clipboard.writeText(p.innerText).then(function(){b.textContent='Copiado';setTimeout(function(){b.textContent='Copiar';},1500);});}catch(e){}};w.appendChild(b);});

})();
