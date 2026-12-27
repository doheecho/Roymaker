// ── 모으기·자라는 재미(collection.js) ──
// main.js 다음에 읽는 일반 스크립트라서 main.js의 state·presentChoice·applyEffect 등을 그대로 쓴다.
// · 🏅 배지(칭호) — 동네 도감·서울 명소·문화유산·안전·성장·친구·꾸미기
// · 📮 동네 도감 — 3D 거리에서 실제 동네 장소에 가면 도장 + 퀴즈
// · 🏯 서울 명소 — 흥인지문·숭례문·DDP 등은 3D에서 직접 찾아가고, 경복궁·창덕궁 등은 신금호역 지하철로
// · 🐱 숨은 길고양이·보물상자, 📸 사진첩
// · 🚦 안전 점수(초록불 건너기·골목 앞 멈추기·낯선 사람 피하기 / 빨간불·차 사고는 감점)
// · 📮 주간 성장 통지표(월요일 아침), 🎓 학년 마무리 꿈 엔딩(3월 1일), 🔮 꿈 미리보기
// · 🎂 친구 생일 초대, 👫 하굣길 같이 걷기, 🤝 가게 단골, 😇 착한 일 보답
// · 🛋️ 방 꾸미기 + 🎁 시즌 한정 물건, 📅 일정 예상(트레이드오프 미리보기)
// · 💨 능력치가 3D 달리기 속도에 반영

const COLL = { defs: null, ready: null, toastQueue: [], toastBusy: false, homeBusy: false };
const PHOTO_KEY = "roymaker-photos-v1";
const PHOTO_MAX = 30;

COLL.ready = fetch("data/collection.json?v=20270104a")
  .then((r) => (r.ok ? r.json() : null))
  .then((d) => {
    COLL.defs = d;
    return d;
  })
  .catch(() => null);

function collDefs() {
  return COLL.defs || { spots: [], landmarks: [], palace: [], cats: [], treasures: [], badges: [], decor: [], dreamPlaces: {}, birthdays: {} };
}

function collState() {
  if (!state.collection || typeof state.collection !== "object") state.collection = {};
  const c = state.collection;
  c.badges ??= {}; // id → 받은 Day
  c.stamps ??= {}; // 동네 도감 id → Day
  c.landmarks ??= {}; // 명소 id → { day, walked }
  c.palace ??= {}; // 👑 경복궁 도감 id → 찾은 Day
  c.guardWatch ??= 0; // 🥁 광화문 수문장 교대식을 끝까지 본 횟수
  c.cats ??= {};
  c.treasures ??= {};
  c.quiz ??= { correct: 0, heritage: 0, done: {} };
  c.safety ??= { green: 0, red: 0, hits: 0, strangerSafe: 0, alleyStop: 0 };
  c.goodDeeds ??= 0;
  c.goodDeedPaid ??= 0;
  c.shops ??= {};
  c.decor ??= { owned: [], hidden: [] };
  c.photos ??= 0;
  c.title ??= null;
  c.week ??= null;
  c.yearEnds ??= {};
  c.birthdays ??= {};
  c.pending ??= []; // 집에 오면 보여 줄 것들 [{ type, ... }]
  c.landmarkGoal ??= null;
  return c;
}

// ── 날짜 도우미 ──
function collDateParts(day = state.day) {
  const d = gameDateForDay(day);
  return { y: d.getUTCFullYear(), m: d.getUTCMonth() + 1, d: d.getUTCDate() };
}
function collMMDD(day = state.day) {
  const p = collDateParts(day);
  return `${String(p.m).padStart(2, "0")}-${String(p.d).padStart(2, "0")}`;
}
function collInSeason(season, day = state.day) {
  if (!season) return true;
  const k = collMMDD(day);
  return season.from <= season.to ? k >= season.from && k <= season.to : k >= season.from || k <= season.to;
}
function collGrade(day = state.day) {
  // 2026년 3월에 2학년 — 매년 3월 1일에 한 학년씩 올라간다
  const p = collDateParts(day);
  const base = state.character?.grade ?? 2;
  return base + (p.y - 2026) - (p.m < 3 ? 1 : 0);
}

// ── 안전 점수 ──
function safetyScore() {
  const s = collState().safety;
  return Math.max(0, s.green * 2 + s.alleyStop * 5 + s.strangerSafe * 10 - s.red * 3 - s.hits * 5);
}

// ── 배지 판정 ──
function landmarkCount(cat = null) {
  const c = collState();
  return collDefs().landmarks.filter((l) => c.landmarks[l.id] && (!cat || l.cat === cat)).length;
}
// 경복궁 건물 안내문(palace_info.csv, 거리 모험 안내 창과 같은 글) — 채워진 건물은 도감에도 그 글을 보여 준다
COLL.palaceInfo = null;
fetch("palace_info.csv")
  .then((r) => (r.ok ? r.text() : ""))
  .then((t) => {
    const m = {};
    let head = null;
    t.split("\n").forEach((raw) => {
      const line = raw.replace(/\r$/, "");
      if (!line.trim() || line.startsWith("#")) return;
      const cols = line.split("\t");
      if (!head) { head = cols.map((c) => c.trim()); return; }
      const row = {};
      head.forEach((h, i) => (row[h] = (cols[i] || "").trim()));
      if (row["장소id"] && row["본문"]) m[row["장소id"]] = row["본문"].replace(/\\n/g, "\n");
    });
    COLL.palaceInfo = m;
  })
  .catch(() => {});
function palaceFact(x) {
  return COLL.palaceInfo?.[String(x.placeId)] || x.fact;
}
function palaceList() {
  return collDefs().palace || [];
}
function palaceCount() {
  const c = collState();
  return palaceList().filter((x) => c.palace[x.id]).length;
}
function friendAffList() {
  return (state.friendDefs || []).map((f) => (typeof friendAffinity === "function" ? friendAffinity(f.id) : 0));
}
function badgeProgress(b) {
  const c = collState();
  const cond = b.cond || {};
  const stats = state.character?.stats || {};
  switch (cond.type) {
    case "stamps": return [Object.keys(c.stamps).length, cond.min];
    case "landmarks": return [landmarkCount(cond.cat), cond.min];
    case "landmarkIds": return [cond.ids.filter((id) => c.landmarks[id]).length, cond.ids.length];
    case "heritageDr": return [Math.min(landmarkCount("heritage"), cond.min) + Math.min(c.quiz.heritage ?? 0, cond.quiz), cond.min + cond.quiz];
    case "palace": return [palaceCount(), cond.min];
    case "guardWatch": return [c.guardWatch, cond.min];
    case "palaceIds": return [cond.ids.filter((id) => c.palace[id]).length, cond.ids.length];
    case "walked": return [Object.values(c.landmarks).filter((v) => v.walked).length, cond.min];
    case "quiz": return [c.quiz.correct, cond.min];
    case "cats": return [collDefs().cats.filter((k) => c.cats[k.id]).length, cond.min];
    case "treasures": return [Object.keys(c.treasures).length, cond.min];
    case "photos": return [c.photos, cond.min];
    case "safety": return [c.safety[cond.key] ?? 0, cond.min];
    case "safetyScore": return [safetyScore(), cond.min];
    case "stat": return [stats[cond.stat] ?? 0, cond.min];
    case "statAvg": return [Math.round(cond.stats.reduce((s, k) => s + (stats[k] ?? 0), 0) / cond.stats.length), cond.min];
    case "friendMax": return [Math.max(0, ...friendAffList()), cond.min];
    case "friendCount": return [friendAffList().filter((a) => a >= cond.aff).length, cond.min];
    case "goodDeeds": return [c.goodDeeds, cond.min];
    case "shopRegular": return [Math.max(0, ...Object.values(c.shops)), cond.min];
    case "decor": return [c.decor.owned.length, cond.min];
    case "seasonal": return [c.decor.owned.filter((id) => collDefs().decor.find((d) => d.id === id)?.season).length, cond.min];
    default: return [0, 1];
  }
}
function checkBadges({ quiet = false } = {}) {
  if (!state.character || !COLL.defs) return [];
  const c = collState();
  const got = [];
  collDefs().badges.forEach((b) => {
    if (c.badges[b.id]) return;
    const [have, need] = badgeProgress(b);
    if (have >= need) {
      c.badges[b.id] = state.day;
      got.push(b);
      if (!c.title) c.title = b.id;
      if (c.week) (c.week.badges ||= []).push(b.id);
      if (typeof recordMemory === "function") recordMemory(`${b.icon} '${b.name}' 배지를 받았다`, "badge");
      if (typeof logLine === "function") logLine(`🏅 새 배지 — ${b.icon} ${b.name}`);
    }
  });
  if (got.length && !quiet) got.forEach((b) => queueBadgeToast(b));
  if (got.length) renderRoomDecor();
  return got;
}

