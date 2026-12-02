(function(){
  const canvas=document.getElementById('particles-canvas');
  if(!canvas) return;
  const ctx=canvas.getContext('2d');
  const COLORS=[[56,189,248],[14,165,233],[99,102,241],[148,163,184],[186,230,253],[96,165,250]];
  const COUNT=90;
  let W,H,particles=[];
  function resize(){W=canvas.width=window.innerWidth;H=canvas.height=window.innerHeight;}
  function rand(a,b){return Math.random()*(b-a)+a;}
  function randInt(a,b){return Math.floor(rand(a,b+0.999));}
  class Particle{
    constructor(init){this.spawn(init);}
    spawn(init){const c=COLORS[randInt(0,COLORS.length-1)];this.r=c[0];this.g=c[1];this.b=c[2];this.x=rand(0,W);this.y=init?rand(0,H):H+5;this.sz=rand(0.6,2.8);this.vx=rand(-0.3,0.3);this.vy=rand(-0.55,-0.08);this.phase=rand(0,Math.PI*2);this.phaseSpeed=rand(0.018,0.055);this.glow=Math.random()<0.28;this.glowR=this.sz*rand(5,9);}
    update(){this.x+=this.vx;this.y+=this.vy;this.phase+=this.phaseSpeed;if(this.y<-12||this.x<-12||this.x>W+12)this.spawn(false);}
    draw(){const a=0.3+0.65*Math.abs(Math.sin(this.phase));ctx.save();if(this.glow){const g=ctx.createRadialGradient(this.x,this.y,0,this.x,this.y,this.glowR);g.addColorStop(0,`rgba(${this.r},${this.g},${this.b},${(a*0.55).toFixed(2)})`);g.addColorStop(1,`rgba(${this.r},${this.g},${this.b},0)`);ctx.beginPath();ctx.arc(this.x,this.y,this.glowR,0,Math.PI*2);ctx.fillStyle=g;ctx.fill();}ctx.beginPath();ctx.arc(this.x,this.y,this.sz,0,Math.PI*2);ctx.fillStyle=`rgba(${this.r},${this.g},${this.b},${a.toFixed(2)})`;ctx.fill();ctx.restore();}
  }
  function init() { particles = []; for (let i = 0; i < COUNT; i++)particles.push(new Particle(true)); }
  function loop() { ctx.clearRect(0, 0, W, H); particles.forEach(p => { p.update(); p.draw(); }); requestAnimationFrame(loop); }
  function onResize() { resize(); init(); }
  resize(); init(); loop();
  window.addEventListener('resize', onResize);
  window.addEventListener('load', onResize);
})();

(function () {
  const fills = document.querySelectorAll('.skill-bar-fill');
  const observer = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.style.width = e.target.dataset.width + '%';
        observer.unobserve(e.target);
      }
    });
  }, { threshold: 0.3 });
  fills.forEach(f => observer.observe(f));
})();

(function () {
  const modal = document.getElementById('modal-lightbox');
  if(!modal) return;

  const modalImg = document.getElementById('modal-img');
  const modalCaption = document.getElementById('modal-caption');
  const btnClose = document.getElementById('modal-close');
  const btnPrev = document.getElementById('modal-prev');
  const btnNext = document.getElementById('modal-next');
  let items = [];
  let idx = 0;

  function getItems() {
    return [...document.querySelectorAll('#cert-galeria .formacao-card[data-img]')].filter(el => el.dataset.img && el.dataset.img.length > 0);
  }

  function open(i) {
    items = getItems();
    if (!items.length) return;
    idx = i;
    show();
    modal.style.display = 'block';
    document.body.style.overflow = 'hidden';
  }

  function show() {
    const el = items[idx];
    modalImg.src = el.dataset.img;
    modalCaption.textContent = el.dataset.caption || '';
    btnPrev.style.display = items.length > 1 ? 'flex' : 'none';
    btnNext.style.display = items.length > 1 ? 'flex' : 'none';
  }

  function close() {
    modal.style.display = 'none';
    document.body.style.overflow = 'auto';
  }

  const certGaleria = document.getElementById('cert-galeria');
  if(certGaleria){
    certGaleria.addEventListener('click', e => {
      const item = e.target.closest('.formacao-card[data-img]');
      if(!item || !item.dataset.img) return;
      items = getItems();
      open(items.indexOf(item));
    });
  }

  if(btnClose) btnClose.addEventListener('click', close);
  modal.addEventListener('click', e => { if(e.target === modal || e.target === document.querySelector('.modal-content-wrap')) close(); });
  if(btnPrev) btnPrev.addEventListener('click', () => { idx = (idx - 1 + items.length) % items.length; show(); });
  if(btnNext) btnNext.addEventListener('click', () => { idx = (idx + 1) % items.length; show(); });
  document.addEventListener('keydown', e => {
    if (modal.style.display !== 'block') return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowLeft') { idx = (idx - 1 + items.length) % items.length; show(); }
    if (e.key === 'ArrowRight') { idx = (idx + 1) % items.length; show(); }
  });
})();

AOS.init({ duration: 900, once: true, offset: 80 });
const scrollBtn = document.getElementById('scroll-to-top');
if(scrollBtn){
  window.addEventListener('scroll', () => scrollBtn.classList.toggle('visible', window.scrollY > 500));
  scrollBtn.addEventListener('click', e => { e.preventDefault(); window.scrollTo({top:0,behavior:'smooth'}); });
}
