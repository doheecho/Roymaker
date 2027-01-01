// ── 로이메이커 Service Worker: 3D 모델(.glb) 전용 영구 캐시 ──
// - HTML / JS / CSS / CSV / TSV / JSON 등은 캐시하지 않고 항상 네트워크로 통과시켜 데이터·코드 갱신 꼬임을 방지한다.
// - .glb 파일(models/*.glb, trains/*.glb)만 전용 Cache Storage(roymaker-glb-v1)에 영구 보관해
//   PC·휴대폰 모두 한 번 다운로드한 3D 모델을 재접속·재방문 시 네트워크 없이 즉시 불러온다.
// - 같은 .glb 경로의 버전 쿼리(?v=...)가 바뀌면 새 버전을 저장하면서 이전 버전 캐시만 자동 정리한다.
const GLB_CACHE_NAME = "roymaker-glb-v1";

self.addEventListener("install", () => self.skipWaiting());

self.addEventListener("activate", (event) => {
  event.waitUntil(
    (async () => {
      try {
        const names = await caches.keys();
        await Promise.all(
          names
            .filter((n) => n.startsWith("roymaker-glb-") && n !== GLB_CACHE_NAME)
            .map((n) => caches.delete(n))
        );
      } catch (_) {}
      await self.clients.claim();
    })()
  );
});

function isCacheableGlbRequest(request) {
  if (request.method !== "GET") return false;
  if (request.headers.has("range")) return false;
  try {
    const url = new URL(request.url);
    if (url.origin !== self.location.origin) return false;
    return url.pathname.toLowerCase().endsWith(".glb");
  } catch (_) {
    return false;
  }
}

async function pruneOldGlbVersions(cache, newUrl) {
  try {
    const keys = await cache.keys();
    await Promise.all(
      keys.map((req) => {
        try {
          const u = new URL(req.url);
          if (u.pathname === newUrl.pathname && u.search !== newUrl.search) {
            return cache.delete(req);
          }
        } catch (_) {}
        return null;
      })
    );
  } catch (_) {}
}

async function handleGlbFetch(request, event) {
  try {
    const url = new URL(request.url);
    const cache = await caches.open(GLB_CACHE_NAME);
    const cached = await cache.match(url.href, { ignoreVary: true });
    if (cached) return cached;

    const res = await fetch(request);
    if (res && res.ok && res.status === 200) {
      const clone = res.clone();
      event.waitUntil(
        cache
          .put(url.href, clone)
          .then(() => pruneOldGlbVersions(cache, url))
          .catch(() => {})
      );
    }
    return res;
  } catch (_) {
    return fetch(request);
  }
}

self.addEventListener("fetch", (event) => {
  if (!isCacheableGlbRequest(event.request)) return;
  event.respondWith(handleGlbFetch(event.request, event));
});