// ── 배지 축하 카드(화면 위에 잠깐 떴다 사라진다 — 진행을 막지 않는다) ──
function queueBadgeToast(b) {
  COLL.toastQueue.push(b);
  pumpBadgeToast();
}
function pumpBadgeToast() {
  if (COLL.toastBusy || !COLL.toastQueue.length) return;
  const b = COLL.toastQueue.shift();
  COLL.toastBusy = true;
  let el = document.getElementById("badge-toast");
  if (!el) {
    el = document.createElement("div");
    el.id = "badge-toast";
    el.className = "badge-toast";
    document.body.appendChild(el);
  }
  el.innerHTML = `<div class="badge-toast-medal">${b.icon}</div><div><div class="badge-toast-kicker">🏅 새 배지를 받았어요!</div><div class="badge-toast-name">${b.name}</div><div class="badge-toast-desc">${b.desc}</div></div>`;
  el.hidden = false;
  el.classList.remove("on");
  void el.offsetWidth;
  el.classList.add("on");
  const done = () => {
    el.classList.remove("on");
    setTimeout(() => {
      el.hidden = true;
      COLL.toastBusy = false;
      pumpBadgeToast();
    }, 350);
  };
  const t = setTimeout(done, 4200);
  el.onclick = () => {
    clearTimeout(t);
    done();
  };
}

function collToast(text, ms = 2600) {
  if (state.outdoors && window.show3DToast) window.show3DToast(text, ms);
  else if (typeof logLine === "function") logLine(text);
}

// ── 퀴즈 ──
async function askQuiz(title, quiz, { speaker = "iroi", heritage = false, reward = 500, key = null } = {}) {
  if (!quiz) return null;
  const c = collState();
  const order = quiz.options.map((_, i) => i).sort(() => Math.random() - 0.5);
  const pick = await presentChoice(
    "event-panel",
    `❓ ${title} 퀴즈`,
    order.map((i) => ({ label: `${["①", "②", "③", "④"][order.indexOf(i)]} ${quiz.options[i]}`, value: { i } })),
    { body: quiz.q, tone: "event", speaker, instant: true }
  );
  const right = pick && pick.i === quiz.answer;
  const first = key && !c.quiz.done[key];
  if (right && first) {
    c.quiz.correct += 1;
    if (heritage) c.quiz.heritage = (c.quiz.heritage ?? 0) + 1;
    c.quiz.done[key] = state.day;
  }
  let note = "";
  if (right && first) {
    const applied = applyEffect({ wallet: reward, perception: 1 }, { modifier: false });
    renderStats(state.character);
    note = `\n(${signedEffectText(applied)})`;
  }
  await presentChoice("event-panel", right ? "⭕ 정답!" : "❌ 아쉬워요", [{ label: "▶ 계속", value: true }], {
    body: right ? `맞았어요! 정답은 '${quiz.options[quiz.answer]}'${first ? note : "\n(이미 맞힌 퀴즈라 보상은 없어요)"}` : `정답은 '${quiz.options[quiz.answer]}'(이)에요. 다음엔 맞힐 수 있어!`,
    tone: "event",
    speaker: "iroi",
    instant: true,
  });
  return right;
}

// ── 3D에서 부르는 것들 ──
// 3D가 0.5초마다 이 목록과 캐릭터 거리를 재서, 반경 안에 새로 들어오면 onCollectionTarget3D를 부른다.
window.getCollectionTargets3D = function getCollectionTargets3D() {
  if (!COLL.defs || !state.character) return [];
  const c = collState();
  const out = [];
  collDefs().spots.forEach((s) => {
    if (s.placeId != null) out.push({ kind: "spot", id: s.id, placeId: s.placeId, at: s.at ?? null, r: s.r ?? 30, done: !!c.stamps[s.id] });
  });
  palaceList().forEach((x) => {
    if (x.placeId != null) out.push({ kind: "palace", id: x.id, placeId: x.placeId, r: x.r ?? 30, done: !!c.palace[x.id] });
  });
  collDefs().landmarks.forEach((l) => {
    if (l.placeId != null) out.push({ kind: "landmark", id: l.id, placeId: l.placeId, r: l.r ?? 80, done: !!c.landmarks[l.id]?.walked });
    else if (l.special === "bikelane") out.push({ kind: "landmark", id: l.id, special: "bikelane", done: !!c.landmarks[l.id] });
  });
  return out;
};
// 3D 광화문 앞에서 수문장 교대식을 끝까지 보면 부른다
window.onGuardCeremonyWatched3D = function onGuardCeremonyWatched3D() {
  if (!COLL.defs || !state.character) return;
  const c = collState();
  c.guardWatch += 1;
  if (c.guardWatch === 1) recordMemory("🥁 광화문 수문장 교대식을 처음부터 끝까지 봤다", "palace");
  checkBadges();
  saveGame();
};
window.getCollectionHidden3D = function getCollectionHidden3D() {
  if (!COLL.defs) return null;
  const c = collState();
  return {
    cats: collDefs().cats.map((k) => ({ ...k, found: !!c.cats[k.id] })),
    treasures: collDefs().treasures.map((t) => ({ ...t, found: !!c.treasures[t.id] })),
  };
};
// 명소 "찾아가기"를 누르면 3D 목적지 이름표(비컨)가 그곳을 가리킨다
window.getCollectionGoal3D = function getCollectionGoal3D() {
  if (!COLL.defs || !state.character) return null;
  const id = collState().landmarkGoal;
  if (!id) return null;
  const l = collDefs().landmarks.find((x) => x.id === id);
  if (!l) return null;
  if (l.placeId != null) return { placeId: l.placeId, text: l.name };
  return { placeId: 200, text: `신금호역 (${l.name} 가는 지하철)` };
};

function is3DFree() {
  return state.outdoors && !state.worldBusy && !state.dayRunning && !window.isErrandActive?.();
}

window.onCollectionTarget3D = async function onCollectionTarget3D(kind, id) {
  if (!COLL.defs || !state.character) return false;
  const c = collState();
  // 경복궁 도감은 알림만 띄우니 건물 안내 창·대사가 떠 있어도 바로 모은다
  if (kind === "palace") {
    // 👑 경복궁 도감 — 건물이 촘촘히 붙어 있어서 창을 띄우지 않고 알림만(설명은 도감에서 읽는다)
    const x = palaceList().find((q) => q.id === id);
    if (!x || c.palace[id] || !state.outdoors) return false;
    c.palace[id] = state.day;
    const n = palaceCount();
    window.show3DToast?.(`👑 경복궁 도감 +1 · ${x.icon} ${x.name}${x.hanja ? `(${x.hanja})` : ""} 발견! (${n}/${palaceList().length})`, 3200);
    recordMemory(`👑 경복궁 도감에 '${x.name}'을(를) 모았다`, "palace");
    checkBadges();
    saveGame();
    return true;
  }
  if (!is3DFree()) return false;
  if (kind === "spot") {
    const s = collDefs().spots.find((x) => x.id === id);
    if (!s || c.stamps[id]) return false;
    c.stamps[id] = state.day;
    if (c.week) (c.week.stamps ||= []).push(id);
    const n = Object.keys(c.stamps).length;
    recordMemory(`📮 동네 도감에 '${s.name}' 도장을 찍었다`, "stamp");
    state.worldBusy = true;
    try {
      await presentChoice("event-panel", `📮 동네 도감 도장 쾅! (${n}/${collDefs().spots.length})`, [{ label: s.quiz ? "❓ 퀴즈 풀기" : "▶ 계속 걷기", value: true }], {
        body: `${s.icon} ${s.name}\n${s.fact}`,
        tone: "event",
        speaker: "iroi",
        instant: true,
      });
      if (s.quiz) await askQuiz(s.name, s.quiz, { key: `spot:${id}` });
      checkBadges();
      saveGame();
    } finally {
      state.worldBusy = false;
    }
    return true;
  }
  if (kind === "landmark") {
    const l = collDefs().landmarks.find((x) => x.id === id);
    if (!l) return false;
    const prev = c.landmarks[id];
    if (prev?.walked) return false;
    state.worldBusy = true;
    try {
      await visitLandmark(l, { walked: true });
    } finally {
      state.worldBusy = false;
    }
    return true;
  }
  return false;
};

