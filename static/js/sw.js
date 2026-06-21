const CACHE_NAME = 'clinique-perle-cache-v2';
const PRECACHE_URLS = [
  '/offline.html',
  '/static/css/notifications.css',
  '/static/js/notifications.js',
  '/static/img/avatar.png',
  '/static/css/landing.css',
  '/static/js/landing.js',
  '/static/img/pill.svg',
  // vendor assets for offline
  '/static/vendor/daisyui.full.min.css',
  '/static/vendor/fontawesome.all.min.css',
  '/static/vendor/aos.css',
  '/static/vendor/aos.js',
  '/static/vendor/fullcalendar.min.css',
  '/static/vendor/fullcalendar.min.js',
  '/static/vendor/lottie-player.js'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(PRECACHE_URLS))
  );
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  // cleanup old caches
  event.waitUntil(
    caches.keys().then(keys => Promise.all(
      keys.filter(k => k !== CACHE_NAME).map(k => caches.delete(k))
    ))
  );
  event.waitUntil(self.clients.claim());
});

self.addEventListener('fetch', (event) => {
  const url = new URL(event.request.url);

  // For navigation requests, try network first then fallback to offline page
  if (event.request.mode === 'navigate') {
    event.respondWith(
      fetch(event.request).then(resp => resp).catch(() => caches.match('/offline.html'))
    );
    return;
  }

  // For same-origin static resources, try cache first then network
  if (url.origin === location.origin) {
    event.respondWith(
      caches.match(event.request).then((resp) => resp || fetch(event.request))
    );
  }
});

self.addEventListener('message', (event) => {
  const data = event.data;
  if (data && data.type === 'showNotification') {
    const title = data.title || 'Notification';
    const opts = data.options || { body: data.body || '' };
    self.registration.showNotification(title, opts);
  }
});

self.addEventListener('push', function(event){
  let data = {};
  try{ data = event.data.json(); } catch(e) { data = { title: 'Notification', body: event.data.text() } }
  const title = data.title || 'Perle du Nord';
  const options = { body: data.body || 'Vous avez une notification.', tag: data.tag };
  event.waitUntil(self.registration.showNotification(title, options));
});
