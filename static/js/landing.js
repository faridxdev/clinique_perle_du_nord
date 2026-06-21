// landing page interactions: show/hide password and subtle parallax on mouse move
document.addEventListener('DOMContentLoaded', function(){
  // show/hide password
  const toggle = document.getElementById('toggle-password');
  if(toggle){
    toggle.addEventListener('click', function(){
      const inp = document.querySelector('input[name="password"]');
      if(!inp) return;
      if(inp.type === 'password'){ inp.type = 'text'; toggle.textContent = 'Cacher'; }
      else { inp.type = 'password'; toggle.textContent = 'Afficher'; }
    });
  }

  // gentle parallax for .pill elements
  const visual = document.querySelector('.hero-visual');
  if(visual){
    visual.addEventListener('mousemove', function(e){
      const rect = visual.getBoundingClientRect();
      const cx = rect.left + rect.width/2;
      const cy = rect.top + rect.height/2;
      const dx = (e.clientX - cx) / rect.width * 20;
      const dy = (e.clientY - cy) / rect.height * 20;
      visual.querySelectorAll('.pill').forEach((el,i)=>{
        const multi = (i%2===0)?1:-1;
        el.style.transform = `translate(${dx*multi}px, ${dy*multi}px) rotate(${multi*6}deg)`;
      });
    });
    visual.addEventListener('mouseleave', function(){
      visual.querySelectorAll('.pill').forEach(el=> el.style.transform='');
    });
  }
  // subtle particle generation (lightweight)
  const particles = document.querySelector('.hero-particles');
  if(particles){
    for(let i=0;i<18;i++){
      const s = document.createElement('span');
      s.style.left = Math.random()*100 + '%';
      s.style.top = Math.random()*100 + '%';
      s.style.opacity = (0.2+Math.random()*0.6).toString();
      s.style.transform = `scale(${0.5+Math.random()*1.1})`;
      particles.appendChild(s);
    }
  }
  // small rotation for stethoscope (CSS handles most animation)
  const st = document.querySelector('.stethoscope');
  if(st){
    // add subtle hover enlarge
    st.addEventListener('mouseenter', ()=> st.style.transform += ' scale(1.03)');
    st.addEventListener('mouseleave', ()=> st.style.transform = st.style.transform.replace(' scale(1.03)',''));
  }
  // Initialize Lottie hero if available
  const lottieContainer = document.getElementById('lottie-hero');
  if(window.customElements && window.customElements.get && window.customElements.get('lottie-player') && lottieContainer){
    try{
      const lp = document.createElement('lottie-player');
      lp.setAttribute('autoplay',''); lp.setAttribute('loop',''); lp.setAttribute('mode','normal');
      lp.style.width = '200px'; lp.style.height = '200px'; lp.style.display='block';
      lp.src = window.__lottieHeroUrl || lp.src;
      lottieContainer.appendChild(lp);
    }catch(e){
      // ignore - fallback to SVG already present
      console.warn('Lottie init failed', e);
    }
  }
});