async function visitLandmark(l, { walked = false } = {}) {
  const c = collState();
  const prev = c.landmarks[l.id];
  const firstVisit = !prev;
  c.landmarks[l.id] = { day: prev?.day ?? state.day, walked: !!(prev?.walked || walked) };
  if (c.landmarkGoal === l.id) c.landmarkGoal = null;
  const catLabel = l.cat === "heritage" ? "🏯 문화유산" : "🌆 서울 명소";
  const how = walked ? (l.placeId != null ? "👣 직접 찾아왔다!" : "") : "🚇 지하철을 타고 왔다!";
  let rewardText = "";
  if (firstVisit) {
    const applied = applyEffect({ perception: 2, language: 1, stress: -8, wallet: walked && l.placeId != null ? 1000 : 0 }, { modifier: false });
    renderStats(state.character);
    rewardText = `\n(${signedEffectText(applied)})`;
    recordMemory(`${l.icon} ${l.name}에 다녀왔다${walked && l.placeId != null ? " — 직접 걸어서!" : ""}`, "landmark");
    if (typeof diary === "function") diary(`${josa(l.name, "에/에")} 갔다. ${l.fact.split(".")[0]}.`);
  } else if (walked) {
    rewardText = "\n(이번엔 직접 걸어서 찾아왔어요! 👣)";
  }
  await presentChoice("event-panel", `${l.icon} ${l.name}${l.nick ? ` (${l.nick})` : ""}`, [{ label: "❓ 퀴즈 풀기", value: true }], {
    body: `${catLabel} · ${how}\n${l.fact}${rewardText}`,
    tone: "event",
    speaker: "iroi",
    instant: true,
  });
  await askQuiz(l.name, l.quiz, { heritage: l.cat === "heritage", reward: 800, key: `lm:${l.id}` });
  if (state.outdoors && walked) window.show3DToast?.("📸 사진 버튼으로 인증샷을 찍어 보세요!", 3200);
  checkBadges();
  saveGame();
}

// 신금호역 지하철 행선지에 명소 나들이를 붙인다(3D에서 직접 갈 수 있는 곳은 동대문·회현역 등으로)
window.getLandmarkGateDestinations = function getLandmarkGateDestinations() {
  if (!COLL.defs) return [];
  const c = collState();
  return collDefs()
    .landmarks.filter((l) => l.station)
    .map((l) => ({
      kind: "landmark",
      id: l.id,
      label: `${l.icon} ${l.name}${c.landmarks[l.id] ? " ✅" : ""}`,
      travelMin: l.travelMin ?? 25,
      groupTitle: l.cat === "heritage" ? "🏯 문화유산 나들이" : "🌆 서울 명소 나들이",
    }));
};

const LANDMARK_OPEN = 9 * 60, LANDMARK_CLOSE = 18 * 60;
window.runLandmarkTrip = async function runLandmarkTrip(id, clock) {
  const l = collDefs().landmarks.find((x) => x.id === id);
  if (!l) return clock;
  const dow = weekdayOf(state.day);
  if (l.closedDow != null && l.closedDow === dow) {
    await presentChoice("event-panel", `${l.icon} ${l.name}`, [{ label: "▶ 신금호역으로 돌아가기", value: true }], {
      body: `오늘(${WEEKDAY_LABELS[dow]}요일)은 ${l.name} 쉬는 날이에요! 문화유산도 쉬는 날이 있어요. 다른 날 다시 와요.`,
      speaker: "iroi",
    });
    return clock;
  }
  if (clock < LANDMARK_OPEN || clock >= LANDMARK_CLOSE) {
    await presentChoice("event-panel", `${l.icon} ${l.name}`, [{ label: "▶ 신금호역으로 돌아가기", value: true }], {
      body: `지금은 문을 닫았어요 (관람 09:00~18:00).`,
      speaker: "iroi",
    });
    return clock;
  }
  const end = Math.min(BEDTIME_MIN, clock + 60);
  await waitUntil(clock, end, `${l.name} 구경 중`, WAIT_PHASE_MS, null);
  applyEffect({ staminaNow: -8, hunger: 8 }, { modifier: false });
  state.dayClock = end;
  await visitLandmark(l, { walked: false });
  return end;
};

// 고양이·보물
window.onCatFound3D = function onCatFound3D(id) {
  if (!COLL.defs || !state.character) return;
  const c = collState();
  const cat = collDefs().cats.find((k) => k.id === id);
  if (!cat) return;
  if (c.cats[id]) {
    // 이미 찾은 고양이 — 쓰다듬으면 하루 한 번 기분이 좋아진다
    c.catPets ??= {};
    if (c.catPets[id] === state.day) return;
    c.catPets[id] = state.day;
    applyEffect({ stress: -3 }, { modifier: false });
    renderStats(state.character);
    window.show3DToast?.(`🐱 ${cat.name}를 쓰다듬었다 · 스트레스 -3`, 2400);
    return;
  }
  c.cats[id] = state.day;
  applyEffect({ stress: -5, perception: 1 }, { modifier: false });
  renderStats(state.character);
  recordMemory(`🐱 길고양이 '${cat.name}'를 찾았다`, "cat");
  window.show3DToast?.(`🐱 숨은 길고양이 발견! '${cat.name}' — ${cat.line} (${collDefs().cats.filter((k) => c.cats[k.id]).length}/${collDefs().cats.length})`, 4000);
  checkBadges();
  saveGame();
};
window.onTreasureFound3D = function onTreasureFound3D(id) {
  if (!COLL.defs || !state.character) return;
  const c = collState();
  const t = collDefs().treasures.find((k) => k.id === id);
  if (!t || c.treasures[id]) return;
  c.treasures[id] = state.day;
  applyEffect({ wallet: t.reward, selfEsteem: 1 }, { modifier: false });
  renderStats(state.character);
  recordMemory(`💎 ${t.name}를 찾았다`, "treasure");
  window.show3DToast?.(`💎 숨은 보물상자 발견! 용돈 +${t.reward}원 (${Object.keys(c.treasures).length}/${collDefs().treasures.length})`, 4000);
  checkBadges();
  saveGame();
};

// ── 안전 ──
window.onCrossing3D = function onCrossing3D({ safe }) {
  if (!state.character) return;
  const s = collState().safety;
  if (safe) {
    s.green += 1;
    if (s.green % 5 === 0) window.show3DToast?.(`🚦 초록불에 잘 건넜어요! (${s.green}번 · 안전 점수 ${safetyScore()})`, 2400);
  } else {
    s.red += 1;
  }
  checkBadges();
};
window.onCarHit3D = function onCarHit3D() {
  if (!state.character) return;
  collState().safety.hits += 1;
};
window.onAlleyStop3D = function onAlleyStop3D() {
  if (!state.character) return;
  collState().safety.alleyStop += 1;
  checkBadges();
};

