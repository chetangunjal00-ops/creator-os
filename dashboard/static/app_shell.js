(() => {
  const root = document.querySelector('.min-h-screen.lg\\:flex');
  const sidebar = root ? root.querySelector('aside') : document.querySelector('aside');
  const main = root ? root.querySelector('main') : document.querySelector('main');

  function labelFromPage() {
    const title = document.querySelector('h1, h2');
    return title ? title.textContent.trim() : 'Creator OS';
  }

  function escapeHtml(value) {
    return String(value ?? '').replace(/[&<>"]/g, character => ({
      '&': '&amp;',
      '<': '&lt;',
      '>': '&gt;',
      '"': '&quot;'
    }[character]));
  }

  function ensureMobileShell() {
    if (!sidebar || !main || document.getElementById('mobileTopbar')) return;
    sidebar.id = sidebar.id || 'appSidebar';
    sidebar.classList.add('app-sidebar');
    main.classList.add('app-main');

    const topbar = document.createElement('div');
    topbar.id = 'mobileTopbar';
    topbar.className = 'mobile-topbar';
    topbar.innerHTML = `
      <button id="sidebarToggle" class="hamburger-button" type="button" aria-controls="${sidebar.id}" aria-expanded="false">
        <span></span><span></span><span></span>
      </button>
      <div>
        <span>Creator OS</span>
        <strong>${escapeHtml(labelFromPage())}</strong>
      </div>
      <a href="/" aria-label="Dashboard">OS</a>
    `;

    const backdrop = document.createElement('button');
    backdrop.id = 'sidebarBackdrop';
    backdrop.className = 'sidebar-backdrop';
    backdrop.type = 'button';
    backdrop.setAttribute('aria-label', 'Close navigation');

    document.body.prepend(backdrop);
    document.body.prepend(topbar);

    const toggle = document.getElementById('sidebarToggle');
    const setOpen = open => {
      document.body.classList.toggle('sidebar-open', open);
      toggle.setAttribute('aria-expanded', String(open));
    };
    toggle.addEventListener('click', () => setOpen(!document.body.classList.contains('sidebar-open')));
    backdrop.addEventListener('click', () => setOpen(false));
    sidebar.querySelectorAll('a').forEach(link => link.addEventListener('click', () => setOpen(false)));
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape') setOpen(false);
    });
  }

  function focusFirst(selector) {
    const target = document.querySelector(selector);
    if (!target) return false;
    target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    window.setTimeout(() => target.focus({ preventScroll: true }), 240);
    return true;
  }

  function runQuickAction(action) {
    const path = window.location.pathname;
    if (action === 'upload') {
      const upload = document.getElementById('assetUploadInput');
      if (upload) {
        upload.click();
        return;
      }
      window.location.href = '/influencers/gianna/assets';
    }
    if (action === 'prompt') {
      if (focusFirst('#promptForm input[name="title"]')) return;
      window.location.href = path.includes('/influencers/') ? `${path.split('/').slice(0, 3).join('/')}#prompts` : '/influencers/gianna#prompts';
    }
    if (action === 'task' || action === 'workflow') {
      if (focusFirst('#workflowForm input[name="title"], input[name="title"]')) return;
      window.location.href = '/influencers/gianna#workflow';
    }
    if (action === 'schedule') {
      if (focusFirst('#calendarForm input[name="title"]')) return;
      window.location.href = '/production#calendar';
    }
    if (action === 'export') {
      if (focusFirst('#exportPackForm input[name="title"]')) return;
      window.location.href = '/production#exports';
    }
    if (action === 'ai') {
      if (focusFirst('#promptAssistantForm textarea[name="prompt"]')) return;
      window.location.href = '/ai';
    }
  }

  function ensureBottomNavigation() {
    // Don't create bottom nav if mobile.js is handling mobile navigation
    if (window.innerWidth <= 1024 || document.querySelector('.mobile-bottom-nav')) {
      return;
    }

    if (document.getElementById('mobileBottomNav')) return;
    const nav = document.createElement('nav');
    nav.id = 'mobileBottomNav';
    nav.className = 'mobile-bottom-nav';
    nav.setAttribute('aria-label', 'Mobile navigation');
    nav.innerHTML = `
      <a href="/">Dashboard</a>
      <a href="/production">Production</a>
      <a href="/ai">AI</a>
      <a href="/influencers/gianna/assets">Assets</a>
      <a href="/prompts">Prompts</a>
      <a href="/#settings">Settings</a>
    `;
    document.body.append(nav);
  }

  function ensureCommandBar() {
    if (document.getElementById('commandBar') || document.getElementById('shellCommandBar')) return;
    let activeIndex = -1;
    let timer;
    const command = document.createElement('aside');
    command.id = 'shellCommandBar';
    command.className = 'command-bar';
    command.setAttribute('aria-hidden', 'true');
    command.innerHTML = `
      <div class="command-bar-backdrop" data-shell-command-close></div>
      <section class="command-bar-panel">
        <div class="panel-head">
          <div>
            <p class="eyebrow">Command Bar</p>
            <h3 class="panel-title">Search Creator OS</h3>
          </div>
          <button class="muted-button" type="button" data-shell-command-close>Close</button>
        </div>
        <input id="shellCommandInput" class="field mt-5" placeholder="Search prompts, assets, AI models, workflow items, influencers, and tasks">
        <div id="shellCommandResults" class="mt-5 grid gap-3">
          <div class="empty-card">Press Ctrl + K to search the local operating system.</div>
        </div>
      </section>
    `;
    document.body.append(command);

    const input = document.getElementById('shellCommandInput');
    const results = document.getElementById('shellCommandResults');
    const resultLinks = () => [...results.querySelectorAll('[data-shell-command-result]')];
    const setActive = index => {
      const links = resultLinks();
      if (!links.length) {
        activeIndex = -1;
        return;
      }
      activeIndex = (index + links.length) % links.length;
      links.forEach((link, linkIndex) => {
        link.classList.toggle('is-active', linkIndex === activeIndex);
        if (linkIndex === activeIndex) link.scrollIntoView({ block: 'nearest' });
      });
    };
    const close = () => {
      command.classList.remove('is-open');
      command.setAttribute('aria-hidden', 'true');
      activeIndex = -1;
    };
    const open = () => {
      command.classList.add('is-open');
      command.setAttribute('aria-hidden', 'false');
      window.setTimeout(() => input.focus(), 40);
      setActive(0);
    };
    const render = data => {
      results.innerHTML = data.items.length
        ? data.items.map((item, index) => `<a class="search-result" href="${escapeHtml(item.url)}" data-shell-command-result="${index}"><span>${escapeHtml(item.type)}</span><strong>${escapeHtml(item.title)}</strong><p>${escapeHtml(item.detail)}</p></a>`).join('')
        : '<div class="empty-card">No local records found.</div>';
      setActive(data.items.length ? 0 : -1);
    };
    const search = value => {
      window.clearTimeout(timer);
      timer = window.setTimeout(async () => {
        if (!value.trim()) {
          results.innerHTML = '<div class="empty-card">Search prompts, assets, AI models, workflow items, influencers, and tasks.</div>';
          setActive(-1);
          return;
        }
        const response = await fetch(`/api/search?q=${encodeURIComponent(value)}`);
        if (!response.ok) return;
        render(await response.json());
      }, 140);
    };

    input.addEventListener('input', event => search(event.target.value));
    input.addEventListener('keydown', event => {
      if (event.key === 'ArrowDown') {
        event.preventDefault();
        setActive(activeIndex + 1);
      }
      if (event.key === 'ArrowUp') {
        event.preventDefault();
        setActive(activeIndex - 1);
      }
      if (event.key === 'Enter') {
        event.preventDefault();
        const target = resultLinks()[activeIndex];
        if (target) window.location.href = target.href;
      }
    });
    command.addEventListener('click', event => {
      if (event.target.closest('[data-shell-command-close]')) close();
      const result = event.target.closest('[data-shell-command-result]');
      if (result) activeIndex = Number(result.dataset.shellCommandResult);
    });
    document.addEventListener('keydown', event => {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
        event.preventDefault();
        open();
      }
      if (event.key === 'Escape') close();
    });
  }

  function registerServiceWorker() {
    if (!('serviceWorker' in navigator) || !window.isSecureContext) return;
    navigator.serviceWorker.register('/service-worker.js').catch(() => {});
  }

  document.addEventListener('DOMContentLoaded', () => {
    ensureMobileShell();
    ensureBottomNavigation();
    ensureQuickActions();
    ensureCommandBar();
    registerServiceWorker();
  });
})();
