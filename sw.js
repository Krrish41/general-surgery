// An early version of this site kept an offline copy. This file removes that copy, so every visitor gets the current site.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k.startsWith('surgery')).map((k) => caches.delete(k))))
      .then(() => self.registration.unregister())
      .then(() => self.clients.matchAll({ type: 'window' }))
      .then((tabs) => Promise.all(tabs.map((tab) => tab.navigate(tab.url))))
  );
});