// 이벤트 결과(main.js runEventObject에서 부른다) — 낯선 사람 피하기·착한 일
window.onEventResolved = function onEventResolved(event, result) {
  if (!state.character || !event) return;
  const c = collState();
  if (event.id === "stranger" && result && !result.crisis) {
    c.safety.strangerSafe += 1;
    collToast(`🧠 낯선 사람을 잘 피했어요! 똑똑해요 (안전 점수 ${safetyScore()})`, 3000);
  }
  const eff = result?.effect || {};
  if ((eff.selfEsteem ?? 0) > 0 && !(eff.delinquency > 0) && event.id !== "stranger") addGoodDeed(event.title);
  checkBadges();
};

function addGoodDeed(what) {
  const c = collState();
  c.goodDeeds += 1;
  // 착한 일이 3·6·10번째가 되면 다음에 집에 왔을 때 동네에서 고맙다는 선물이 온다
  if ([3, 6, 10, 15, 20].includes(c.goodDeeds)) c.pending.push({ type: "goodDeedGift", n: c.goodDeeds, what: what ?? "" });
  checkBadges();
}
window.addGoodDeed = addGoodDeed;

// ── 가게 단골 ──
window.onShopPurchase = function onShopPurchase(storeName) {
  if (!state.character) return "";
  const c = collState();
  c.shops[storeName] = (c.shops[storeName] ?? 0) + 1;
  const n = c.shops[storeName];
  let bonus = "";
  if (n === 3) {
    applyEffect({ hunger: -5, stress: -3 }, { modifier: false });
    bonus = `"또 왔구나! 사탕 하나 더 줄게~" (단골 ${n}번째 · 배고픔 -5)`;
  } else if (n >= 5 && n % 5 === 0) {
    applyEffect({ wallet: 500 }, { modifier: false });
    bonus = `"우리 단골 로이! 오늘은 500원 깎아 줄게." (단골 ${n}번째 · 용돈 +500원)`;
  }
  renderStats(state.character);
  checkBadges();
  return bonus;
};

// ── 하굣길 같이 걷기 ──
window.afterSchoolFriendWalk = async function afterSchoolFriendWalk() {
  if (!state.character || !(state.friendDefs || []).length) return;
  if (state.dayClock >= 18 * 60) return;
  const close = state.friendDefs.filter((f) => friendAffinity(f.id) >= 30);
  if (!close.length || Math.random() > 0.4) return;
  const f = close[Math.floor(Math.random() * close.length)];
  const go = await presentChoice("event-panel", `${f.icon} ${f.name}`, [
    { label: "👫 같이 가자!", value: true },
    { label: "🚶 오늘은 혼자 갈래", value: false },
  ], { body: `"로이야, 오늘 같이 집에 갈래?"`, speaker: `friend_${f.id}`, instant: true });
  if (!go) return;
  addFriendAffinity(f.id, 4);
  const applied = applyEffect({ social: 1, stress: -4 }, { modifier: false });
  renderStats(state.character);
  if (typeof diary === "function") diary(`하굣길에 ${f.name}(이)랑 같이 수다 떨면서 걸었다.`);
  window.show3DToast?.(`👫 ${f.name}(와)과 같이 걸었다 · 호감도 +4 · ${signedEffectText(applied)}`, 3000);
};

// ── 📸 사진 ──
function readPhotos() {
  try {
    const a = JSON.parse(localStorage.getItem(PHOTO_KEY) || "[]");
    return Array.isArray(a) ? a : [];
  } catch (err) {
    return [];
  }
}
function writePhotos(list) {
  for (let n = list.length; n >= 0; n--) {
    try {
      localStorage.setItem(PHOTO_KEY, JSON.stringify(list.slice(-n || list.length)));
      return true;
    } catch (err) {
      list = list.slice(1); // 공간이 모자라면 오래된 사진부터 지운다
    }
  }
  return false;
}
window.onPhotoTaken3D = function onPhotoTaken3D(dataUrl, placeName, landmarkId = null) {
  if (!state.character || !dataUrl) return;
  const c = collState();
  const list = readPhotos();
  const nearLm = collDefs().landmarks.find((l) => l.id === landmarkId);
  if (nearLm) placeName = `${nearLm.icon} ${nearLm.name} 인증샷`;
  list.push({ day: state.day, clock: state.dayClock, place: placeName || "동네 어딘가", data: dataUrl, landmark: nearLm?.id ?? null });
  while (list.length > PHOTO_MAX) list.shift();
  writePhotos(list);
  c.photos += 1;
  window.show3DToast?.(`📸 찰칵! 사진첩에 넣었어요${placeName ? ` — ${placeName}` : ""}`, 2200);
  checkBadges();
  saveGame();
};

// ── 💨 능력치 → 3D 이동 속도 ──
window.getRoyMoveBonus = function getRoyMoveBonus() {
  const s = state.character?.stats;
  const buff = Number(window.getMoveSpeedBuff?.() || 0);
  if (!s) return { run: 1 + buff, walk: 1 + buff };
  const k = (v) => Math.max(0, Math.min(1, ((v ?? 10) - 10) / 70));
  return {
    run: 1 + k(s.agility) * 0.3 + k(s.stamina) * 0.1 + buff,
    walk: 1 + k(s.agility) * 0.1 + buff,
  };
};

// 3D 동네에서 쓰는 순발력 — 벽타기 성공률 판정에 쓴다(운영자모드)
window.getRoyAgility = function getRoyAgility() {
  return Number(state.character?.stats?.agility ?? 10);
};

// ── 주간 통지표 ──
function startWeekSnapshot() {
  const c = collState();
  c.week = { startDay: state.day, stats: { ...(state.character?.stats || {}) }, badges: [], stamps: [], safety: { ...c.safety }, goodDeeds: c.goodDeeds, friends: Object.fromEntries((state.friendDefs || []).map((f) => [f.id, friendAffinity(f.id)])) };
}
function buildWeeklyReport() {
  const c = collState();
  const w = c.week;
  if (!w) return null;
  const stats = state.character.stats;
  const gains = Object.keys(STAT_LABELS)
    .filter((k) => k !== "delinquency")
    .map((k) => ({ k, d: (stats[k] ?? 0) - (w.stats[k] ?? 0) }))
    .filter((g) => g.d > 0)
    .sort((a, b) => b.d - a.d);
  const friendUps = (state.friendDefs || [])
    .map((f) => ({ f, d: friendAffinity(f.id) - (w.friends?.[f.id] ?? 0) }))
    .filter((x) => x.d > 0)
    .sort((a, b) => b.d - a.d);
  const greens = c.safety.green - (w.safety?.green ?? 0);
  const reds = c.safety.red - (w.safety?.red ?? 0) + (c.safety.hits - (w.safety?.hits ?? 0));
  const deeds = c.goodDeeds - (w.goodDeeds ?? 0);
  const delinq = (stats.delinquency ?? 0) - (w.stats.delinquency ?? 0);
  const top = gains[0];
  const total = gains.reduce((s, g) => s + g.d, 0);
  let mom;
  if (delinq > 0) mom = "이번 주엔 조금 걱정되는 일도 있었네. 엄마랑 약속 하나만 지켜 볼까?";
  else if (top && top.d >= 5) mom = `와, ${STAT_LABELS[top.k]}이(가) 쑥쑥 자랐구나! 로이가 열심히 한 게 다 보여.`;
  else if (total === 0) mom = "이번 주는 푹 쉬었구나. 쉬는 것도 중요해! 다음 주엔 하나만 새로 도전해 보자.";
  else mom = "조금씩이라도 매일 자라는 로이가 자랑스러워!";
  if ((state.character.condition.stress ?? 0) >= 60) mom += " 그런데 많이 지쳐 보여… 이번 주엔 쉬는 날도 꼭 넣자.";
  if (reds > 0) mom += " 그리고 길에서는 꼭 초록불에 건너기, 약속!";
  else if (greens >= 5) mom += " 신호도 잘 지켰다니 안전왕이네!";
  const stickers = Math.min(5, 1 + Math.floor(total / 4) + (w.badges?.length ? 1 : 0) + (deeds > 0 ? 1 : 0));
  return { from: w.startDay, to: state.day - 1, gains, total, badges: w.badges || [], stamps: w.stamps || [], greens, reds, deeds, friendUps, mom, stickers };
}
function weeklyReportHtml(r) {
  const badgeDefs = collDefs().badges;
  const gains = r.gains.slice(0, 6).map((g) => `<li>${STAT_ICONS[g.k] ?? ""} ${STAT_LABELS[g.k]} <b>+${g.d}</b></li>`).join("") || '<li class="muted">이번 주엔 큰 변화가 없었어요</li>';
  const badges = r.badges.map((id) => badgeDefs.find((b) => b.id === id)).filter(Boolean).map((b) => `<span class="coll-chip">${b.icon} ${b.name}</span>`).join("") || '<span class="muted">없음</span>';
  const fr = r.friendUps.slice(0, 3).map((x) => `<span class="coll-chip">${x.f.icon} ${x.f.name} +${x.d}</span>`).join("") || '<span class="muted">없음</span>';
  return `
    <div class="report-card">
      <div class="report-stamp">${"⭐".repeat(r.stickers)}</div>
      <p class="muted">Day ${r.from} ~ Day ${r.to} · ${collGrade()}학년 이로이</p>
      <h4>📈 이번 주에 자란 능력</h4><ul class="report-gains">${gains}</ul>
      <h4>🏅 새 배지</h4><div class="coll-chips">${badges}</div>
      <h4>👫 더 친해진 친구</h4><div class="coll-chips">${fr}</div>
      <h4>🗺️ 탐험 · 🚦 안전 · 😇 착한 일</h4>
      <p>도감 도장 ${r.stamps.length}개 · 초록불 건너기 ${r.greens}번${r.reds ? ` · ⚠️ 위험했던 일 ${r.reds}번` : ""} · 착한 일 ${r.deeds}번</p>
      <div class="report-mom"><span>👩 엄마 한마디</span><p>${r.mom}</p></div>
    </div>`;
}

