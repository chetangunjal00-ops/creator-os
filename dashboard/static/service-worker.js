const CREATOR_OS_CACHE = 'creator-os-mobile-ai-v2';
const STATIC_SHELL = [
  '/',
  '/production',
  '/ai',
  '/prompts',
  '/influencers/gianna',
  '/influencers/gianna/assets',
  '/manifest.json',
  '/static/styles.css',
  '/static/production.js',
  '/static/ai.js',
  '/static/workspace.js',
  '/static/media_pipeline.js',
  '/static/app_shell.js',
  '/static/mobile.js',
  '/static/ai_assistant.js',
  '/static/icon.svg',
  '/static/maskable-icon.svg'
];

// Mobile-specific cache for offline AI responses
const AI_CACHE = 'creator-os-ai-cache-v1';
const MAX_AI_CACHE_SIZE = 50;

self.addEventListener('install', event => {
  event.waitUntil(
    Promise.all([
      caches.open(CREATOR_OS_CACHE)
        .then(cache => cache.addAll(STATIC_SHELL)),
      caches.open(AI_CACHE)
    ])
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(
        keys.filter(key => !key.includes('creator-os') || key !== CREATOR_OS_CACHE && key !== AI_CACHE)
          .map(key => caches.delete(key))
      ))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', event => {
  const request = event.request;
  if (request.method !== 'GET') return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;

  // Handle API requests with network-first strategy
  if (url.pathname.startsWith('/api/')) {
    event.respondWith(
      fetch(request)
        .then(response => {
          // Cache successful AI responses for offline use
          if (url.pathname.includes('/ai/') && response.ok) {
            const responseClone = response.clone();
            caches.open(AI_CACHE).then(cache => {
              cache.put(request, responseClone);
              // Clean up old cache entries
              limitCacheSize(AI_CACHE, MAX_AI_CACHE_SIZE);
            });
          }
          return response;
        })
        .catch(() => {
          // Fallback to cache for AI requests
          if (url.pathname.includes('/ai/')) {
            return caches.match(request);
          }
          return new Response(JSON.stringify({ error: 'Offline' }), {
            status: 503,
            headers: { 'Content-Type': 'application/json' }
          });
        })
    );
    return;
  }

  // Handle media requests with cache-first strategy
  if (url.pathname.startsWith('/media/')) {
    event.respondWith(
      caches.match(request)
        .then(cached => cached || fetch(request).then(response => {
          if (response.ok) {
            const copy = response.clone();
            caches.open(CREATOR_OS_CACHE).then(cache => cache.put(request, copy));
          }
          return response;
        }))
    );
    return;
  }

  // Default cache-first strategy for static assets
  event.respondWith(
    caches.match(request)
      .then(cached => cached || fetch(request).then(response => {
        if (response.ok && (request.destination === 'document' || request.destination === 'script' || request.destination === 'style')) {
          const copy = response.clone();
          caches.open(CREATOR_OS_CACHE).then(cache => cache.put(request, copy));
        }
        return response;
      }))
  );
});

// Background sync for AI queue
self.addEventListener('sync', event => {
  if (event.tag === 'ai-queue-sync') {
    event.waitUntil(syncAIQueue());
  }
});

// Push notifications for AI completions
self.addEventListener('push', event => {
  if (!event.data) return;

  const data = event.data.json();
  const options = {
    body: data.body,
    icon: '/static/icon.svg',
    badge: '/static/icon.svg',
    vibrate: [200, 100, 200],
    data: data.url,
    actions: [
      { action: 'view', title: 'View' },
      { action: 'dismiss', title: 'Dismiss' }
    ]
  };

  event.waitUntil(
    self.registration.showNotification(data.title, options)
  );
});

// Handle notification clicks
self.addEventListener('notificationclick', event => {
  event.notification.close();

  if (event.action === 'view') {
    event.waitUntil(
      clients.openWindow(event.notification.data || '/')
    );
  }
});

// Periodic background fetch for AI model updates
self.addEventListener('periodicsync', event => {
  if (event.tag === 'ai-model-update') {
    event.waitUntil(updateAIModels());
  }
});

// Helper functions
async function limitCacheSize(cacheName, maxSize) {
  const cache = await caches.open(cacheName);
  const keys = await cache.keys();

  if (keys.length > maxSize) {
    await cache.delete(keys[0]);
    return limitCacheSize(cacheName, maxSize);
  }
}

async function syncAIQueue() {
  // Sync pending AI jobs when back online
  try {
    const response = await fetch('/api/ai/queue/sync', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' }
    });
    return response.ok;
  } catch (error) {
    console.error('AI queue sync failed:', error);
    return false;
  }
}

async function updateAIModels() {
  // Check for AI model updates in background
  try {
    const response = await fetch('/api/ai/models/check-updates');
    if (response.ok) {
      const clients = await self.clients.matchAll();
      clients.forEach(client => {
        client.postMessage({ type: 'ai-models-updated' });
      });
    }
  } catch (error) {
    console.error('AI model update check failed:', error);
  }
}

// Message handling for client communication
self.addEventListener('message', event => {
  if (event.data && event.data.type === 'skip-waiting') {
    self.skipWaiting();
  }
});
