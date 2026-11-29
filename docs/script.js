/* KILL — interacciones: partículas three.js, split text, botones magnéticos, FAQ */
(function () {
  'use strict';

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- 1. Split Text (implementación propia, sin GSAP de pago) ---------- */
  let charIndex = 0;
  function splitNode(node) {
    const frag = document.createDocumentFragment();
    node.childNodes.forEach(function (child) {
      if (child.nodeType === Node.TEXT_NODE) {
        child.textContent.split(/(\s+)/).forEach(function (token) {
          if (/^\s+$/.test(token)) {
            frag.appendChild(document.createTextNode(token));
            return;
          }
          // Cada palabra va en su propio contenedor para que las letras
          // (inline-block) no se separen a mitad de palabra al ajustar línea.
          const word = document.createElement('span');
          word.className = 'word';
          for (const character of token) {
            const span = document.createElement('span');
            span.className = 'char';
            span.style.setProperty('--i', charIndex++);
            span.textContent = character;
            word.appendChild(span);
          }
          frag.appendChild(word);
        });
      } else if (child.nodeType === Node.ELEMENT_NODE) {
        const clone = child.cloneNode(false);
        clone.appendChild(splitNode(child));
        frag.appendChild(clone);
      } else {
        frag.appendChild(child.cloneNode(true));
      }
    });
    return frag;
  }

  document.querySelectorAll('[data-split]').forEach(function (element) {
    const fragment = splitNode(element);
    element.textContent = '';
    element.appendChild(fragment);
  });

  const splitObserver = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (entry.isIntersecting) {
        entry.target.classList.add('is-visible');
        splitObserver.unobserve(entry.target);
      }
    });
  }, { threshold: 0.25 });
  document.querySelectorAll('.split').forEach(function (element) {
    splitObserver.observe(element);
  });

  /* ---------- 2. Botones magnéticos ---------- */
  document.querySelectorAll('.magnetic').forEach(function (button) {
    button.addEventListener('mousemove', function (event) {
      if (reduceMotion) return;
      const rect = button.getBoundingClientRect();
      const x = (event.clientX - rect.left - rect.width / 2) * 0.28;
      const y = (event.clientY - rect.top - rect.height / 2) * 0.28;
      button.style.setProperty('--mx', x.toFixed(2) + 'px');
      button.style.setProperty('--my', y.toFixed(2) + 'px');
    });
    button.addEventListener('mouseleave', function () {
      button.style.setProperty('--mx', '0px');
      button.style.setProperty('--my', '0px');
    });
  });

  /* ---------- 3. FAQ acordeón ---------- */
  document.querySelectorAll('.faq-q').forEach(function (question) {
    question.addEventListener('click', function () {
      const item = question.closest('.faq-item');
      const isOpen = item.classList.contains('open');
      document.querySelectorAll('.faq-item').forEach(function (other) {
        other.classList.remove('open');
        other.querySelector('.faq-q').setAttribute('aria-expanded', 'false');
      });
      if (!isOpen) {
        item.classList.add('open');
        question.setAttribute('aria-expanded', 'true');
      }
    });
  });

  /* ---------- 4. Contadores ---------- */
  const counters = document.querySelectorAll('[data-count]');
  const counterObserver = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting) return;
      const el = entry.target;
      const target = Number(el.dataset.count);
      const duration = 900;
      const start = performance.now();
      function tick(now) {
        const progress = Math.min((now - start) / duration, 1);
        el.textContent = String(Math.round(target * progress));
        if (progress < 1) requestAnimationFrame(tick);
      }
      requestAnimationFrame(tick);
      counterObserver.unobserve(el);
    });
  }, { threshold: 0.6 });
  counters.forEach(function (el) { counterObserver.observe(el); });

  /* ---------- 5. Fondo de partículas con three.js ---------- */
  function initParticles() {
    if (!window.THREE || reduceMotion) return;
    const canvas = document.getElementById('particles');
    if (!canvas) return;

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000);
    camera.position.z = 42;

    let renderer;
    try {
      renderer = new THREE.WebGLRenderer({ canvas: canvas, alpha: true, antialias: true });
    } catch (error) {
      return;
    }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);

    const amount = Math.min(750, Math.floor((window.innerWidth * window.innerHeight) / 2600));
    const positions = new Float32Array(amount * 3);
    for (let i = 0; i < amount; i++) {
      positions[i * 3] = (Math.random() - 0.5) * 90;
      positions[i * 3 + 1] = (Math.random() - 0.5) * 60;
      positions[i * 3 + 2] = (Math.random() - 0.5) * 60;
    }
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));

    const material = new THREE.PointsMaterial({
      color: 0xff4d4d,
      size: 0.22,
      transparent: true,
      opacity: 0.65,
      depthWrite: false,
      sizeAttenuation: true
    });
    const cloud = new THREE.Points(geometry, material);
    scene.add(cloud);

    const pointer = { x: 0, y: 0 };
    window.addEventListener('mousemove', function (event) {
      pointer.x = (event.clientX / window.innerWidth - 0.5) * 2;
      pointer.y = (event.clientY / window.innerHeight - 0.5) * 2;
    });

    window.addEventListener('resize', function () {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    });

    function animate() {
      cloud.rotation.y += 0.00045;
      cloud.rotation.x += 0.00022;
      camera.position.x += (pointer.x * 3.5 - camera.position.x) * 0.02;
      camera.position.y += (-pointer.y * 2.5 - camera.position.y) * 0.02;
      camera.lookAt(scene.position);
      renderer.render(scene, camera);
      requestAnimationFrame(animate);
    }
    animate();
  }
  initParticles();
})();