// ── 꿈 엔딩 ──
function dreamEndingHtml({ grade, final = false } = {}) {
  const d = (typeof evaluateDream === "function" ? evaluateDream() : null) || currentDream();
  const dp = collDefs().dreamPlaces?.[d?.id ?? "unknown"] || collDefs().dreamPlaces?.unknown || { place: "우리 동네", scene: "" };
  const stats = state.character.stats;
  const top = Object.entries(stats).filter(([k]) => k !== "delinquency").sort((a, b) => b[1] - a[1]).slice(0, 3);
  const c = collState();
  const nBadges = Object.keys(c.badges).length;
  const title = c.title ? collDefs().badges.find((b) => b.id === c.title) : null;
  return `
    <div class="dream-ending${final ? " final" : ""}">
      <div class="dream-ending-icon">${d?.icon ?? "🌈"}</div>
      <h4>${final ? "🎓 초등학교 졸업 — 20년 뒤의 로이" : `${grade}학년을 마친 로이의 꿈`}</h4>
      <p class="dream-ending-name">${d && d.id !== "unknown" ? `${d.name}` : "아직 꿈을 찾는 중"}</p>
      <p class="dream-ending-place">📍 ${dp.place}</p>
      <p class="dream-ending-scene">${dp.scene}</p>
      ${d?.line ? `<p class="dream-ending-line">"${d.line}"</p>` : ""}
      <div class="coll-chips">${top.map(([k, v]) => `<span class="coll-chip">${STAT_ICONS[k]} ${STAT_LABELS[k]} ${v}</span>`).join("")}</div>
      <p class="muted">모은 배지 ${nBadges}개${title ? ` · 대표 칭호 ${title.icon} ${title.name}` : ""} · 다녀온 명소 ${landmarkCount()}곳</p>
      ${final ? "" : '<p class="muted">능력치를 다르게 키우면 꿈도 바뀌어요. 6학년을 마치면 최종 엔딩!</p>'}
    </div>`;
}

// ── 모달(통지표·엔딩) ──
function openCollModal(title, html, { okLabel = "확인" } = {}) {
  return new Promise((resolve) => {
    let m = document.getElementById("coll-modal");
    if (!m) {
      m = document.createElement("div");
      m.id = "coll-modal";
      m.className = "help-modal";
      m.innerHTML = `<div class="help-card coll-card" role="dialog" aria-modal="true"><h3 id="coll-modal-title"></h3><div id="coll-modal-body"></div><button type="button" id="coll-modal-ok" class="coll-ok-btn">확인</button></div>`;
      document.body.appendChild(m);
    }
    m.querySelector("#coll-modal-title").textContent = title;
    m.querySelector("#coll-modal-body").innerHTML = html;
    const ok = m.querySelector("#coll-modal-ok");
    ok.textContent = okLabel;
    m.hidden = false;
    ok.onclick = () => {
      m.hidden = true;
      resolve();
    };
  });
}

// ── 날이 바뀔 때(main.js advanceToNextDay에서 부른다) ──
window.onCollectionNewDay = function onCollectionNewDay() {
  if (!state.character || !COLL.defs) return;
  const c = collState();
  if (!c.week) startWeekSnapshot();
  const dow = weekdayOf(state.day);
  if (dow === 1 && state.day - (c.week.startDay ?? state.day) >= 3) {
    const r = buildWeeklyReport();
    if (r) c.pending.push({ type: "weekly", report: r });
    startWeekSnapshot();
  }
  const p = collDateParts();
  if (p.m === 3 && p.d === 1 && state.day > 1 && !c.yearEnds[p.y]) {
    c.yearEnds[p.y] = true;
    const finished = collGrade() - 1;
    c.pending.push({ type: "yearEnd", grade: finished, final: finished >= 6 });
  }
  // 친구 생일
  Object.entries(collDefs().birthdays || {}).forEach(([fid, mmdd]) => {
    const f = friendById(fid);
    if (!f || mmdd !== collMMDD() || c.birthdays[`${p.y}:${fid}`]) return;
    c.birthdays[`${p.y}:${fid}`] = true;
    c.pending.push({ type: "birthday", friendId: fid });
  });
  checkBadges({ quiet: true });
};

// 내 방에 들어오면 쌓인 일(통지표·엔딩·생일 초대·착한 일 보답)을 하나씩 보여 준다
window.collectionHomeTick = async function collectionHomeTick() {
  if (!state.character || !COLL.defs || COLL.homeBusy || state.worldBusy || state.dayRunning) return;
  const c = collState();
  if (!c.week) startWeekSnapshot();
  if (!c.pending.length) return;
  COLL.homeBusy = true;
  try {
    while (c.pending.length) {
      const item = c.pending.shift();
      if (item.type === "weekly") {
        await openCollModal("📮 이번 주 성장 통지표", weeklyReportHtml(item.report), { okLabel: "엄마한테 보여 주기 👍" });
        recordMemory(`📮 주간 통지표를 받았다 (칭찬 스티커 ${item.report.stickers}개)`, "report");
      } else if (item.type === "yearEnd") {
        await openCollModal(item.final ? "🎓 최종 엔딩" : `🎒 ${item.grade}학년 마무리`, dreamEndingHtml({ grade: item.grade, final: item.final }), { okLabel: item.final ? "🎉 끝까지 함께해 줘서 고마워!" : `${item.grade + 1}학년 시작!` });
        const d = evaluateDream();
        recordMemory(`🎒 ${item.grade}학년을 마쳤다 — 꿈: ${d?.name ?? "아직 찾는 중"}`, "dream");
      } else if (item.type === "birthday") {
        await runBirthdayInvite(item.friendId);
      } else if (item.type === "goodDeedGift") {
        const gifts = [
          ["👵 옆집 할머니", "로이가 착한 일을 많이 한다는 소문을 들었다며 귤 한 봉지를 주셨다!", { hunger: -15, selfEsteem: 2 }],
          ["🏪 가게 사장님", "\"동네에서 로이 칭찬이 자자하더라!\" 하시며 문화상품권을 주셨다!", { wallet: 3000, selfEsteem: 2 }],
          ["👮 경찰 아저씨", "착한 어린이 표창장을 주셨다! 학교에서 친구들이 박수를 쳐 줬다.", { selfEsteem: 3, insa: 2 }],
        ];
        const g = gifts[(item.n / 3) % gifts.length | 0];
        const applied = applyEffect(g[2], { modifier: false });
        renderStats(state.character);
        await presentChoice("event-panel", `😇 착한 일 ${item.n}번의 보답`, [{ label: "감사합니다! 🙇", value: true }], {
          body: `${g[0]}께서 ${g[1]}\n(${signedEffectText(applied)})`,
          tone: "event",
          speaker: "iroi",
        });
        recordMemory(`😇 착한 일 보답 — ${g[0]}께 선물을 받았다`, "event");
      }
      saveGame();
    }
  } finally {
    COLL.homeBusy = false;
  }
  renderRoomDecor();
};

