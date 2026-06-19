// SEO-/A11Y-friendly JS for hero carousel
(function(){
  const el = document.getElementById('hero-carousel');
  if (!el) return;
  const slides = Array.from(el.querySelectorAll('.hero-slide'));
  if (!slides.length) return;
  const dots = Array.from(el.querySelectorAll('.carousel-dot'));
  const prevBtn = el.querySelector('.carousel-prev');
  const nextBtn = el.querySelector('.carousel-next');
  const heroMediaItems = Array.from(document.querySelectorAll('[data-hero-media]'));
  let idx = 0, autoTimer = null;

  function syncHeroMedia(n) {
    heroMediaItems.forEach((media)=>{
      const targets = (media.getAttribute('data-hero-bg') || '').split(',').map(item => item.trim());
      const active = targets.includes(String(n));
      media.classList.toggle('is-active', active);
      media.style.opacity = active ? '1' : '0';
    });
  }

  function show(n) {
    slides.forEach((s,i)=>{
      s.classList.toggle('is-active',i===n);
      s.setAttribute('aria-hidden',i!==n);
    });
    dots.forEach((d,i)=>{
      d.classList.toggle('is-active',i===n);
      d.setAttribute('aria-selected',i===n?"true":"false");
    });
    syncHeroMedia(n);
    idx = n;
  }
  function next(){ show((idx+1)%slides.length); }
  function prev(){ show((idx-1+slides.length)%slides.length); }

  function startAuto() {
    if (autoTimer) clearInterval(autoTimer);
    autoTimer = setInterval(() => { next(); }, 5000);
  }

  prevBtn.addEventListener('click',()=>{ prev(); startAuto(); });
  nextBtn.addEventListener('click',()=>{ next(); startAuto(); });
  dots.forEach((d,i)=>{
    d.addEventListener('click',()=>{ show(i); startAuto(); });
  });

  // Keyboard nav
  el.addEventListener('keydown',(e)=>{
    if(e.key==='ArrowRight'){ next(); startAuto(); e.preventDefault(); }
    if(e.key==='ArrowLeft'){ prev(); startAuto(); e.preventDefault(); }
  });

  show(0);
  startAuto();
})();
