(function () {
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  var toast = $('#toast');
  var toastTimer;
  function showToast(msg) {
    if (!toast) return;
    toast.textContent = msg;
    toast.classList.add('is-visible');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toast.classList.remove('is-visible'); }, 1800);
  }

  function copyText(value) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(value).then(function () { showToast('Email copied'); }, function () { showToast('Could not copy email'); });
      return;
    }
    var ta = document.createElement('textarea');
    ta.value = value;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand('copy'); showToast('Email copied'); }
    catch (e) { showToast('Could not copy email'); }
    document.body.removeChild(ta);
  }

  var copyBtn = $('#copyEmail');
  if (copyBtn) copyBtn.addEventListener('click', function () { copyText(copyBtn.getAttribute('data-copy')); });

  
  var menuBtn = $('#menuBtn');
  var mobileMenu = $('#mobileMenu');
  var menuTimer;
  function closeMenu() {
    if (!mobileMenu || !menuBtn || mobileMenu.hidden) return;
    mobileMenu.classList.remove('is-open');
    menuBtn.setAttribute('aria-expanded', 'false');
    clearTimeout(menuTimer);
    var delay = window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 120;
    menuTimer = setTimeout(function () { mobileMenu.hidden = true; }, delay);
  }
  function openMenu() {
    if (!mobileMenu || !menuBtn) return;
    clearTimeout(menuTimer);
    mobileMenu.hidden = false;
    menuBtn.setAttribute('aria-expanded', 'true');
    void mobileMenu.offsetWidth;
    mobileMenu.classList.add('is-open');
  }
  if (menuBtn && mobileMenu) {
    menuBtn.addEventListener('click', function () {
      if (menuBtn.getAttribute('aria-expanded') === 'true') closeMenu(); else openMenu();
    });
    $$('.mobile-link', mobileMenu).forEach(function (a) {
      a.addEventListener('click', closeMenu);
    });
    document.addEventListener('click', function (e) {
      if (mobileMenu.hidden) return;
      if (mobileMenu.contains(e.target) || menuBtn.contains(e.target)) return;
      closeMenu();
    });
    window.addEventListener('resize', function () { if (window.innerWidth > 980) closeMenu(); });
  }

  
  var tabs = $$('.tab[data-tab]');
  var scenes = $$('section[data-scene]');
  function setActive(id) {
    tabs.forEach(function (t) { t.classList.toggle('is-active', t.getAttribute('data-tab') === id); });
  }
  if ('IntersectionObserver' in window) {
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) setActive(entry.target.getAttribute('data-scene'));
      });
    }, { rootMargin: '-30% 0px -55% 0px', threshold: 0 });
    scenes.forEach(function (s) { observer.observe(s); });
  }

  
  var skillData = {
    languages: {
      tab: 'Programming Languages',
      kicker: 'Programming Languages',
      desc: 'Languages I use across systems programming, application development, and AI/ML work.',
      groups: [
        { title: 'Core languages', chips: ['Rust', 'TypeScript', 'Kotlin', 'Python', 'C++', 'Java', 'C', 'JavaScript'] }
      ],
      note: 'I choose languages based on the problem: Rust for systems and performance-sensitive tools, TypeScript for product interfaces, Kotlin for Android, and Python for AI/ML workflows.'
    },
    appdev: {
      tab: 'Application Development',
      kicker: 'Application Development',
      desc: 'Frameworks and libraries I use to build desktop, mobile, and web applications.',
      groups: [
        { title: 'Frameworks and platforms', chips: ['React', 'Tauri', 'Jetpack Compose', 'Android development', 'Qt'] },
        { title: 'Libraries and engines', chips: ['Room', 'Raylib'] }
      ],
      note: 'These tools map directly to shipped projects: Tauri/React for desktop apps, Jetpack Compose and Room for Android, and Raylib for graphics experiments.'
    },
    ml: {
      tab: 'AI & Machine Learning',
      kicker: 'AI & Machine Learning',
      desc: 'Frameworks, ecosystems, and libraries I use to work with models, datasets, and ML workflows.',
      groups: [
        { title: 'Frameworks and ecosystems', chips: ['PyTorch', 'Hugging Face Transformers', 'Hugging Face Hub', 'Hugging Face Datasets', 'Hugging Face Tokenizers', 'Hugging Face Diffusers', 'Unsloth'] },
        { title: 'Data and experimentation', chips: ['NumPy', 'pandas', 'Matplotlib', 'Jupyter Notebook'] },
        { title: 'Experiment tracking', chips: ['MLflow', 'Weights & Biases'] }
      ],
      note: 'I use this stack for practical model work: loading and adapting models, preparing datasets, running notebook-driven experiments, and tracking results.'
    },
    inference: {
      tab: 'Local Model Inference & Deployment',
      kicker: 'Local Model Inference & Deployment',
      desc: 'Tools I use to run, serve, and optimize models locally and in controlled environments.',
      groups: [
        { title: 'Inference runtimes and serving', chips: ['Ollama', 'llama.cpp', 'GGUF', 'LM Studio', 'vLLM', 'LocalAI', 'NVIDIA NIM'] },
        { title: 'Optimization and runtime', chips: ['CUDA', 'NVIDIA GPU inference', 'ONNX Runtime', 'Model quantization'] },
        { title: 'Deployment', chips: ['Model deployment and serving'] }
      ],
      note: 'My focus here is practical inference: selecting runtimes, using quantized formats like GGUF, and running models efficiently on available hardware.'
    },
    llmapps: {
      tab: 'LLM Application Engineering',
      kicker: 'LLM Application Engineering',
      desc: 'Patterns and APIs I use to build reliable LLM-powered application features.',
      groups: [
        { title: 'Application patterns', chips: ['Retrieval-Augmented Generation (RAG)', 'Embeddings', 'Vector databases', 'Function calling and tool calling', 'Structured model outputs', 'Prompt engineering', 'Model API integration'] },
        { title: 'Vector search infrastructure', chips: ['Chroma', 'FAISS'] },
        { title: 'APIs and protocols', chips: ['Model Context Protocol (MCP)', 'OpenRouter', 'OpenAI API', 'Google Gemini API'] }
      ],
      note: 'I focus on connecting models to real product workflows: retrieval, structured outputs, tool use, and API integrations. PostgreSQL is used as relational database infrastructure in supporting systems.'
    },
    agents: {
      tab: 'AI Agents & Orchestration',
      kicker: 'AI Agents & Orchestration',
      desc: 'Frameworks and platforms I use to coordinate multi-step AI workflows and agent systems.',
      groups: [
        { title: 'Agent frameworks', chips: ['LangChain', 'LangGraph', 'Haystack', 'OpenAI Agents SDK'] },
        { title: 'Workflow platforms', chips: ['n8n', 'OpenCode'] },
        { title: 'Connected systems', chips: ['Multi-agent systems', 'Agentic workflows'] }
      ],
      note: 'I use these tools to design workflows where models, tools, and application logic work together with clear boundaries.'
    },
    systems: {
      tab: 'Systems & Infrastructure',
      kicker: 'Systems & Infrastructure',
      desc: 'The operating environments and infrastructure I use to build, run, and self-host software.',
      groups: [
        { title: 'Operating systems', chips: ['Linux', 'Arch Linux'] },
        { title: 'Containerization and hosting', chips: ['Docker and Docker Compose', 'Self-hosted infrastructure'] },
        { title: 'Networking and access', chips: ['Tailscale', 'SSH'] },
        { title: 'Data and development services', chips: ['PostgreSQL', 'Gitea'] }
      ],
      note: 'I maintain a Linux-based self-hosted environment and use containerization, private networking, and versioned services to support development workflows.'
    },
    tooling: {
      tab: 'Developer Tooling & Automation',
      kicker: 'Developer Tooling & Automation',
      desc: 'Tools I use for version control, CI, testing, package management, and automation.',
      groups: [
        { title: 'Version control and CI', chips: ['Git', 'GitHub', 'GitHub Actions'] },
        { title: 'Package and test tooling', chips: ['pnpm', 'Playwright'] },
        { title: 'Automation', chips: ['n8n'] }
      ],
      note: 'I prefer workflows that make changes easy to verify, automate repetitive steps, and keep projects maintainable over time.'
    }
  };

  var fileItems = $$('.file-item[data-skill]');
  var tabName = $('#workspaceTabName');
  var skillKicker = $('#skillKicker');
  var skillDesc = $('#skillDesc');
  var skillGroups = $('#skillGroups');
  var skillNote = $('#skillNote');

  function renderSkill(key) {
    var data = skillData[key];
    if (!data) return;
    fileItems.forEach(function (btn) { btn.classList.toggle('is-active', btn.getAttribute('data-skill') === key); });
    if (tabName) tabName.textContent = data.tab;
    if (skillKicker) skillKicker.textContent = data.kicker;
    if (skillDesc) skillDesc.textContent = data.desc;
    if (skillNote) skillNote.textContent = data.note;
    if (skillGroups) {
      skillGroups.innerHTML = '';
      data.groups.forEach(function (group) {
        var wrap = document.createElement('div');
        wrap.className = 'skill-group';
        var title = document.createElement('p');
        title.className = 'skill-group-title';
        title.textContent = group.title;
        var chips = document.createElement('div');
        chips.className = 'skill-chips';
        group.chips.forEach(function (name) {
          var span = document.createElement('span');
          span.className = 'chip';
          span.textContent = name;
          chips.appendChild(span);
        });
        wrap.appendChild(title);
        wrap.appendChild(chips);
        skillGroups.appendChild(wrap);
      });
    }
    if (window.ScrollTrigger) window.ScrollTrigger.refresh();
  }
  fileItems.forEach(function (btn) {
    btn.addEventListener('click', function () { renderSkill(btn.getAttribute('data-skill')); });
  });

  
  var typed = $('#typedText');
  if (typed) {
    var phrases = [
      'building applications, developer tools, and AI-assisted workflows',
      'working across systems, automation, and local-first software',
      'exploring LLM applications, retrieval, and agent orchestration'
    ];
    var phraseIndex = 0;
    var charIndex = phrases[0].length;
    var deleting = false;
    var reduce = window.matchMedia('(prefers-reduced-motion: reduce), (max-width: 700px), (pointer: coarse)').matches;
    if (!reduce) {
      setTimeout(function tick() {
        var current = phrases[phraseIndex];
        if (!deleting) {
          charIndex++;
          typed.textContent = current.slice(0, charIndex);
          if (charIndex >= current.length) { deleting = true; setTimeout(tick, 2200); return; }
          setTimeout(tick, 38);
        } else {
          charIndex--;
          typed.textContent = current.slice(0, charIndex);
          if (charIndex <= 0) { deleting = false; phraseIndex = (phraseIndex + 1) % phrases.length; setTimeout(tick, 350); return; }
          setTimeout(tick, 18);
        }
      }, 2200);
    }
  }

  
  function initMotion() {
    var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduce) return;
    if (window.matchMedia('(max-width: 768px), (pointer: coarse)').matches) return;
    if (!window.gsap || !window.ScrollTrigger) return;
    gsap.registerPlugin(ScrollTrigger);

    var blobs = $$('.blob');
    blobs.forEach(function (blob, i) {
      gsap.to(blob, {
        x: i === 0 ? -70 : (i === 1 ? 80 : -30),
        y: i === 0 ? 90 : (i === 1 ? -70 : 60),
        scale: i === 1 ? 1.08 : 0.94,
        ease: 'none',
        scrollTrigger: { trigger: document.body, start: 'top top', end: 'bottom bottom', scrub: 1.2 }
      });
    });

    gsap.to('.grid-overlay', {
      y: 120,
      opacity: 0.55,
      ease: 'none',
      scrollTrigger: { trigger: document.body, start: 'top top', end: 'bottom bottom', scrub: 1.5 }
    });

    gsap.from('.hero-line', { y: 40, opacity: 0, duration: 0.9, stagger: 0.12, ease: 'power3.out', delay: 0.1 });
    gsap.from('.hero-lead, .terminal-line, .hero-actions, .hero-meta', { y: 24, opacity: 0, duration: 0.8, stagger: 0.1, ease: 'power2.out', delay: 0.35 });
    gsap.from('.hero-right', { y: 30, opacity: 0, duration: 1, ease: 'power3.out', delay: 0.25 });

    var heroTl = gsap.timeline({
      scrollTrigger: { trigger: '.scene-hero', start: 'top top', end: '+=75%', scrub: true, pin: false }
    });
    heroTl.to('.hero-right', { y: -90, x: -30, scale: 0.96, ease: 'none' }, 0);
    heroTl.to('.hero-left', { y: -30, ease: 'none' }, 0);
    heroTl.to('.scroll-hint', { opacity: 0, y: 20, ease: 'none' }, 0);

    gsap.utils.toArray('.scene').forEach(function (scene) {
      if (scene.classList.contains('scene-hero')) return;
      var items = scene.querySelectorAll('.section-label, .eyebrow, .section-title, .section-desc, .about-copy .body-text, .about-stats, .window-note, .workspace, .project-card, .weekly-wrap, .projects-block, .expertise-card, .contact-copy, .contact-right > *');
      gsap.from(items, {
        y: 34,
        opacity: 0,
        duration: 0.8,
        stagger: 0.06,
        ease: 'power2.out',
        scrollTrigger: { trigger: scene, start: 'top 78%', once: true }
      });
    });

    
    gsap.to('.window-code', {
      y: -10,
      boxShadow: '0 32px 90px rgba(17,24,39,.2)',
      ease: 'none',
      scrollTrigger: { trigger: '.scene-about', start: 'top 85%', end: 'top 30%', scrub: true }
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initMotion);
  } else {
    initMotion();
  }
})();