async function runBirthdayInvite(fid) {
  const f = friendById(fid);
  if (!f) return;
  const aff = friendAffinity(fid);
  const canGo = state.dayClock < 18 * 60;
  const opts = [
    { label: "🎁 선물 사서 파티에 간다 (3,000원 · 2시간)", value: "go", disabled: !canGo || state.character.wallet < 3000, hint: !canGo ? "파티가 끝났어요" : state.character.wallet < 3000 ? "용돈 부족" : "호감도 +15" },
    { label: "💌 축하 문자만 보낸다", value: "msg", hint: "호감도 +3" },
  ];
  const pick = await presentChoice("event-panel", `🎂 ${f.name} 생일 초대장`, opts, {
    body: `${aff >= 40 ? `"로이야! 오늘 내 생일이야. 우리 집에서 파티하는데 꼭 와!"` : `"로이야… 오늘 내 생일인데, 혹시 올 수 있어?"`}`,
    speaker: `friend_${fid}`,
    instant: true,
  });
  if (pick === "go") {
    state.character.wallet -= 3000;
    addFriendAffinity(fid, 15);
    const applied = applyEffect({ social: 2, insa: 1, stress: -10, hunger: -20 }, { modifier: false });
    state.dayClock = Math.min(BEDTIME_MIN, state.dayClock + 120);
    renderStats(state.character);
    recordMemory(`🎂 ${f.name}의 생일 파티에 갔다`, "friend");
    if (typeof diary === "function") diary(`${f.name} 생일 파티에 가서 케이크를 먹고 신나게 놀았다!`);
    await presentChoice("event-panel", "🎉 생일 파티", [{ label: "▶ 집으로", value: true }], {
      body: `케이크 촛불을 같이 불고, 게임도 하고 신나게 놀았다! ${f.name}(이)가 정말 좋아했다.\n(${signedEffectText(applied)} · 호감도 +15)`,
      speaker: "iroi",
    });
    renderHomeHub();
  } else {
    addFriendAffinity(fid, 3);
    collToast(`💌 ${f.name}에게 생일 축하 문자를 보냈다 · 호감도 +3`);
  }
}

// ── 🛋️ 방 꾸미기 ──
const DECOR_SPOTS = {
  floor: [[14, 86], [80, 88], [30, 90], [66, 91], [92, 84]],
  desk: [[8, 58], [90, 56], [20, 60]],
  shelf: [[12, 30], [24, 28], [78, 30], [88, 28], [36, 26]],
  wall: [[64, 22], [42, 18]],
};
const DECOR_SVG = {
  hanbok:
    '<svg viewBox="0 0 64 64" width="100%" height="100%"><path d="M20 10h24l6 14-8 4v28H22V28l-8-4z" fill="#ffd1dc" stroke="#7a3550" stroke-width="2"/><path d="M22 28h20v28H22z" fill="#e2345a"/><path d="M26 10l6 12 6-12" fill="#fff" stroke="#7a3550" stroke-width="1.5"/><path d="M32 22l-6 10M32 22l7 9" stroke="#c4123a" stroke-width="3" stroke-linecap="round"/><path d="M14 24l-4 6 8 2M50 24l4 6-8 2" fill="#7fc8f8" stroke="#2c6d99" stroke-width="1.5"/></svg>',
  santahat:
    '<svg viewBox="0 0 64 48" width="100%" height="100%"><path d="M8 38C14 14 30 4 46 8c6 2 8 10 6 18l-6-6C40 16 30 20 26 38z" fill="#d62828"/><rect x="4" y="34" width="40" height="10" rx="5" fill="#fff"/><circle cx="54" cy="28" r="6" fill="#fff"/></svg>',
};
function decorVisual(d) {
  return d.svg ? `<span class="decor-svg">${DECOR_SVG[d.svg] ?? ""}</span>` : d.icon;
}
function renderRoomDecor() {
  const scene = document.querySelector("#view-home .room-scene");
  if (!scene || !state.character || !COLL.defs) return;
  const c = collState();
  let layer = scene.querySelector(".room-deco");
  if (!layer) {
    layer = document.createElement("div");
    layer.className = "room-deco";
    scene.insertBefore(layer, scene.querySelector(".room-char-wrap"));
  }
  const used = { floor: 0, desk: 0, shelf: 0, wall: 0 };
  let html = "";
  let hatHtml = "";
  c.decor.owned.forEach((id) => {
    if (c.decor.hidden.includes(id)) return;
    const d = collDefs().decor.find((x) => x.id === id);
    if (!d) return;
    if (d.spot === "hat") {
      hatHtml = `<span class="room-hat" title="${d.name}">${decorVisual(d)}</span>`;
      return;
    }
    const spots = DECOR_SPOTS[d.spot] || DECOR_SPOTS.floor;
    const [x, y] = spots[used[d.spot] % spots.length];
    used[d.spot] += 1;
    html += `<span class="room-deco-item spot-${d.spot}" style="left:${x}%;top:${y}%" title="${d.name}">${decorVisual(d)}</span>`;
  });
  // 성장 배지는 방 선반 위 트로피로 보인다(능력치가 자라면 방이 달라진다)
  const growth = collDefs().badges.filter((b) => b.group === "성장" && c.badges[b.id]);
  if (growth.length) html += `<div class="room-trophies" title="성장 트로피">${growth.map((b) => `<span title="${b.name}">${b.icon}</span>`).join("")}</div>`;
  layer.innerHTML = html;
  const avatar = document.getElementById("room-avatar");
  avatar?.querySelector(".room-hat")?.remove();
  if (avatar && hatHtml) avatar.insertAdjacentHTML("beforeend", hatHtml);
  // 대표 칭호
  const bar = document.getElementById("home-status-bar");
  let tEl = document.getElementById("home-title-chip");
  const tb = c.title ? collDefs().badges.find((b) => b.id === c.title) : null;
  if (bar && tb) {
    if (!tEl) {
      tEl = document.createElement("button");
      tEl.type = "button";
      tEl.id = "home-title-chip";
      tEl.className = "room-title-chip";
      tEl.addEventListener("click", () => showView("badges"));
      bar.prepend(tEl);
    }
    tEl.textContent = `${tb.icon} ${tb.name}`;
  } else if (tEl) tEl.remove();
}
window.renderRoomDecor = renderRoomDecor;

