// ── 시작 화면(로딩 메뉴) ──
// 게임을 열면 그림(img/title/title.webp) 위 로딩바가 차오르는 동안 ① 늘 쓰는 3D 파일(지형·단지·이로이·집 둘레 건물·버스·차·사람)을 받고
// ② 거리 모험 동네를 끝까지 지어 둔다(neighborhood3d.js의 prepare3DWorld). 그래서 시작한 뒤에는 거리 모험이 바로 열린다.
// 오른쪽에 공지사항(data/notices.json)을 보여 준다. 다 받으면 "시작" 단추가 켜진다.
// 받은 .glb는 index.html·sw.js의 캐시(roymaker-glb-v1)에 남아서 다음부터는 금방 지나간다.
// 거리 모험(3D)에 처음 들어갈 때 기다리는 화면도 같은 그림과 로딩바를 쓴다. 둘 다 창 전체를 덮어 상단바·메뉴가 보이지 않는다.
// 점검용: 주소 뒤에 ?noboot 을 붙이면 시작 화면 없이 바로 열린다.
(() => {
  performance.setResourceTimingBufferSize?.(3000); // 기본 250개를 넘으면 불러온 파일 목록이 잘려, 저장본이 아직 맞는지 확인할 수 없다
  // 그림을 바꾸면 이 값들을 새 그림에 맞춘다(단위: 그림 픽셀, w×h 기준)
  const ART = {
    src: "img/title/title.webp?v=20270102c", w: 2496, h: 1664,
    bar: [570, 1199, 1440, 87], edge: 11, // 로딩바 자리(x, y, 너비, 높이)와 흰 테두리 두께
    showH: 1600, // 가로 화면에서 늘 보여야 하는 높이(달리는 이로이 발밑까지)
    msgX: 1530, groundY: 1592, // 문구 자리: 가로 화면은 말풍선 오른쪽, 세로 화면은 맨 아래 흙바닥
    note: [1650, 655, 2452, 1170], // 공지 자리(왼쪽, 위, 오른쪽, 아래)
    startX: 2044,
  };
  const CACHE = "roymaker-glb-v1";
  const CODE_BYTES = 21e6; // 코드(.js) 합계 어림값 — 로딩바 앞부분(0~20%)을 채우는 데만 쓴다
  const NEAR_LIMIT = 60e6; // 집 둘레 건물은 가까운 것부터 이만큼까지만 미리 받는다(나머지는 게임 안에서)
  const PARALLEL = 4;
  const SKIP_AFTER_MS = 180000;
  const TRY_KEY = "roymaker-title-tries"; // 짓다가 페이지가 꺼진 횟수 — 두 번 이어지면 짓기를 건너뛰어 게임은 열리게 한다

  // 로딩바 밑 문구 — 지금 받는 것에 맞춰 돌아가며 나온다. 뒤에 (00%)가 붙는다
  const LINES = {
    code: ["이로이월드로 달려가는 중…", "운동화 끈을 꽉 묶는 중…", "책가방을 챙기는 중…"],
    terrain: ["이로이월드로 달려가는 중…", "남산 오르막길을 만드는 중…", "한강에 물을 채우는 중…"],
    home: ["금호파크힐스 단지를 짓는 중…", "엘리베이터를 기다리는 중…"],
    roy: ["이로이 머리를 빗는 중…", "안경을 반짝반짝 닦는 중…"],
    near: ["학교 가는 길을 쓸어 두는 중…", "이로이월드로 달려가는 중…", "분식집 떡볶이를 데우는 중…", "신호등을 켜는 중…"],
    cars: ["버스 시동을 거는 중…", "이로이월드로 달려가는 중…"],
    people: ["동네 친구들을 부르는 중…", "이로이월드로 달려가는 중…"],
    warm: ["집 앞 나무에 물을 주는 중…", "동네 친구들과 인사하는 중…", "거의 다 왔어요…"],
    last: ["거의 다 왔어요…"],
  };
  // 거리 모험이 알려 주는 단계 → [문구, 시작 %, 끝 %]
  const WORLD_STEPS = [
    [/지형과 지도/, "우리 동네 지도를 펼치는 중…", 2, 8],
    [/지형 높이/, "금호동 언덕을 다듬는 중…", 8, 34],
    [/도로와 보도/, "학교 가는 길을 까는 중…", 34, 56],
    [/도로를 지형/, "오르막 내리막길을 맞추는 중…", 56, 72],
    [/선로·다리/, "한강에 다리를 놓는 중…", 72, 82],
    [/건물과 열차/, "버스와 지하철을 깨우는 중…", 82, 98],
  ];

  // 안내 글 → { line, now, next } (모르는 글이면 null)
  function worldStep(text) {
    const step = WORLD_STEPS.find(([re]) => re.test(text));
    if (!step) return null;
    const inner = /\((\d+)%\)/.exec(text);
    return { line: step[1], now: inner ? step[2] + ((step[3] - step[2]) * Number(inner[1])) / 100 : step[2], next: inner ? null : step[3] - 1 };
  }

  const el = (tag, cls, text) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  };
  const pct2 = (p) => `(${String(Math.floor(p)).padStart(2, "0")}%)`;

  // 그림 + 로딩바 + 문구. 그림 속 빈 로딩바 자리에 정확히 겹치도록 화면 크기에 맞춰 직접 자리를 잡는다
  function createArt(root) {
    // 화면이 그림보다 넓으면 양옆을 그림을 뒤집은 흐린 그림으로 잇는다
    const pic = el("div", "ts-pic"), sides = [el("div", "ts-side"), el("div", "ts-side")];
    [pic, ...sides].forEach((n) => { n.style.backgroundImage = `url("${ART.src}")`; });
    const bar = el("div", "ts-bar"), fill = el("div", "ts-fill");
    bar.setAttribute("role", "progressbar");
    bar.setAttribute("aria-label", "불러오기");
    bar.setAttribute("aria-valuemin", "0");
    bar.setAttribute("aria-valuemax", "100");
    bar.append(fill);
    const msg = el("p", "ts-msg");
    root.append(...sides, pic, bar, msg);
    const px = (n, v) => Object.entries(v).forEach(([k, x]) => { n.style[k] = `${Math.round(x * 10) / 10}px`; });
    const api = {
      onLayout: null,
      layout() {
        const W = root.clientWidth, H = root.clientHeight;
        if (!W || !H) return;
        const wide = W / H >= 1.3;
        // 가로 화면: 그림을 거의 다 보여 준다. 세로 화면: 로딩바 너비에 맞추고 아래쪽은 공지 자리로 남긴다
        const s = wide ? Math.min(Math.max(W / ART.w, H / ART.h), H / ART.showH) : Math.max(W / ART.w, Math.min(W / 1510, (H * 0.6) / ART.showH));
        const w = ART.w * s, h = ART.h * s;
        const mid = wide ? ART.w / 2 : ART.bar[0] + ART.bar[2] / 2;
        const x = w <= W ? (W - w) / 2 : Math.min(0, Math.max(W - w, W / 2 - mid * s));
        px(pic, { left: x, top: 0, width: w, height: h });
        sides.forEach((n, k) => { n.hidden = w >= W - 1; px(n, { left: k ? x + w - 30 : x - w + 30, top: -24, width: w, height: H + 48 }); });
        pic.classList.toggle("gap-y", h < H - 1);
        const [bx, by, bw, bh] = ART.bar, e = ART.edge;
        px(bar, { left: x + (bx + e) * s, top: (by + e) * s, width: (bw - e * 2) * s, height: (bh - e * 2) * s });
        const fs = wide ? Math.min(26, Math.max(14, 42 * s)) : 17;
        const text = wide
          ? { left: x + ART.msgX * s, top: (by + bh) * s + 3, width: W - x - ART.msgX * s }
          : { left: 0, top: ART.groundY * s, width: W };
        px(msg, { ...text, fontSize: fs });
        root.classList.toggle("wide", wide);
        api.onLayout?.({ W, H, s, x, wide, px, text, msgBottom: text.top + fs * 1.5 });
      },
      // sec: 이 값까지 가는 데 걸리는 시간(계산하느라 화면이 바쁠 때도 막대는 계속 움직인다)
      set(p, text, sec = 0.35) {
        const v = Math.max(0, Math.min(100, p));
        fill.style.transitionDuration = `${sec}s`;
        fill.style.transform = `translateX(${v - 100}%)`;
        bar.setAttribute("aria-valuenow", String(Math.floor(v)));
        if (text != null && msg.textContent !== text) msg.textContent = text;
      },
    };
    new ResizeObserver(() => api.layout()).observe(root);
    api.layout();
    api.set(0, `${LINES.code[0]} (00%)`, 0);
    return api;
  }

  // ── 거리 모험 첫 입장: 기존 안내 글(#neighborhood3d-loading)이 바뀌는 것을 보고 그림·로딩바로 바꿔 보여 준다 ──
  function wireWorldLoading() {
    const src = document.getElementById("neighborhood3d-loading");
    if (!src) return;
    const root = el("div", "ts-world");
    src.before(root);
    src.classList.add("ts-source");
    const art = createArt(root);
    let top = 0;
    const sync = () => {
      root.hidden = src.hidden;
      root.classList.remove("failed");
      if (src.hidden) return;
      const text = src.textContent || "";
      const step = worldStep(text);
      if (!step) {
        if (/못했/.test(text)) { top = 0; root.classList.add("failed"); art.set(0, text); } // 실패하면 메뉴로 돌아갈 수 있게 창 전체를 덮지 않는다
        return;
      }
      top = Math.max(top, step.now);
      art.set(Math.max(top, step.next ?? 0), `${step.line} ${pct2(top)}`, step.next ? 7 : 0.4);
    };
    new MutationObserver(sync).observe(src, { childList: true, characterData: true, subtree: true, attributes: true, attributeFilter: ["hidden"] });
    sync();
  }

  // ── 공지사항 ──
  async function fillNotices(body) {
    try {
      const res = await fetch("data/notices.json", { cache: "no-cache" });
      if (!res.ok) throw new Error(res.status);
      const data = await res.json();
      body.textContent = "";
      (data.sections || []).forEach((sec) => {
        if (!sec?.items?.length) return;
        body.append(el("h3", "", sec.title || ""));
        const ul = el("ul");
        sec.items.forEach((t) => ul.append(el("li", "", t)));
        body.append(ul);
      });
      if (!body.children.length) throw new Error("빈 공지");
    } catch (err) {
      body.textContent = "지금은 새 공지가 없어요.";
    }
  }

  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  async function boot() {
    const root = document.getElementById("title-screen");
    if (!root) return;
    if (new URLSearchParams(location.search).has("noboot")) { root.remove(); return; }
    document.documentElement.classList.add("ts-lock");

    const art = createArt(root);
    const size = el("p", "ts-size");
    const note = el("section", "ts-note");
    note.setAttribute("aria-label", "공지사항");
    const head = el("div", "ts-note-head"), body = el("div", "ts-note-body");
    const closeBtn = el("button", "ts-note-close", "닫기"), openBtn = el("button", "ts-note-open", "공지 보기");
    const start = el("button", "ts-start", "시작"), skip = el("button", "ts-skip", "기다리지 않고 시작");
    [closeBtn, openBtn, start, skip].forEach((b) => { b.type = "button"; });
    body.tabIndex = 0;
    head.append(el("h2", "", "공지사항"), closeBtn);
    note.append(head, body);
    start.disabled = true;
    skip.hidden = openBtn.hidden = true;
    root.append(size, note, openBtn, start, skip);
    closeBtn.addEventListener("click", () => { note.hidden = true; openBtn.hidden = false; openBtn.focus(); });
    openBtn.addEventListener("click", () => { note.hidden = false; openBtn.hidden = true; closeBtn.focus(); });
    fillNotices(body);

    art.onLayout = ({ W, H, s, x, wide, px, text, msgBottom }) => {
      const m = Math.max(10, Math.min(28, W * 0.02));
      px(size, { left: text.left, top: msgBottom, width: text.width });
      if (wide) {
        const [nx, ny, nr, nb] = ART.note;
        const edge = Math.min(W - m, x + nr * s), bottom = nb * s;
        const right = Math.min(W - m, Math.max(edge, x + nx * s + 250)), left = Math.min(x + nx * s, right - 250);
        const top = Math.max(m, Math.min(ny * s, bottom - 210));
        px(note, { left, top, width: right - left, height: bottom - top });
        px(openBtn, { left: right - 110, top: bottom - 40, width: 110, height: 40 });
        const bl = x + ART.startX * s, bh = Math.max(38, 94 * s), by = (ART.bar[1] + ART.bar[3] / 2) * s;
        px(start, { left: bl, top: by - bh / 2, width: edge - bl, height: bh, fontSize: Math.min(28, Math.max(17, 46 * s)) });
        px(skip, { left: right - 170, top: H - 36, width: 170 });
      } else {
        const w = Math.min(W - m * 2, 640), left = (W - w) / 2, top = msgBottom + 28, sTop = H - m - 34 - 54;
        px(note, { left, top, width: w, height: Math.max(120, sTop - 14 - top) });
        px(openBtn, { left: (W - 110) / 2, top, width: 110, height: 40 });
        px(start, { left, top: sTop, width: w, height: 54, fontSize: 22 });
        px(skip, { left, top: sTop + 56, width: w });
      }
    };
    art.layout();

    // 진행률: 코드 0~8%, 파일 받기(받을 게 많을수록 넓게, 최대 50%까지), 동네 짓기 ~90%, 마무리 100%. 뒤로 가지 않는다
    let shown = 0, group = "code", lineNo = 0, done = false, building = "";
    const line = () => building || LINES[group][lineNo % LINES[group].length];
    const paint = (p, glide = 0) => { // glide: 숫자는 p, 막대는 여기까지 천천히
      if (done) return;
      shown = Math.max(shown, Math.min(99, p));
      art.set(Math.max(shown, glide), `${line()} ${pct2(shown)}`, glide ? 7 : undefined);
    };
    const setGroup = (g) => { if (g !== group) { group = g; lineNo = 0; paint(shown); } };
    const ticker = setInterval(() => { lineNo++; if (!building) paint(shown); }, 2600);
    const t0 = performance.now();
    const skipTimer = setTimeout(() => { if (!done) skip.hidden = false; }, SKIP_AFTER_MS);

    const aborter = new AbortController();
    let closed = false;
    const close = () => {
      if (closed) return;
      closed = true; done = true;
      clearInterval(ticker); clearTimeout(skipTimer);
      aborter.abort(); // 덜 받은 것은 게임이 필요할 때 다시 받는다
      document.documentElement.classList.remove("ts-lock");
      root.classList.add("leave");
      setTimeout(() => root.remove(), 450);
    };
    start.addEventListener("click", close);
    skip.addEventListener("click", close);

    // ① 코드
    let codeBytes = 0, pageLoaded = document.readyState === "complete";
    window.addEventListener("load", () => { pageLoaded = true; });
    let po = null;
    try {
      po = new PerformanceObserver((list) => {
        list.getEntries().forEach((e) => { if (/\.js(\?|$)/.test(e.name)) codeBytes += e.decodedBodySize || 0; });
        if (group === "code") paint(Math.min(7, (codeBytes / CODE_BYTES) * 8));
      });
      po.observe({ type: "resource", buffered: true });
    } catch (err) { /* 옛 브라우저: 막대가 8%에서 시작할 뿐이다 */ }
    for (let waited = 0; !window.get3DBootFiles && !closed;) {
      if (pageLoaded && (waited += 150) > 3000) break; // 3D 코드를 못 받았다 — 나머지 게임은 되니 막지 않는다
      await sleep(150);
    }
    po?.disconnect();
    if (closed) return;
    paint(8);

    // ② 3D 파일
    const failed = await downloadAll(aborter.signal, paint, setGroup, size).catch((err) => {
      console.warn("[시작 화면] 미리 받기 실패 — 게임 안에서 받는다", err);
      return 1;
    });
    if (closed) return;

    // ③ 동네 짓기
    for (let i = 0; !window.__gameReady && i < 100 && !closed; i++) await sleep(150); // 저장 기록(날짜·옷)이 먼저 와야 한다
    if (closed) return;
    const src = document.getElementById("neighborhood3d-loading");
    const tries = { get: () => { try { return Number(localStorage.getItem(TRY_KEY)) || 0; } catch (e) { return 0; } }, set: (n) => { try { localStorage.setItem(TRY_KEY, n); } catch (e) { /* 저장 못 해도 된다 */ } } };
    let built = false;
    if (window.prepare3DWorld && window.__gameReady && src && tries.get() < 2 && !(navigator.deviceMemory < 4)) { // 메모리가 아주 작은 기기는 예전처럼 나갈 때 짓는다
      tries.set(tries.get() + 1);
      const from = shown, at = (k) => from + ((90 - from) * k) / 100;
      const watch = new MutationObserver(() => {
        const st = worldStep(src.textContent || "");
        if (!st || group === "warm") return;
        building = st.line;
        paint(at(st.now), st.next ? at(st.next) : 0);
      });
      watch.observe(src, { childList: true, characterData: true, subtree: true });
      built = await window.prepare3DWorld((k) => {
        watch.disconnect();
        building = "";
        setGroup("warm");
        paint(90 + k * 9);
      }).catch((err) => { console.warn("[시작 화면] 동네 미리 짓기 실패", err); return false; });
      watch.disconnect();
      building = "";
      tries.set(0);
    } else tries.set(0);
    if (closed) return;
    setGroup("last");
    if (!built) console.info("[시작 화면] 동네는 거리 모험에 나갈 때 짓는다");
    done = true;
    clearInterval(ticker); clearTimeout(skipTimer);
    skip.hidden = true;
    art.set(100, "이로이월드에 도착! (100%)");
    if (failed) size.textContent = "몇 개는 못 받았어요. 게임 안에서 다시 받을게요.";
    start.disabled = false;
    if (!note.contains(document.activeElement)) start.focus({ preventScroll: true });
    console.info(`[시작 화면] 준비 ${((performance.now() - t0) / 1000).toFixed(1)}초`);
  }

  async function downloadAll(signal, paint, setGroup, sizeEl) {
    if (!window.get3DBootFiles) return 1;
    const cache = "caches" in window ? await caches.open(CACHE).catch(() => null) : null;
    for (let i = 0; !window.__gameReady && i < 30 && !signal.aborted; i++) await sleep(100); // 저장된 옷에 맞는 이로이를 받으려고 잠깐 기다린다
    const abs = (u) => new URL(u, location.href).href;
    let files = await window.get3DBootFiles(); // [{ url, group }] — 꼭 필요한 것 먼저, 집 둘레 건물은 가까운 순
    await Promise.all(files.map(async (f) => {
      const hit = cache && (await cache.match(abs(f.url), { ignoreVary: true }).catch(() => null));
      f.cached = !!hit;
      f.size = Number(hit?.headers.get("content-length")) || 5e5;
    }));
    // 아직 없는 것의 크기: Cloudflare는 배포 때 만든 목록(tools/cloud_site/build.py), 그게 없는 github.io는 하나씩 물어 본다
    const sizes = files.some((f) => !f.cached) ? await fetch("glb_sizes.json", { cache: "no-cache", signal }).then((r) => (r.ok ? r.json() : null)).catch(() => null) : null;
    if (sizes) files.filter((f) => !f.cached).forEach((f) => { f.size = sizes[f.url.split("?")[0]] || 0; f.missing = !f.size; });
    else await eachLimit(files.filter((f) => !f.cached), 8, async (f) => {
      const res = await fetch(f.url, { method: "HEAD", signal }).catch(() => null);
      f.size = Number(res?.headers.get("content-length")) || 5e5;
      if (res && res.status === 404) f.missing = true;
    });
    let near = 0;
    files = files.filter((f) => !f.missing && (f.group !== "near" || (near += f.size) <= NEAR_LIMIT) && !f.cached);
    const total = files.reduce((a, f) => a + f.size, 0);
    const span = total ? Math.min(42, 4 + total / 2.5e6) : 2;
    let failed = 0;
    const show = () => {
      const got = files.reduce((a, f) => a + Math.min(f.size, f.got || 0), 0);
      paint(8 + (total ? got / total : 1) * span);
      if (total) sizeEl.textContent = `${Math.round(got / 1e6)} / ${Math.round(total / 1e6)}MB · 처음 한 번만 받아요`;
    };
    show();
    await eachLimit(files, PARALLEL, async (f) => {
      setGroup(f.group);
      for (let t = 0; t < 2 && !signal.aborted; t++) {
        try {
          f.got = 0;
          const res = await fetch(f.url, { signal });
          if (!res.ok) throw new Error(res.status);
          if (res.body) {
            const rd = res.body.getReader();
            for (;;) {
              const { done, value } = await rd.read();
              if (done) break;
              f.got += value.length;
              show();
            }
          } else await res.arrayBuffer();
          f.got = f.size;
          show();
          return;
        } catch (err) { /* 한 번 더 */ }
      }
      if (!signal.aborted) { failed++; f.got = f.size; show(); }
    });
    return failed;
  }

  async function eachLimit(list, n, fn) {
    let i = 0;
    await Promise.all(Array.from({ length: Math.min(n, list.length) }, async () => { while (i < list.length) await fn(list[i++]); }));
  }

  boot();
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", wireWorldLoading);
  else wireWorldLoading();
})();
