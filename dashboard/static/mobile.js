(() => {
  'use strict';

  // Mobile Bottom Navigation
  function initMobileNavigation() {
    // Check if navigation already exists
    if (document.querySelector('.mobile-bottom-nav')) {
      return;
    }

    const currentPath = window.location.pathname;
    const navItems = [
      { path: '/', label: 'Dashboard', icon: 'M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2H5a2 2 0 00-2 2z' },
      { path: '/production', label: 'Production', icon: 'M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z' },
      { path: '/ai', label: 'AI', icon: 'M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z' },
      { path: '/influencers/gianna/assets', label: 'Assets', icon: 'M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z' },
      { path: '#queue', label: 'Queue', icon: 'M12 6V4m0 2a2 2 0 100 4m0-4a2 2 0 110 4m-6 8a2 2 0 100-4m0 4a2 2 0 100 4m0-4v2m0-6V4m6 6v10m6-2a2 2 0 100-4m0 4a2 2 0 100 4m0-4v2m0-6V4' }
    ];

    const navHTML = `
      <nav class="mobile-bottom-nav">
        <div class="mobile-nav-grid">
          ${navItems.map(item => `
            <a href="${item.path}" class="mobile-nav-item ${currentPath === item.path || (item.path === '/' && currentPath === '/') ? 'active' : ''}" data-path="${item.path}">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="${item.icon}"></path>
              </svg>
              <span class="nav-label">${item.label}</span>
            </a>
          `).join('')}
        </div>
      </nav>
    `;

    document.body.insertAdjacentHTML('beforeend', navHTML);

    // Handle navigation clicks
    document.querySelectorAll('.mobile-nav-item').forEach(item => {
      item.addEventListener('click', (e) => {
        const path = e.currentTarget.dataset.path;
        if (path.startsWith('#')) {
          e.preventDefault();
          const target = document.querySelector(path);
          if (target) {
            target.scrollIntoView({ behavior: 'smooth' });
          }
        }
      });
    });
  }

  // Floating AI Assistant Button
  function initFloatingAIButton() {
    // Check if AI button already exists
    if (document.getElementById('aiAssistantButton')) {
      return;
    }

    const aiButtonHTML = `
      <button class="floating-ai-button" id="aiAssistantButton" aria-label="Open AI Assistant">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"></path>
        </svg>
      </button>
    `;

    document.body.insertAdjacentHTML('beforeend', aiButtonHTML);
    document.getElementById('aiAssistantButton').addEventListener('click', openAIDrawer);
  }

  // AI Chat Drawer
  let aiDrawer = null;

  function initAIDrawer() {
    // Check if AI drawer already exists
    if (document.getElementById('aiDrawer')) {
      aiDrawer = document.getElementById('aiDrawer');
      return;
    }

    const drawerHTML = `
      <div class="ai-drawer" id="aiDrawer">
        <div class="ai-drawer-header">
          <div class="ai-drawer-handle"></div>
          <h2 class="ai-drawer-title">AI Assistant</h2>
          <button class="ai-drawer-close" id="aiDrawerClose">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <line x1="18" y1="6" x2="6" y2="18"></line>
              <line x1="6" y1="6" x2="18" y2="18"></line>
            </svg>
          </button>
        </div>
        <div class="ai-chat-messages" id="aiChatMessages">
          <div class="ai-message assistant animate-slide-in-up">
            Hello! I'm your AI assistant. How can I help you with your creator workflow today?
          </div>
        </div>
        <div class="ai-input-area">
          <form class="ai-input-form" id="aiInputForm">
            <textarea
              class="ai-input"
              id="aiInput"
              placeholder="Ask me anything about your content creation..."
              rows="1"
              maxlength="500"
            ></textarea>
            <button type="submit" class="ai-send-button" id="aiSendButton">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <line x1="22" y1="2" x2="11" y2="13"></line>
                <polygon points="22,2 15,22 11,13 2,9"></polygon>
              </svg>
            </button>
          </form>
        </div>
      </div>
    `;

    document.body.insertAdjacentHTML('beforeend', drawerHTML);
    aiDrawer = document.getElementById('aiDrawer');

    // Event listeners
    document.getElementById('aiDrawerClose').addEventListener('click', closeAIDrawer);
    document.getElementById('aiInputForm').addEventListener('submit', handleAISubmit);
    document.getElementById('aiInput').addEventListener('input', autoResizeTextarea);
    document.getElementById('aiInput').addEventListener('keydown', handleKeyDown);

    // Touch gestures for drawer
    let startY = 0;
    let currentY = 0;
    let isDragging = false;

    const handleStart = (e) => {
      startY = e.touches ? e.touches[0].clientY : e.clientY;
      isDragging = true;
    };

    const handleMove = (e) => {
      if (!isDragging) return;
      currentY = e.touches ? e.touches[0].clientY : e.clientY;
      const diff = currentY - startY;
      if (diff > 0) {
        aiDrawer.style.transform = `translateY(${diff}px)`;
      }
    };

    const handleEnd = () => {
      if (!isDragging) return;
      isDragging = false;
      const diff = currentY - startY;
      if (diff > 100) {
        closeAIDrawer();
      } else {
        aiDrawer.style.transform = '';
      }
    };

    aiDrawer.addEventListener('touchstart', handleStart, { passive: true });
    aiDrawer.addEventListener('touchmove', handleMove, { passive: true });
    aiDrawer.addEventListener('touchend', handleEnd);

    // Click outside to close
    aiDrawer.addEventListener('click', (e) => {
      if (e.target === aiDrawer) {
        closeAIDrawer();
      }
    });
  }

  function openAIDrawer() {
    if (!aiDrawer) initAIDrawer();
    aiDrawer.classList.add('open');
    document.body.style.overflow = 'hidden';
    document.getElementById('aiInput').focus();
  }

  function closeAIDrawer() {
    if (aiDrawer) {
      aiDrawer.classList.remove('open');
      document.body.style.overflow = '';
    }
  }

  function handleAISubmit(e) {
    e.preventDefault();
    const input = document.getElementById('aiInput');
    const message = input.value.trim();
    if (!message) return;

    // Add user message
    addMessage(message, 'user');
    input.value = '';
    autoResizeTextarea();

    // Show loading
    showAILoading();

    // Send to API
    sendAIMessage(message);
  }

  function handleKeyDown(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      document.getElementById('aiInputForm').dispatchEvent(new Event('submit'));
    }
  }

  function autoResizeTextarea() {
    const textarea = document.getElementById('aiInput');
    textarea.style.height = 'auto';
    textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px';
  }

  function addMessage(content, type) {
    const messages = document.getElementById('aiChatMessages');
    const messageEl = document.createElement('div');
    messageEl.className = `ai-message ${type} animate-slide-in-up`;
    messageEl.textContent = content;
    messages.appendChild(messageEl);
    messages.scrollTop = messages.scrollHeight;
  }

  function showAILoading() {
    const messages = document.getElementById('aiChatMessages');
    const loadingEl = document.createElement('div');
    loadingEl.className = 'ai-loading animate-fade-in';
    loadingEl.id = 'aiLoading';
    loadingEl.innerHTML = `
      <div class="ai-loading-dots">
        <span></span>
        <span></span>
        <span></span>
      </div>
      <span>AI is thinking...</span>
    `;
    messages.appendChild(loadingEl);
    messages.scrollTop = messages.scrollHeight;
  }

  function hideAILoading() {
    const loadingEl = document.getElementById('aiLoading');
    if (loadingEl) loadingEl.remove();
  }

  async function sendAIMessage(message) {
    try {
      const response = await fetch('/api/ai/prompt', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          prompt: message,
          context: 'mobile_assistant'
        })
      });

      if (!response.ok) {
        throw new Error('Failed to get AI response');
      }

      const data = await response.json();
      hideAILoading();
      addMessage(data.response || 'I received your message, but couldn\'t generate a response.', 'assistant');
    } catch (error) {
      console.error('AI request failed:', error);
      hideAILoading();
      addMessage('Sorry, I encountered an error. Please try again.', 'assistant');
    }
  }

  // Notification Center
  function initNotificationCenter() {
    // Check if notification elements already exist
    if (document.getElementById('notificationBell') || document.getElementById('notificationsPanel')) {
      return;
    }

    const bellHTML = `
      <button class="notification-bell" id="notificationBell">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"></path>
          <path d="M13.73 21a2 2 0 0 1-3.46 0"></path>
        </svg>
        <span class="notification-badge" id="notificationBadge" style="display: none;">0</span>
      </button>
    `;

    // Add to header
    const header = document.querySelector('header');
    if (header) {
      const headerRight = header.querySelector('.grid.grid-cols-2.sm\\:grid-cols-4');
      if (headerRight) {
        headerRight.insertAdjacentHTML('afterbegin', bellHTML);
      }
    }

    const panelHTML = `
      <div class="notifications-panel" id="notificationsPanel">
        <div class="notifications-header">Notifications</div>
        <div class="notifications-list" id="notificationsList">
          <div class="notification-item unread">
            <div class="notification-title">Welcome to Creator OS!</div>
            <div class="notification-message">Your mobile AI experience is now active.</div>
            <div class="notification-time">Just now</div>
          </div>
        </div>
      </div>
    `;

    document.body.insertAdjacentHTML('beforeend', panelHTML);

    document.getElementById('notificationBell').addEventListener('click', toggleNotifications);

    // Mock notifications
    setTimeout(() => addMockNotification('Render complete', 'Your latest video render has finished.'), 5000);
    setTimeout(() => addMockNotification('Prompt generated', 'AI generated 3 new prompt variations.'), 10000);
    setTimeout(() => addMockNotification('Upload finished', 'Asset upload to Gianna profile completed.'), 15000);
  }

  function toggleNotifications() {
    const panel = document.getElementById('notificationsPanel');
    panel.classList.toggle('open');

    // Mark as read
    document.querySelectorAll('.notification-item.unread').forEach(item => {
      item.classList.remove('unread');
    });
    updateNotificationBadge();
  }

  function addMockNotification(title, message) {
    const list = document.getElementById('notificationsList');
    const item = document.createElement('div');
    item.className = 'notification-item unread animate-slide-in-down';
    item.innerHTML = `
      <div class="notification-title">${title}</div>
      <div class="notification-message">${message}</div>
      <div class="notification-time">Just now</div>
    `;
    list.insertBefore(item, list.firstChild);
    updateNotificationBadge();
  }

  function updateNotificationBadge() {
    const unreadCount = document.querySelectorAll('.notification-item.unread').length;
    const badge = document.getElementById('notificationBadge');
    if (unreadCount > 0) {
      badge.textContent = unreadCount > 9 ? '9+' : unreadCount;
      badge.style.display = 'flex';
    } else {
      badge.style.display = 'none';
    }
  }

  // Quick Create Modal
  function initQuickCreateModal() {
    // Check if quick create modal already exists
    if (document.getElementById('quickCreateModal') || document.getElementById('quickCreateButton')) {
      return;
    }

    const modalHTML = `
      <div class="quick-create-modal" id="quickCreateModal">
        <div class="quick-create-panel animate-scale-in">
          <div class="quick-create-header">
            <h2 class="quick-create-title">Quick Create</h2>
            <p class="quick-create-subtitle">Start something new</p>
          </div>
          <div class="quick-create-actions">
            <a href="/influencers/gianna#prompts" class="quick-create-action">
              <div class="quick-create-action-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"></path>
                </svg>
              </div>
              <div class="quick-create-action-content">
                <h3>Create Prompt</h3>
                <p>Generate new AI prompt for content creation</p>
              </div>
            </a>
            <a href="#dailyTaskForm" class="quick-create-action" onclick="document.querySelector('#dailyTaskForm input').focus(); return false;">
              <div class="quick-create-action-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                  <polyline points="14,2 14,8 20,8"></polyline>
                  <line x1="16" y1="13" x2="8" y2="13"></line>
                  <line x1="16" y1="17" x2="8" y2="17"></line>
                  <polyline points="10,9 9,9 8,9"></polyline>
                </svg>
              </div>
              <div class="quick-create-action-content">
                <h3>Create Task</h3>
                <p>Add a new task to your daily workflow</p>
              </div>
            </a>
            <a href="/influencers/gianna/assets" class="quick-create-action">
              <div class="quick-create-action-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                  <polyline points="14,2 14,8 20,8"></polyline>
                  <line x1="12" y1="18" x2="12" y2="12"></line>
                  <line x1="9" y1="15" x2="15" y2="15"></line>
                </svg>
              </div>
              <div class="quick-create-action-content">
                <h3>Upload Asset</h3>
                <p>Upload images, videos, or other media files</p>
              </div>
            </a>
            <a href="/production#workflow" class="quick-create-action">
              <div class="quick-create-action-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"></path>
                  <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"></path>
                </svg>
              </div>
              <div class="quick-create-action-content">
                <h3>Add Workflow Item</h3>
                <p>Create a new item in your content workflow</p>
              </div>
            </a>
          </div>
        </div>
      </div>
    `;

    document.body.insertAdjacentHTML('beforeend', modalHTML);

    // Add quick create button to mobile nav or floating
    const quickCreateBtn = document.createElement('button');
    quickCreateBtn.className = 'floating-ai-button';
    quickCreateBtn.id = 'quickCreateButton';
    quickCreateBtn.style.bottom = '180px';
    quickCreateBtn.style.right = '20px';
    quickCreateBtn.style.background = 'linear-gradient(135deg, #10b981, #059669)';
    quickCreateBtn.innerHTML = `
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <line x1="12" y1="5" x2="12" y2="19"></line>
        <line x1="5" y1="12" x2="19" y2="12"></line>
      </svg>
    `;
    quickCreateBtn.setAttribute('aria-label', 'Quick Create');
    document.body.appendChild(quickCreateBtn);

    quickCreateBtn.addEventListener('click', () => {
      document.getElementById('quickCreateModal').classList.add('open');
    });

    // Close modal when clicking outside
    document.getElementById('quickCreateModal').addEventListener('click', (e) => {
      if (e.target.id === 'quickCreateModal') {
        e.target.classList.remove('open');
      }
    });
  }

  // Mobile Optimizations
  function initMobileOptimizations() {
    // Prevent zoom on input focus on iOS
    const viewport = document.querySelector('meta[name="viewport"]');
    if (viewport) {
      viewport.setAttribute('content', 'width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no');
    }

    // Better scrolling on mobile
    document.body.style.webkitOverflowScrolling = 'touch';

    // Handle orientation changes
    window.addEventListener('orientationchange', () => {
      setTimeout(() => {
        window.scrollTo(0, 0);
      }, 100);
    });

    // Add swipe gestures for navigation
    let startX = 0;
    let startY = 0;

    document.addEventListener('touchstart', (e) => {
      startX = e.touches[0].clientX;
      startY = e.touches[0].clientY;
    }, { passive: true });

    document.addEventListener('touchend', (e) => {
      if (!startX || !startY) return;

      const endX = e.changedTouches[0].clientX;
      const endY = e.changedTouches[0].clientY;
      const diffX = startX - endX;
      const diffY = startY - endY;

      // Horizontal swipe (navigation)
      if (Math.abs(diffX) > Math.abs(diffY) && Math.abs(diffX) > 50) {
        if (diffX > 0) {
          // Swipe left - next page
          navigateToNextPage();
        } else {
          // Swipe right - previous page
          navigateToPreviousPage();
        }
      }

      startX = 0;
      startY = 0;
    }, { passive: true });
  }

  function navigateToNextPage() {
    const pages = ['/', '/production', '/ai', '/influencers/gianna'];
    const currentIndex = pages.indexOf(window.location.pathname);
    if (currentIndex < pages.length - 1) {
      window.location.href = pages[currentIndex + 1];
    }
  }

  function navigateToPreviousPage() {
    const pages = ['/', '/production', '/ai', '/influencers/gianna'];
    const currentIndex = pages.indexOf(window.location.pathname);
    if (currentIndex > 0) {
      window.location.href = pages[currentIndex - 1];
    }
  }

  // PWA Enhancements
  function initPWAEnhancements() {
    // Handle install prompt
    let deferredPrompt;

    window.addEventListener('beforeinstallprompt', (e) => {
      e.preventDefault();
      deferredPrompt = e;

      // Show install button
      const installButton = document.createElement('button');
      installButton.className = 'muted-button';
      installButton.textContent = 'Install App';
      installButton.style.position = 'fixed';
      installButton.style.top = '20px';
      installButton.style.right = '20px';
      installButton.style.zIndex = '1001';

      installButton.addEventListener('click', () => {
        deferredPrompt.prompt();
        deferredPrompt.userChoice.then((choiceResult) => {
          if (choiceResult.outcome === 'accepted') {
            console.log('User accepted the install prompt');
          }
          deferredPrompt = null;
          installButton.remove();
        });
      });

      document.body.appendChild(installButton);

      // Auto-hide after 10 seconds
      setTimeout(() => {
        if (installButton.parentNode) {
          installButton.remove();
        }
      }, 10000);
    });

    // Handle app installed
    window.addEventListener('appinstalled', () => {
      console.log('PWA was installed');
    });

    // Detect standalone mode
    if (window.matchMedia('(display-mode: standalone)').matches) {
      document.body.classList.add('standalone-mode');
    }
  }

  // Initialize all mobile features
  function init() {
    // Only initialize on mobile/tablet
    if (window.innerWidth <= 1024) {
      initMobileNavigation();
      initFloatingAIButton();
      initAIDrawer();
      initNotificationCenter();
      initQuickCreateModal();
      initMobileOptimizations();
      initPWAEnhancements();
    }

    // Handle window resize
    window.addEventListener('resize', () => {
      if (window.innerWidth <= 1024) {
        // Only initialize if mobile elements don't exist
        if (!document.querySelector('.mobile-bottom-nav')) {
          initMobileNavigation();
        }
        if (!document.getElementById('aiAssistantButton')) {
          initFloatingAIButton();
        }
        if (!document.getElementById('aiDrawer')) {
          initAIDrawer();
        }
        if (!document.getElementById('notificationBell')) {
          initNotificationCenter();
        }
        if (!document.getElementById('quickCreateModal')) {
          initQuickCreateModal();
        }
        if (!document.body.style.webkitOverflowScrolling) {
          initMobileOptimizations();
        }
      } else {
        // Remove mobile elements on desktop
        document.querySelectorAll('.mobile-bottom-nav, .floating-ai-button, .ai-drawer, .notifications-panel, .quick-create-modal').forEach(el => el.remove());
        // Also remove notification bell from header
        document.getElementById('notificationBell')?.remove();
      }
    });
  }

  // Initialize when DOM is ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

  // Export functions for global access
  window.CreatorOS = window.CreatorOS || {};
  window.CreatorOS.mobile = {
    openAIDrawer,
    closeAIDrawer,
    toggleNotifications
  };
})();