window.renderDecorShop = function renderDecorShop(listEl) {
  if (!listEl || !COLL.defs) return;
  const c = collState();
  const head = document.createElement("li");
  head.className = "shop-section-head";
  head.innerHTML = "<strong>🛋️ 방 꾸미기 · 🎁 시즌 한정</strong><span class=\"muted\"> — 사면 내 방에 놓여요</span>";
  listEl.appendChild(head);
  collDefs()
    .decor.filter((d) => !d.season || collInSeason(d.season) || c.decor.owned.includes(d.id))
    .forEach((d) => {
      const owned = c.decor.owned.includes(d.id);
      const li = document.createElement("li");
      li.innerHTML = `<div class="item-row"><span class="item-icon decor-icon">${decorVisual(d)}</span><span><strong>${d.name}</strong> — ${d.price}원${d.season ? ` <span class="season-tag">${d.season.label}</span>` : ""}<br><span class="muted">${d.spot === "hat" ? "로이가 방에서 써요" : "내 방 장식"}</span></span></div>`;
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "shop-buy-btn";
      btn.textContent = owned ? "✅ 있음" : "구매";
      btn.disabled = owned || state.dayRunning || state.character.wallet < d.price;
      btn.addEventListener("click", () => {
        if (owned || state.character.wallet < d.price) return;
        state.character.wallet -= d.price;
        if (d.spot === "hat") {
          // 모자는 하나만 쓴다 — 새로 산 걸 쓰고 나머지는 벗는다
          collDefs().decor.filter((x) => x.spot === "hat" && x.id !== d.id).forEach((x) => {
            if (!c.decor.hidden.includes(x.id)) c.decor.hidden.push(x.id);
          });
        }
        c.decor.owned.push(d.id);
        renderStats(state.character);
        checkBadges();
        saveGame();
        renderShop();
        renderRoomDecor();
        if (typeof showShopFeedback === "function") showShopFeedback(`${d.icon ?? "🎁"} ${d.name}을(를) 샀다! 내 방에 놓았어요 (잔액 ${state.character.wallet}원)`);
      });
      li.appendChild(btn);
      listEl.appendChild(li);
    });
  // 지금은 못 사는 시즌 한정 미리보기
  const later = collDefs().decor.filter((d) => d.season && !collInSeason(d.season) && !c.decor.owned.includes(d.id));
  if (later.length) {
    const li = document.createElement("li");
    li.className = "shop-later";
    li.innerHTML = `<span class="muted">⏳ 다른 계절에 나와요: ${later.map((d) => `${d.icon ?? "🎁"} ${d.name}(${d.season.label} ${d.season.from.replace("-", "/")}~)`).join(" · ")}</span>`;
    listEl.appendChild(li);
  }
};

// ── 📅 일정 예상(이번 주 계획의 득실) ──
window.renderPlanForecast = function renderPlanForecast() {
  const el = document.getElementById("plan-forecast");
  if (!el || !state.character) return;
  const days = plannerDays().filter((d) => d >= state.day);
  const gain = {};
  let academies = 0, activities = 0, money = 0, freeDays = 0, hardDays = [];
  const add = (eff, mult = 1) => Object.entries(eff || {}).forEach(([k, v]) => {
    if (k === "wallet") money += v * mult;
    else if (STAT_LABELS[k]) gain[k] = (gain[k] ?? 0) + v * mult;
  });
  days.forEach((day) => {
    const blocks = planFor(day);
    let stress = 0;
    let lastEnd = 0;
    blocks.forEach((b) => {
      lastEnd = Math.max(lastEnd, b.endMin);
      if (b.kind === "school") stress += SCHOOL_STRESS;
      else if (b.kind === "academy") {
        const a = state.academies.find((x) => x.id === b.academyId);
        const cat = a ? state.categoryMap[a.categoryId] : null;
        if (cat) add(cat.growth);
        stress += ACADEMY_STRESS;
        academies += 1;
      } else if (b.kind === "activity") {
        const act = state.activities.find((x) => x.id === b.activityId);
        if (act) add(act.effect);
        if ((act?.effect?.stress ?? 0) < 0) stress += act.effect.stress;
        activities += 1;
      } else if (b.kind === "afterschool" || b.kind === "care") stress += 4;
    });
    if (lastEnd <= 16 * 60) freeDays += 1;
    if (stress - DAILY_STRESS_RECOVERY >= 25) hardDays.push(WEEKDAY_LABELS[weekdayOf(day)]);
  });
  const tops = Object.entries(gain).filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1]).slice(0, 6);
  const nowStress = state.character.condition.stress ?? 0;
  const warn = hardDays.length
    ? `😵 <b>${hardDays.join("·")}요일</b>은 일정이 빡빡해서 스트레스가 쌓여요${nowStress >= 50 ? " — 지금도 지쳐 있으니 몸살이 날 수 있어요!" : "."}`
    : "😊 무리하지 않는 일정이에요.";
  const play = freeDays
    ? `👫 오후 4시 전에 끝나는 날이 <b>${freeDays}일</b> — 친구랑 놀거나 동네 탐험할 시간이 있어요.`
    : "👫 매일 늦게 끝나서 친구랑 놀 시간이 거의 없어요.";
  el.innerHTML = `
    <h4>🔮 이번 계획대로 하면…</h4>
    <div class="coll-chips">${tops.map(([k, v]) => `<span class="coll-chip">${STAT_ICONS[k]} ${STAT_LABELS[k]} +${v}</span>`).join("") || '<span class="muted">학원·활동을 넣으면 예상 성장이 보여요</span>'}</div>
    <p>📚 학원 ${academies}번 · 🧺 활동 ${activities}번${money ? ` · 💰 용돈 ${money > 0 ? "+" : ""}${money}원` : ""}</p>
    <p>${warn}</p>
    <p>${play}</p>`;
};

