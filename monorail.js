// 🚝 대현산배수지공원 모노레일 타기 — 역 앞에 오면 "탈까?"를 묻고, 안내판 화면에서 갈 곳을 고르면
// 거리 모험 화면에서 차량을 타고 천천히 이동한다(차량 움직임은 monorail3d.js).
const MONORAIL_STOPS = [ // 안내판 그림(img/monorail_board.webp, 760x1188) 위의 역 자리(%)
  { name: "시점 승강장", x: 18.5, y: 65.8 },
  { name: "신당현대아파트", x: 49.2, y: 65.8 },
  { name: "대현산배수지공원", x: 81.9, y: 65.8 },
];
const MONORAIL_MIN = [1, 2]; // 역 사이 걸리는 게임 시간(분)
const monorailMinutes = (a, b) => MONORAIL_MIN.slice(Math.min(a, b), Math.max(a, b)).reduce((t, m) => t + m, 0);
let monorailUI = null;

function monorailEnsureUI() {
  if (monorailUI) return monorailUI;
  const m = document.createElement("div");
  m.className = "subway-modal monorail-modal";
  m.hidden = true;
  m.innerHTML = `
    <div class="subway-card monorail-card" role="dialog" aria-label="대현산배수지공원 모노레일">
      <div class="subway-head"><h3>🚝 모노레일</h3><span class="subway-here"></span><button type="button" class="subway-close">✕ 닫기</button></div>
      <div class="monorail-body">
        <div class="monorail-boardwrap"><div class="monorail-board">
          <img class="monorail-sign" src="img/monorail_board.webp" alt="대현산배수지공원 모노레일 시설 안내판">
          ${MONORAIL_STOPS.map((s, i) => `<button type="button" class="monorail-stop" data-i="${i}" style="left:${s.x}%;top:${s.y}%" aria-label="${s.name}"></button>`).join("")}
          <div class="monorail-face"><img src="img/character-face.png" alt="이로이"></div>
        </div></div>
        <div class="subway-info monorail-info"></div>
      </div>
    </div>`;
  document.body.appendChild(m);
  monorailUI = { m, here: m.querySelector(".subway-here"), info: m.querySelector(".monorail-info"), face: m.querySelector(".monorail-face"), stops: [...m.querySelectorAll(".monorail-stop")], close: m.querySelector(".subway-close") };
  return monorailUI;
}
function monorailShow(on) {
  const ui = monorailEnsureUI();
  if (on) {
    const fs = document.fullscreenElement || document.webkitFullscreenElement;
    const host = fs && fs !== document.documentElement && fs !== document.body ? fs : document.body;
    if (ui.m.parentElement !== host) host.appendChild(ui.m);
  }
  ui.m.hidden = !on;
  window.__pause3DRender = !!on;
}
// 안내판을 띄우고 갈 곳을 고를 때까지 기다린다 → 역 번호 | null
function monorailChoose(from) {
  const ui = monorailEnsureUI();
  const at = MONORAIL_STOPS[from];
  ui.here.innerHTML = `📍 지금: <b>${at.name}</b>`;
  ui.face.style.left = `${at.x}%`;
  ui.face.style.top = `${at.y}%`;
  ui.stops.forEach((b, i) => { b.classList.toggle("here", i === from); b.disabled = i === from; });
  ui.info.innerHTML = `<p class="monorail-ask">어디로 갈까? <b>갈 곳을 선택하세요</b></p>
    ${MONORAIL_STOPS.map((s, i) => (i === from ? "" : `<button type="button" class="sw-go monorail-go" data-i="${i}">🚝 ${s.name} <small>${monorailMinutes(from, i)}분</small></button>`)).join("")}`;
  monorailShow(true);
  return new Promise((resolve) => {
    const pick = (v) => { monorailShow(false); resolve(v); };
    [...ui.stops, ...ui.info.querySelectorAll(".monorail-go")].forEach((b) => { b.onclick = () => pick(+b.dataset.i); });
    ui.close.onclick = () => pick(null);
  });
}

// monorail3d.js가 승강장 앞에서 부른다
window.openMonorail = async function openMonorail(from) {
  if (!state.character || state.worldBusy || state.dayRunning || window.isErrandActive?.() || !MONORAIL_STOPS[from]) return;
  if (typeof ensureTodayInitialized === "function") ensureTodayInitialized();
  state.worldBusy = true;
  let to = null;
  try {
    const here = MONORAIL_STOPS[from].name;
    const ok = await presentChoice("event-panel", `🚝 모노레일 · ${here}`, [
      { label: "🚝 탄다", value: true },
      { label: "🚶 그냥 지나간다", value: false },
    ], { body: from === 2 ? "산 아래로 내려가는 모노레일이다. 탈까?" : "대현산배수지공원으로 가는 모노레일이다. 탈까?" });
    if (ok) to = await monorailChoose(from);
  } finally {
    window.__pause3DRender = false;
    state.worldBusy = false;
  }
  if (to === null || to === from) return;
  const a = MONORAIL_STOPS[from].name, b = MONORAIL_STOPS[to].name, min = monorailMinutes(from, to);
  const done = await window.start3DMonorailRide?.(from, to);
  if (!done) return;                 // 이동 중에 하루가 끝나는 등으로 끊겼다
  logLine(`${minutesToClock(state.dayClock)} 🚝 모노레일 ${a} → ${b} (${min}분)`);
  if (typeof diary === "function") diary(to === 2 ? "모노레일을 타고 대현산배수지공원에 올라갔다." : `모노레일을 타고 ${b}까지 갔다.`);
  window.show3DToast?.(`🚝 ${b}에 도착했다!`, 3200);
  renderStats(state.character);
  saveGame();
};
