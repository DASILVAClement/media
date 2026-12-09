// Service worker sans cache, comme ceux de Daily et Patrimoine : l'app passe par la connexion Pocket ID, et une copie
// en cache s'ouvrirait sans elle. Il est là pour que l'app soit installable et pour les notifications à venir.

self.addEventListener('install', () => self.skipWaiting())

self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()))