// ── 🏅 배지·도감 화면 ──
let collTab = "badges";
window.renderCollectionView = function renderCollectionView() {
  const root = document.getElementById("collection-body");
  const tabs = document.getElementById("collection-tabs");
  if (!root || !tabs) return;
  if (!COLL.defs) {
    root.innerHTML = '<p class="muted">불러오는 중…</p>';
    COLL.ready.then(() => window.renderCollectionView());
    return;
  }
  checkBadges({ quiet: true });
  const c = collState();
  const D = collDefs();
  const nCats = D.cats.filter((k) => c.cats[k.id]).length;
  const tabDefs = [
    ["badges", `🏅 배지 ${Object.keys(c.badges).length}/${D.badges.length}`],
    ["spots", `📮 동네 도감 ${Object.keys(c.stamps).length}/${D.spots.length}`],
    ["landmarks", `🏯 서울 명소 ${landmarkCount()}/${D.landmarks.length}`],
    ["palace", `👑 경복궁 도감 ${palaceCount()}/${palaceList().length}`],
    ["hidden", `🐱 숨은 친구 ${nCats + Object.keys(c.treasures).length}/${D.cats.length + D.treasures.length}`],
    ["photos", `📸 사진첩 ${readPhotos().length}`],
    ["dream", "🔮 꿈 미리보기"],
  ];
  tabs.innerHTML = tabDefs.map(([id, label]) => `<button type="button" class="coll-tab${id === collTab ? " active" : ""}" data-tab="${id}">${label}</button>`).join("");
  tabs.querySelectorAll("button").forEach((b) => b.addEventListener("click", () => {
    collTab = b.dataset.tab;
    window.renderCollectionView();
  }));

  const s = c.safety;
  const summary = `<p class="coll-summary">🦺 안전 점수 <b>${safetyScore()}</b> (초록불 ${s.green} · 골목 멈춤 ${s.alleyStop} · 낯선 사람 피하기 ${s.strangerSafe}${s.red + s.hits ? ` · ⚠️ ${s.red + s.hits}` : ""}) · 😇 착한 일 ${c.goodDeeds} · 💡 퀴즈 ${c.quiz.correct}</p>`;

  if (collTab === "badges") {
    const groups = [...new Set(D.badges.map((b) => b.group))];
    root.innerHTML = summary + groups.map((g) => `
      <h3 class="coll-group">${g}</h3>
      <div class="badge-grid">${D.badges.filter((b) => b.group === g).map((b) => {
        const has = !!c.badges[b.id];
        const [have, need] = badgeProgress(b);
        const pct = Math.min(100, Math.round((have / need) * 100));
        return `<div class="badge-card${has ? " has" : ""}${c.title === b.id ? " title" : ""}">
          <div class="badge-medal">${has ? b.icon : "🔒"}</div>
          <div class="badge-name">${b.name}</div>
          <div class="badge-desc">${b.desc}</div>
          ${has ? `<button type="button" class="badge-title-btn" data-badge="${b.id}">${c.title === b.id ? "⭐ 대표 칭호" : "칭호로 달기"}</button><div class="muted badge-day">Day ${c.badges[b.id]}</div>` : `<div class="badge-bar"><i style="width:${pct}%"></i></div><div class="muted badge-day">${Math.min(have, need)} / ${need}</div>`}
        </div>`;
      }).join("")}</div>`).join("");
    root.querySelectorAll(".badge-title-btn").forEach((btn) => btn.addEventListener("click", () => {
      c.title = btn.dataset.badge;
      saveGame();
      renderRoomDecor();
      window.renderCollectionView();
    }));
  } else if (collTab === "spots") {
    root.innerHTML = `<p class="muted">거리 모험에서 실제 동네 장소 가까이 가면 도장이 찍혀요. 도장을 찍으면 그곳에 대한 퀴즈도 나와요!</p>
      <div class="stamp-grid">${D.spots.map((sp) => {
        const has = !!c.stamps[sp.id];
        return `<div class="stamp-card${has ? " has" : ""}"><div class="stamp-ink">${has ? sp.icon : "❔"}</div><div class="stamp-name">${has ? sp.name : sp.name.replace(/[^\s·]/g, (ch, i) => (i < 2 ? ch : "○"))}</div>${has ? `<div class="muted stamp-fact">${sp.fact}</div>` : ""}</div>`;
      }).join("")}</div>`;
  } else if (collTab === "landmarks") {
    const card = (l) => {
      const v = c.landmarks[l.id];
      const goal = c.landmarkGoal === l.id;
      const how = l.placeId != null ? "🚶 거리 모험에서 직접 찾아갈 수 있어요" : l.special === "bikelane" ? "🚲 한강 강가 자전거길로 가 보세요" : `🚇 신금호역에서 지하철 (${l.station})`;
      return `<div class="lm-card${v ? " has" : ""}">
        <div class="lm-icon">${l.icon}</div>
        <div class="lm-main"><div class="lm-name">${l.name}${l.nick ? ` <span class="muted">(${l.nick})</span>` : ""} ${v ? (v.walked ? "👣✅" : "✅") : ""}</div>
        <div class="muted">${how}${l.closedDow != null ? ` · ${WEEKDAY_LABELS[l.closedDow]}요일 휴관` : ""}</div>
        ${v ? `<div class="lm-fact">${l.fact}</div>` : ""}</div>
        ${(!v?.walked && l.placeId != null) || (!v && l.station && l.placeId == null) ? `<button type="button" class="lm-go-btn${goal ? " on" : ""}" data-lm="${l.id}">${goal ? "📍 안내 중" : "🧭 찾아가기"}</button>` : ""}
      </div>`;
    };
    root.innerHTML = `<p class="muted">🏯 문화유산 ${landmarkCount("heritage")}/${D.landmarks.filter((l) => l.cat === "heritage").length} · 🌆 서울 명소 ${landmarkCount("seoul")}/${D.landmarks.filter((l) => l.cat === "seoul").length} — '🧭 찾아가기'를 누르면 거리 모험에서 길잡이 이름표가 깜빡여요.</p>
      <h3 class="coll-group">🏯 한국 문화유산</h3>${D.landmarks.filter((l) => l.cat === "heritage").map(card).join("")}
      <h3 class="coll-group">🌆 서울 명소</h3>${D.landmarks.filter((l) => l.cat === "seoul").map(card).join("")}`;
    root.querySelectorAll(".lm-go-btn").forEach((btn) => btn.addEventListener("click", () => {
      c.landmarkGoal = c.landmarkGoal === btn.dataset.lm ? null : btn.dataset.lm;
      saveGame();
      window.renderCollectionView();
    }));
  } else if (collTab === "palace") {
    const SEC = [["gate", "🚪 궁궐의 문"], ["hall", "👑 임금님이 일하던 곳"], ["life", "🌙 임금님이 생활하던 곳"], ["square", "🗿 광화문광장"]];
    const card = (x) => {
      const has = !!c.palace[x.id];
      const mask = x.name.replace(/[^\s·]/g, (ch, i) => (i < 1 ? ch : "○"));
      return `<div class="stamp-card palace-card${has ? " has" : ""}"><div class="stamp-ink">${has ? x.icon : "❔"}</div><div class="stamp-name">${has ? x.name : mask}${has && x.hanja ? ` <span class="muted">${x.hanja}</span>` : ""}</div>${has ? `<div class="muted stamp-fact">${palaceFact(x).replace(/\n/g, "<br>")}</div><div class="muted badge-day">Day ${c.palace[x.id]}</div>` : ""}</div>`;
    };
    const P = palaceList();
    root.innerHTML = `<p class="muted">경복궁과 광화문광장을 거리 모험으로 걸어 다니며 건물 가까이 가면 도감에 모여요 (${palaceCount()}/${P.length}). 🚇 경복궁역·광화문역에서 내리면 금방이에요! 다 모으면 🎖️ 경복궁 박사 배지!</p>
      ${SEC.map(([k, t]) => { const xs = P.filter((x) => x.sec === k); return xs.length ? `<h3 class="coll-group">${t} <span class="muted">${xs.filter((x) => c.palace[x.id]).length}/${xs.length}</span></h3><div class="stamp-grid">${xs.map(card).join("")}</div>` : ""; }).join("")}`;
    root.querySelectorAll(".palace-card.has").forEach((el) => el.addEventListener("click", () => el.classList.toggle("open")));
  } else if (collTab === "hidden") {
    root.innerHTML = `<p class="muted">동네 공원·골목 어딘가에 길고양이와 보물상자가 숨어 있어요. 거리 모험에서 찾아보세요!</p>
      <h3 class="coll-group">🐱 길고양이</h3><div class="stamp-grid">${D.cats.map((k) => `<div class="stamp-card${c.cats[k.id] ? " has" : ""}"><div class="stamp-ink" style="color:${k.color}">${c.cats[k.id] ? "🐈" : "❔"}</div><div class="stamp-name">${c.cats[k.id] ? k.name : "???"}</div>${c.cats[k.id] ? `<div class="muted stamp-fact">${k.line}</div>` : ""}</div>`).join("")}</div>
      <h3 class="coll-group">💎 보물상자</h3><div class="stamp-grid">${D.treasures.map((t) => `<div class="stamp-card${c.treasures[t.id] ? " has" : ""}"><div class="stamp-ink">${c.treasures[t.id] ? "💎" : "❔"}</div><div class="stamp-name">${c.treasures[t.id] ? t.name : "???"}</div></div>`).join("")}</div>`;
  } else if (collTab === "photos") {
    const list = readPhotos().slice().reverse();
    root.innerHTML = list.length
      ? `<p class="muted">거리 모험의 📸 버튼으로 찍은 사진이에요 (최근 ${PHOTO_MAX}장까지).</p><div class="photo-grid">${list.map((p) => `<figure class="photo-card${p.landmark ? " lm" : ""}"><img src="${p.data}" alt="${p.place}"><figcaption>${p.landmark ? "🏅 " : ""}${p.place} · Day ${p.day}</figcaption></figure>`).join("")}</div>`
      : '<p class="muted">아직 사진이 없어요. 거리 모험에서 오른쪽 위 📸 버튼을 눌러 찍어 보세요!</p>';
  } else if (collTab === "dream") {
    root.innerHTML = `<p class="muted">지금처럼 자라면 로이는 이런 어른이 될지도 몰라요. 학년이 끝날 때마다(3월 1일) 꿈 엔딩 카드가 나오고, 6학년을 마치면 최종 엔딩을 봐요.</p>${dreamEndingHtml({ grade: collGrade() })}`;
  }
};

// 저장을 불러온 뒤·데이터가 다 준비되면 한 번 정리한다
COLL.ready.then(() => {
  const wait = () => {
    if (!state.character) return setTimeout(wait, 400);
    collState();
    if (!state.collection.week) startWeekSnapshot();
    checkBadges({ quiet: true });
    renderRoomDecor();
    if (document.getElementById("view-shop") && typeof renderShop === "function") renderShop();
    if (typeof renderTimetable === "function") window.renderPlanForecast();
  };
  wait();
});
