// place.csv가 유형을 한글 단어로 적어도("우리집"/"학교"/"학원"/"공원") 내부적으로는 기존 짧은 코드로 다룬다
const CSV_TYPE_ALIASES = { 우리집: "H", 학교: "school", 학원: "A", 공원: "park" };

// 능력치 3분류 (신체능력 · 학습능력 · 성격/인성)
const STAT_GROUPS = [
  { id: "body", label: "신체능력", shortLabel: "신체", icon: "🏃", stats: ["stamina", "power", "agility", "dexterity"] },
  { id: "study", label: "학습능력", shortLabel: "학습", icon: "📚", stats: ["language", "math", "perception", "logic", "focus", "expression"] },
  { id: "character", label: "성격/인성", shortLabel: "성격", icon: "💖", stats: ["social", "diligence", "insa", "selfEsteem", "digital", "delinquency"] },
];

const STAT_LABELS = {
  stamina: "체력",
  power: "근력",
  agility: "순발력",
  dexterity: "손재주",
  language: "언어",
  math: "수리",
  perception: "지각",
  logic: "논리",
  focus: "집중력",
  expression: "표현력",
  social: "사회성",
  diligence: "성실성",
  insa: "인싸력",
  selfEsteem: "자존감",
  digital: "디지털",
  delinquency: "비행화",
};

const STAT_ICONS = {
  stamina: "❤️",
  power: "💪",
  agility: "⚡",
  dexterity: "✋",
  language: "📖",
  math: "🧮",
  perception: "🔍",
  logic: "🧩",
  focus: "🎯",
  expression: "🎨",
  social: "🗣️",
  diligence: "✍️",
  insa: "⭐",
  selfEsteem: "🌟",
  digital: "💻",
  delinquency: "😈",
};

const STAT_INFO = {
  stamina: "오래 움직여도 덜 지치는 힘. 체육 활동·줄넘기·인라인으로 오른다.",
  power: "힘과 운동 수행력. 태권도·즐거운 생활 신체 놀이로 오른다.",
  agility: "재빠르게 반응하는 힘. 축구·피구·인라인·술래잡기로 오른다.",
  dexterity: "손으로 만들고 다루는 솜씨. 공예·클레이·악기·요리·로봇 조립으로 오른다.",
  language: "읽기·쓰기·말하기. 국어·논술·영어·한자로 오른다.",
  math: "수와 연산, 도형, 시계 보기. 수학·주산·문제집으로 오른다.",
  perception: "주변을 관찰하고 알아차리는 힘. 슬기로운 생활·과학실험·나들이로 오른다.",
  logic: "차근차근 생각하는 힘. 코딩·로봇·체스/바둑으로 오른다.",
  focus: "한 가지에 오래 집중하는 힘. 한자·주산·바둑·자율학습으로 오른다.",
  expression: "그림·음악·몸짓으로 표현하는 힘. 미술·음악·댄스·연극으로 오른다.",
  social: "친구와 어울리고 협동하는 힘. 창의적 체험활동·친구 돕기·함께 놀기로 오른다.",
  diligence: "약속과 규칙을 지키는 생활 태도. 바른 생활·학원 수업으로 오르고 지각하면 떨어진다.",
  insa: "친구들 사이의 인기. 포켓몬카드·반갑게 인사·방송댄스로 오른다.",
  selfEsteem: "스스로를 믿는 마음. 친구 돕기·위기 대처·분실물 신고로 오른다.",
  digital: "컴퓨터와 디지털 도구를 다루는 힘. 컴퓨터(ICT)·AI·코딩으로 오른다.",
  delinquency: "나쁜 길로 빠지는 정도 — 낮을수록 좋다. 분실물을 몰래 가지거나 장난전화를 하면 오른다.",
};

// 높을수록 나쁜 능력치 — 게이지 색을 다르게 표시
const NEGATIVE_STATS = new Set(["delinquency"]);

const CONDITION_ICONS = { hunger: "🍚", staminaNow: "🔋", stress: "😵", wallet: "💰" };
const CONDITION_LABELS = { hunger: "배고픔", staminaNow: "기력", stress: "스트레스", wallet: "용돈" };
const SCHOOL_ICON = "🏫";

const HOME_FALLBACK = { lat: 37.5495, lng: 127.0203 };
const CHILD_WALK_M_PER_MIN = 70;
const HOME_SCHOOL_WALK_MIN = 10;
// 학교 시간표 기본값 — 실제 값은 data/school_schedule.json에서 읽어 덮어쓴다.
let SCHOOL_START_MIN = 8 * 60 + 30;
let SCHOOL_LATE_MIN = 8 * 60 + 50;
const MORNING_CARE_LATE_MIN = 9 * 60;
// 수업·쉬는 시간 연출 속도 — 2026-11 1.5배 빠르게(1400 → 933ms, 3000 → 2000ms)
const PHASE_SPEEDUP = 1.5;
const SEGMENT_PHASE_MS = Math.round(1400 / PHASE_SPEEDUP);
const AFTERSCHOOL_STRESS = 8;
const AUTONOMOUS_STUDY_STRESS = 6;
const AUTONOMOUS_STUDY_EFFECT = { focus: 1, diligence: 1, staminaNow: -3 };

// 돌발사건 — 걷는 동안 게임 1분마다 확률 판정
const EVENT_CHANCE_PER_MIN = 0.07;
const EVENT_COOLDOWN_MIN = 6;
const MAX_EVENTS_PER_DAY = 3;
const HOTPLACE_SEARCH_RADIUS_M = 900;

const HIGH_HUNGER = 70; // 0 = 배부름, 100 = 매우 배고픔 (70 이상이면 배고픔 페널티·뛰기 불가)
const LOW_ENERGY = 20;
const LOW_STAMINA_RUN_LOCK = 15;
const FREE_DAY_START_MIN = 7 * 60 + 30; // 07:30 내 방에서 하루 시작
const LATE_DILIGENCE_PENALTY = 1;
const SAVE_KEY = "roymaker-save-v2";
const CLOUD_SAVE_ID = "iroi"; // 가족 공용 세이브 — Firestore의 saves/{CLOUD_SAVE_ID} 문서 하나를 모든 기기가 공유
const FIREBASE_SDK_VERSION = "10.14.1";
const SLEEP_FADE_MS = 900;
const SLEEP_HOLD_MS = 700;
const ACADEMY_LESSON_MIN = 60;
const WAIT_PHASE_MS = Math.round(3000 / PHASE_SPEEDUP);
const MOVE_SPEED_MPS = 60;
const GAME_MIN_PER_REAL_SEC = 1.0;
const ARRIVAL_RADIUS_M = 20;
// 히스테리시스: 진입 반경(ARRIVAL_RADIUS_M)보다 넉넉하게 벗어나야 "다시 물어봐도 되는 상태"로 풀린다
// — 경계선 바로 위에서 서성일 때 선택창이 껐다 켜졌다 반복되는 걸 막는다
const DEPART_RADIUS_M = 30;
const MAP_ZOOM_LEVEL = 3;

class DayCancelledEarly extends Error {
  constructor(clock) {
    super("cancelled");
    this.clock = clock;
  }
}

const BUS_FARE = 450;
const SUBWAY_FARE = 450;
const WEEKLY_ALLOWANCE = 10000;
const TRANSIT_M_PER_MIN = 220;
const TRANSIT_RIDE_MS = 1800;

const SCHOOL_STRESS = 10;
const ACADEMY_STRESS = 18;
const DAILY_STRESS_RECOVERY = 15;
const NO_SCHEDULE_STRESS_RECOVERY = 30;
const STRESS_ILLNESS_THRESHOLD = 80;
const STRESS_ILLNESS_RELIEF = 40;

const DAY_TIMELINE_START_MIN = 7 * 60;
const DAY_TIMELINE_END_MIN = 21 * 60;
const ROW_MIN = 30;
const ROW_PX = 15;
const TOTAL_ROWS = (DAY_TIMELINE_END_MIN - DAY_TIMELINE_START_MIN) / ROW_MIN;

const KEY_TO_DIR = {
  ArrowUp: "up",
  ArrowDown: "down",
  ArrowLeft: "left",
  ArrowRight: "right",
  w: "up",
  s: "down",
  a: "left",
  d: "right",
};

const keys = { up: false, down: false, left: false, right: false };

const state = {
  character: null,
  academies: [],
  activities: [],
  items: [],
  clothing: [],
  wardrobe: { owned: [], equipped: { set: null, top: null, bot: null, shoe: null, etc: null } },
  categoryMap: {},
  positions: { home: null, school: null, academies: {}, activities: {} },
  stations: { subway: [], bus: [] },
  charPos: null,
  charOverlay: null,
  map: null,
  hotplaces: [],
  parks: [],
  parkFriends: [],
  friendDefs: [], // data/friends.json — 동네 친구 유형들
  friends: {}, // id → { affinity, met } 호감도
  dreamDefs: [], // data/dreams.json
  dream: null, // { id, since } — 아이가 스스로 갖게 된 장래희망
  album: { memories: [], pages: [] }, // 연대기(앨범)
  travel: [],
  sprite: { dir: "down", frame: null, drawnDir: "down", cache: null, movingAt: 0, riding: null, canvas: null, bubble: null },
  places: {},
  companyVisitedToday: false,
  placeEvents: [],
  walkModeActive: false,
  requestPhone: null,
  school: null,
  subjectMap: {},
  afterschoolCourses: [],
  neulbom: null,
  events: [],
  phone: null,
  taekwondoDobokGiven: false,
  examLastFinishedAt: 0,
  examMonthKey: null,
  creativeCount: 0,
  eventsToday: 0,
  lastEventClock: -Infinity,
  calledToday: new Set(),
  registrations: { active: {}, pending: {} },
  diaryEntries: [],
  weekPlan: {},
  ui: { afterschoolCourse: null, careProgram: null },
  dayRunning: false,
  day: 1,
  dayClock: FREE_DAY_START_MIN,
  dayInitializedDay: 0,
  statsAtStart: null,
  breakfastDone: false,
  lunchDone: false,
  dinnerDone: false,
  partyDone: false,
  ownedItems: [],
  activeBuffs: [],
  shopData: null,
  shops: [],
  shopMap: {},
  outdoors: false,
  worldBusy: false,
  completedBlockIds: [],
  walkDrainMin: 0,
  runDrainMin: 0,
  world3dTriggers: null,
  holidaySet: new Set(),
  cloud: { ready: false, db: null, docRef: null },
};

// 주간 계획: { [dayNumber]: blocks[] } — 월요일에 한 주(월~금)를 짜고, 당일 아침까지 고칠 수 있다

const GAME_START_DATE_UTC = Date.UTC(2026, 2, 1); // Day 1 = 2026년 3월 1일 일요일
const WEEKDAY_LABELS = ["일", "월", "화", "수", "목", "금", "토"];

function gameDateForDay(dayNumber) {
  return new Date(GAME_START_DATE_UTC + (dayNumber - 1) * 86400000);
}

// 봄 3~5월, 여름 6~8월, 가을 9~11월, 겨울 12~2월 — 여행지 계절 제한에 쓴다
const SEASON_LABELS = { spring: "봄", summer: "여름", autumn: "가을", winter: "겨울" };
function seasonForDay(dayNumber) {
  const m = gameDateForDay(dayNumber).getUTCMonth(); // 0=1월
  if (m >= 2 && m <= 4) return "spring";
  if (m >= 5 && m <= 7) return "summer";
  if (m >= 8 && m <= 10) return "autumn";
  return "winter";
}

function gameDateKey(date) {
  const y = date.getUTCFullYear();
  const m = String(date.getUTCMonth() + 1).padStart(2, "0");
  const d = String(date.getUTCDate()).padStart(2, "0");
  return `${y}-${m}-${d}`;
}

function formatGameDate(date) {
  return `${date.getUTCFullYear()}년 ${date.getUTCMonth() + 1}월 ${date.getUTCDate()}일 ${WEEKDAY_LABELS[date.getUTCDay()]}요일`;
}

function weekdayOf(dayNumber) {
  return gameDateForDay(dayNumber).getUTCDay();
}

function vacationOf(dayNumber) {
  const key = gameDateKey(gameDateForDay(dayNumber));
  return (state.school?.vacations ?? []).find((v) => key >= v.start && key <= v.end) ?? null;
}

function isSchoolDay(dayNumber) {
  const date = gameDateForDay(dayNumber);
  const dow = date.getUTCDay();
  if (dow === 0 || dow === 6) return false;
  if (vacationOf(dayNumber)) return false;
  return !state.holidaySet.has(gameDateKey(date));
}

function isWeekday(dayNumber) {
  const dow = weekdayOf(dayNumber);
  return dow >= 1 && dow <= 5;
}

// 평일 9~16시는 엄마·아빠가 회사에 있는 시간 — 이때는 "집으로 돌아와" 같은 말 대신 "이따 보자" 톤을 쓴다
function isParentAtWork(clock) {
  if (!isWeekday(state.day)) return false;
  if (state.holidaySet.has(gameDateKey(gameDateForDay(state.day)))) return false;
  return clock >= 9 * 60 && clock < 16 * 60;
}

// 엄마한테 "오늘 일찍 퇴근할 수 있어?" 라고 물어볼 수 있는 시간대(§15-2) — isParentAtWork보다 넓은 8~18시
function isWeekdayWorkHours8to18(clock) {
  if (!isWeekday(state.day)) return false;
  if (state.holidaySet.has(gameDateKey(gameDateForDay(state.day)))) return false;
  return clock >= 8 * 60 && clock < 18 * 60;
}

function clockToMinutes(text) {
  const [h, m] = text.split(":").map(Number);
  return h * 60 + m;
}

// 요일별 정규수업 시간 — 월·금은 4교시, 화·수·목은 5교시 후 하교
function schoolTimesFor(dayNumber) {
  const dow = weekdayOf(dayNumber);
  const lastPeriod = state.school?.lastPeriodByWeekday?.[dow] ?? 5;
  const segs = state.school?.segments ?? [];
  const last = segs.find((s) => s.type === "period" && s.period === lastPeriod);
  const endMin = last ? last.endMin : 13 * 60 + 40;
  return { startMin: SCHOOL_START_MIN, endMin, lastPeriod };
}

// 방과후교육: 마지막 수업 후 20분 휴식 → 1차시 40분 → 10분 휴식 → 2차시 40분
function afterschoolTimesFor(dayNumber) {
  const cfg = state.school?.afterschool ?? { breakBeforeMin: 20, periodMin: 40, breakBetweenMin: 10 };
  const { endMin: schoolEnd } = schoolTimesFor(dayNumber);
  const startMin = schoolEnd + cfg.breakBeforeMin;
  const p1End = startMin + cfg.periodMin;
  const p2Start = p1End + cfg.breakBetweenMin;
  return { startMin, p1End, p2Start, endMin: p2Start + cfg.periodMin };
}

function schoolBlockFor(dayNumber) {
  const { startMin, endMin } = schoolTimesFor(dayNumber);
  return { id: "school", kind: "school", startMin, endMin };
}

function isRegisteredSlot(academyId, dow, startMin) {
  const reg = state.registrations.active[academyId];
  return !!reg && reg.days.includes(dow) && reg.startMin === startMin;
}

// 주초 일괄 등록을 놓쳤어도 당일 학원에서 바로 정식 등록할 수 있게 한다 — 이후 주에도 계속 적용되도록 active/pending 둘 다 갱신
// 학원 수업을 들을 수 있는지 — 등록 여부와 상관없이 그 학원 운영시간 안이면 수업을 듣는다
function academyClassOpen(academy, dow, startMin, endMin = startMin + ACADEMY_LESSON_MIN) {
  if (!academy) return false;
  if (isRegisteredSlot(academy.id, dow, startMin)) return true;
  if (!academy.hours) return true;
  return startMin >= clockToMinutes(academy.hours.open) && endMin <= clockToMinutes(academy.hours.close);
}

// 하루 기본 시간표: 등교일이면 학교, 그리고 이번 주에 등록된 학원 수업
function buildDefaultBlocks(dayNumber) {
  const blocks = [];
  if (isSchoolDay(dayNumber)) blocks.push(schoolBlockFor(dayNumber));
  const dow = weekdayOf(dayNumber);
  Object.entries(state.registrations.active).forEach(([academyId, reg]) => {
    if (!reg.days.includes(dow)) return;
    const startMin = reg.startMin;
    const endMin = startMin + ACADEMY_LESSON_MIN;
    if (blocks.some((b) => rangesOverlap(b.startMin, b.endMin, startMin, endMin))) return;
    blocks.push({ id: `academy-${academyId}-reg`, kind: "academy", academyId, startMin, endMin });
  });
  return blocks.sort((a, b) => a.startMin - b.startMin);
}

function renderDayHeader() {
  const date = gameDateForDay(state.day);
  document.getElementById("game-date").textContent = formatGameDate(date);
  document.getElementById("day-counter").textContent = `Day ${state.day}`;
}

// place.csv (유형, 이름, 위도, 경도) — 탭 또는 쉼표 구분.
// 유형 B = 버스정류장, S = 지하철역, H = 우리집, P = 장소(할머니댁·회사 등), A = 학원(학원 이름과 같게)
async function loadStations(path) {
  const res = await fetch(`${path}?v=${DATA_VERSION}`);
  const text = (await res.text()).replace(/^\uFEFF/, "");
  const lines = text.split(/\r?\n/).filter((line) => line.trim());
  const delimiter = lines[0].includes("\t") ? "\t" : ",";
  return lines.slice(1).flatMap((line, i) => {
    const [rawType, name, lat, lng, rawAddress] = line.split(delimiter).map((v) => (v ?? "").trim());
    const type = CSV_TYPE_ALIASES[rawType] ?? rawType;
    const pos = { lat: Number(lat), lng: Number(lng) };
    if (!["B", "S", "H", "P", "A", "school", "park"].includes(type) || !name || !Number.isFinite(pos.lat) || !Number.isFinite(pos.lng)) {
      console.warn(`place.csv ${i + 2}번째 줄을 건너뜀: ${line}`);
      return [];
    }
    return [{ id: `${type}-${i + 1}`, type, name, pos, address: rawAddress || null }];
  });
}

// index.html의 ?v= 자산 버전과 맞춰서 올릴 것 — 데이터 파일(JSON/CSV)도 브라우저 캐시에 걸리지 않게 함
const DATA_VERSION = "20261222a";

async function loadJSON(path) {
  const res = await fetch(`${path}?v=${DATA_VERSION}`);
  return res.json();
}

function pad2(n) {
  return String(n).padStart(2, "0");
}

function minutesToClock(min) {
  const m = ((Math.round(min) % 1440) + 1440) % 1440;
  return `${pad2(Math.floor(m / 60))}:${pad2(m % 60)}`;
}

function geocodeAddress(address) {
  return new Promise((resolve, reject) => {
    new kakao.maps.services.Geocoder().addressSearch(address, (result, status) => {
      if (status === kakao.maps.services.Status.OK && result[0]) {
        resolve({ lat: Number(result[0].y), lng: Number(result[0].x) });
      } else {
        reject(new Error(`지오코딩 실패: ${address}`));
      }
    });
  });
}

function keywordSearch(query) {
  return new Promise((resolve, reject) => {
    new kakao.maps.services.Places().keywordSearch(query, (result, status) => {
      if (status === kakao.maps.services.Status.OK && result[0]) {
        resolve({ lat: Number(result[0].y), lng: Number(result[0].x) });
      } else {
        reject(new Error(`장소 검색 실패: ${query}`));
      }
    });
  });
}

// 집 주변 반경 안에서 가장 가까운 장소를 키워드로 찾는다 (핫플레이스용)
function keywordSearchNear(query, center, radius) {
  return new Promise((resolve, reject) => {
    new kakao.maps.services.Places().keywordSearch(
      query,
      (result, status) => {
        if (status === kakao.maps.services.Status.OK && result[0]) {
          resolve({ lat: Number(result[0].y), lng: Number(result[0].x), placeName: result[0].place_name });
        } else {
          reject(new Error(`주변 장소 검색 실패: ${query}`));
        }
      },
      {
        location: new kakao.maps.LatLng(center.lat, center.lng),
        radius,
        sort: kakao.maps.services.SortBy.DISTANCE,
      }
    );
  });
}

async function resolvePlace(address, placeQuery, fallbackPos) {
  if (address) {
    try {
      return await geocodeAddress(address);
    } catch (err) {
      console.warn(err);
    }
  }
  if (placeQuery) {
    try {
      return await keywordSearch(placeQuery);
    } catch (err) {
      console.warn(err);
    }
  }
  return fallbackPos;
}

function nearestStation(pos, list) {
  let best = null;
  for (const s of list) {
    const d = distanceMeters(pos, s.pos);
    if (!best || d < best.dist) best = { ...s, dist: d };
  }
  return best;
}

async function resolveHomePosition(home) {
  if (home.buildingQuery) {
    try {
      return await keywordSearch(home.buildingQuery);
    } catch (err) {
      console.warn(err);
    }
  }
  try {
    return await geocodeAddress(home.address);
  } catch (err) {
    console.warn(err);
    return HOME_FALLBACK;
  }
}

function offsetLatLng(lat, lng, distanceM, bearingDeg) {
  const earthRadiusM = 6371000;
  const bearing = (bearingDeg * Math.PI) / 180;
  const dLat = ((distanceM * Math.cos(bearing)) / earthRadiusM) * (180 / Math.PI);
  const dLng =
    ((distanceM * Math.sin(bearing)) / (earthRadiusM * Math.cos((lat * Math.PI) / 180))) * (180 / Math.PI);
  return { lat: lat + dLat, lng: lng + dLng };
}

function lerp(a, b, t) {
  return a + (b - a) * t;
}

function distanceMeters(a, b) {
  if (!a || !b) return Infinity;
  const metersPerDegLat = 111320;
  const metersPerDegLng = 111320 * Math.cos((a.lat * Math.PI) / 180);
  const dy = (b.lat - a.lat) * metersPerDegLat;
  const dx = (b.lng - a.lng) * metersPerDegLng;
  return Math.hypot(dx, dy);
}

// ── 걷는 캐릭터 스프라이트 (24×32 도트, 코드로 직접 그림 + 외곽선) ──
// 팔다리는 sin 곡선으로 앞뒤로 흔들리고(8프레임), 걸음마다 몸이 살짝 위아래로 들썩인다.
const SPRITE_W = 24;
const SPRITE_H = 35;
const SPRITE_SCALE = 2;
const SPRITE_FRAME_MS = 85;
const WALK_FRAMES = 8;
const SP = {
  outline: "#2a2030",
  hair: "#1f1a1c",
  hairHi: "#463c44",
  skin: "#f7cfae",
  skinD: "#e3a985",
  shirt: "#8fd8b8",
  shirtD: "#5fb893",
  pants: "#2b3a55",
  shoe: "#ff7a52",
  shoeD: "#c9573a",
  bag: "#ff8a5c",
  bagD: "#c95a36",
  glass: "#c8a46a",
  lens: "#fdf6e8",
  eye: "#3a2a24",
  blush: "#f4a3a0",
  mouth: "#c95c5c",
};

function makeSpriteCtx() {
  const c = document.createElement("canvas");
  c.width = SPRITE_W;
  c.height = SPRITE_H;
  const ctx = c.getContext("2d");
  const r = (x, y, w, h, color) => {
    ctx.fillStyle = color;
    ctx.fillRect(Math.round(x), Math.round(y), w, h);
  };
  // 굵기 w의 팔다리 선
  const limb = (x0, y0, x1, y1, w, color) => {
    const steps = Math.max(1, Math.ceil(Math.hypot(x1 - x0, y1 - y0) * 2));
    for (let i = 0; i <= steps; i++) {
      const t = i / steps;
      r(lerp(x0, x1, t) - (w - 1) / 2, lerp(y0, y1, t), w, 1, color);
    }
  };
  // 타원 채우기
  const oval = (cx, cy, rx, ry, color) => {
    for (let y = -ry; y <= ry; y++) {
      const half = Math.round(rx * Math.sqrt(Math.max(0, 1 - (y * y) / (ry * ry + 0.5))));
      r(cx - half, cy + y, half * 2 + 1, 1, color);
    }
  };
  return { c, ctx, r, limb, oval };
}

// 투명 픽셀 중 그림과 맞닿은 곳에 외곽선
function addOutline(c, ctx) {
  const img = ctx.getImageData(0, 0, c.width, c.height);
  const d = img.data;
  const at = (x, y) => (x < 0 || y < 0 || x >= c.width || y >= c.height ? 0 : d[(y * c.width + x) * 4 + 3]);
  const mark = [];
  for (let y = 0; y < c.height; y++) {
    for (let x = 0; x < c.width; x++) {
      if (at(x, y)) continue;
      if (at(x - 1, y) || at(x + 1, y) || at(x, y - 1) || at(x, y + 1)) mark.push([x, y]);
    }
  }
  ctx.fillStyle = SP.outline;
  mark.forEach(([x, y]) => ctx.fillRect(x, y, 1, 1));
}

// 앞모습(아래)·뒷모습(위)
function paintFrontBack(g, swing, bob, back) {
  const { r, limb, oval } = g;
  const y0 = 2 - bob;
  // 팔 — 손이 앞뒤로 오가며 위아래로 보인다
  const lHand = 21 + y0 + swing * 1.6;
  const rHand = 21 + y0 - swing * 1.6;
  const arm = (x, handY) => {
    limb(x, 15 + y0, x, handY, 2, SP.skin);
    limb(x, 15 + y0, x, 16 + y0, 2, SP.shirtD);
  };
  arm(7, lHand);
  arm(16, rHand);
  // 다리 — 드는 발은 올라간다
  const leg = (x, lift) => {
    const footY = 29 - lift;
    limb(x, 24 + y0, x, footY + y0, 2, SP.skin);
    r(x - 1, footY + 1 + y0, 3, 2, SP.shoe);
    r(x - 1, footY + 2 + y0, 3, 1, SP.shoeD);
  };
  leg(9.5, Math.max(0, -swing) * 2.2);
  leg(13.5, Math.max(0, swing) * 2.2);
  // 몸통
  r(8, 14 + y0, 8, 8, SP.shirt);
  r(8, 21 + y0, 8, 1, SP.shirtD);
  if (back) {
    r(8, 15 + y0, 8, 7, SP.bag);
    r(8, 15 + y0, 8, 2, SP.bagD);
    r(10, 18 + y0, 4, 1, SP.bagD);
  } else {
    r(10, 14 + y0, 4, 1, SP.shirtD);
    r(9, 15 + y0, 1, 4, SP.bagD);
    r(14, 15 + y0, 1, 4, SP.bagD);
  }
  r(8, 22 + y0, 8, 3, SP.pants);
  r(11, 24 + y0, 2, 1, SP.outline);
  // 머리
  oval(11.5, 8 + y0, 7, 6, SP.skin);
  r(10, 13 + y0, 4, 1, SP.skinD);
  if (back) {
    oval(11.5, 7 + y0, 8, 6, SP.hair);
    r(9, 12 + y0, 6, 1, SP.hair);
    r(8, 3 + y0, 3, 1, SP.hairHi);
  } else {
    // 머리카락: 위쪽 덮고 앞머리는 들쭉날쭉
    oval(11.5, 4 + y0, 8, 4, SP.hair);
    r(4, 4 + y0, 2, 5, SP.hair);
    r(18, 4 + y0, 2, 5, SP.hair);
    [6, 7, 9, 10, 12, 14, 15, 17].forEach((x, i) => r(x, 6 + y0, 1, i % 2 ? 2 : 1, SP.hair));
    r(8, 2 + y0, 3, 1, SP.hairHi);
    r(13, 1 + y0, 2, 1, SP.hairHi);
    // 동그란 안경 + 웃는 눈
    const lens = (x) => {
      r(x, 8 + y0, 5, 3, SP.lens);
      r(x + 1, 7 + y0, 3, 1, SP.glass);
      r(x + 1, 11 + y0, 3, 1, SP.glass);
      r(x, 8 + y0, 1, 3, SP.glass);
      r(x + 4, 8 + y0, 1, 3, SP.glass);
      r(x + 1, 9 + y0, 1, 1, SP.eye);
      r(x + 2, 8 + y0, 1, 1, SP.eye);
      r(x + 3, 9 + y0, 1, 1, SP.eye);
    };
    lens(6);
    lens(13);
    r(11, 9 + y0, 2, 1, SP.glass);
    r(5, 11 + y0, 2, 1, SP.blush);
    r(17, 11 + y0, 2, 1, SP.blush);
    r(10, 12 + y0, 1, 1, SP.mouth);
    r(11, 13 + y0, 2, 1, SP.mouth);
    r(13, 12 + y0, 1, 1, SP.mouth);
  }
}

// 옆모습 (왼쪽을 보는 기준 — 오른쪽은 좌우 반전)
function paintSide(g, swing, bob) {
  const { r, limb, oval } = g;
  const y0 = 2 - bob;
  const hip = { x: 12, y: 23 + y0 };
  const shoulder = { x: 12, y: 15 + y0 };
  const legAt = (angle) => ({ x: hip.x + Math.sin(angle) * 6, y: hip.y + Math.cos(angle) * 6 });
  const armAt = (angle) => ({ x: shoulder.x + Math.sin(angle) * 6, y: shoulder.y + Math.cos(angle) * 6 });
  const legA = -swing * 0.55; // 음수 = 앞(왼쪽)
  const armA = swing * 0.6;
  const drawLeg = (angle, skin, shoe) => {
    const f = legAt(angle);
    limb(hip.x, hip.y, f.x, f.y, 2, skin);
    r(f.x - 2, f.y + 1, 4, 2, shoe);
  };
  const drawArm = (angle, skin, sleeve) => {
    const h = armAt(angle);
    limb(shoulder.x, shoulder.y, h.x, h.y, 2, skin);
    limb(shoulder.x, shoulder.y, lerp(shoulder.x, h.x, 0.3), lerp(shoulder.y, h.y, 0.3), 2, sleeve);
  };
  // 먼 쪽 팔다리 (어둡게)
  drawArm(-armA, SP.skinD, SP.shirtD);
  drawLeg(-legA, SP.skinD, SP.shoeD);
  // 몸통 + 등 뒤 가방
  r(9, 14 + y0, 6, 8, SP.shirt);
  r(15, 15 + y0, 3, 7, SP.bag);
  r(17, 15 + y0, 1, 7, SP.bagD);
  r(9, 22 + y0, 6, 3, SP.pants);
  // 가까운 쪽 다리
  drawLeg(legA, SP.skin, SP.shoe);
  // 머리
  oval(11, 8 + y0, 6, 6, SP.skin);
  r(4, 9 + y0, 1, 2, SP.skin);
  oval(12, 4 + y0, 7, 4, SP.hair);
  r(13, 4 + y0, 5, 7, SP.hair);
  [5, 7, 8, 10].forEach((x, i) => r(x, 6 + y0, 1, i % 2 ? 1 : 2, SP.hair));
  r(9, 1 + y0, 3, 1, SP.hairHi);
  r(13, 9 + y0, 1, 2, SP.skinD);
  // 안경 + 웃는 눈
  r(5, 8 + y0, 4, 3, SP.lens);
  r(5, 7 + y0, 4, 1, SP.glass);
  r(5, 11 + y0, 4, 1, SP.glass);
  r(4, 8 + y0, 1, 3, SP.glass);
  r(9, 8 + y0, 4, 1, SP.glass);
  r(5, 9 + y0, 1, 1, SP.eye);
  r(6, 8 + y0, 1, 1, SP.eye);
  r(7, 9 + y0, 1, 1, SP.eye);
  r(8, 11 + y0, 2, 1, SP.blush);
  r(5, 12 + y0, 1, 1, SP.mouth);
  r(6, 13 + y0, 2, 1, SP.mouth);
  // 가까운 쪽 팔
  drawArm(armA, SP.skin, SP.shirtD);
}

function renderSpriteFrame(dir, swing, bob) {
  const g = makeSpriteCtx();
  if (dir === "left" || dir === "right") {
    paintSide(g, swing, bob);
    if (dir === "right") {
      const flipped = makeSpriteCtx();
      flipped.ctx.translate(SPRITE_W, 0);
      flipped.ctx.scale(-1, 1);
      flipped.ctx.drawImage(g.c, 0, 0);
      flipped.ctx.setTransform(1, 0, 0, 1, 0, 0);
      addOutline(flipped.c, flipped.ctx);
      return flipped.c;
    }
  } else {
    paintFrontBack(g, swing, bob, dir === "up");
  }
  addOutline(g.c, g.ctx);
  return g.c;
}

// 방향별 걷기 8프레임 + 서 있는 자세를 미리 그려 둔다
function buildSpriteCache() {
  const cache = {};
  ["down", "up", "left", "right"].forEach((dir) => {
    const frames = [];
    for (let i = 0; i < WALK_FRAMES; i++) {
      const swing = Math.sin((i / WALK_FRAMES) * Math.PI * 2);
      const bob = Math.abs(swing) < 0.75 ? 1 : 0; // 다리가 모일 때 살짝 올라간다
      frames.push(renderSpriteFrame(dir, swing, bob));
    }
    cache[dir] = { walk: frames, idle: renderSpriteFrame(dir, 0, 0) };
  });
  return cache;
}

function drawSprite(canvas, dir, frame) {
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, SPRITE_W, SPRITE_H);
  state.sprite.cache ??= buildSpriteCache();
  const set = state.sprite.cache[dir];
  ctx.drawImage(frame == null ? set.idle : set.walk[frame % WALK_FRAMES], 0, 0);
}

function setSpriteFacing(dir, moving) {
  state.sprite.dir = dir;
  if (moving) state.sprite.movingAt = performance.now();
}

function setSpriteRide(emoji) {
  state.sprite.riding = emoji;
  if (state.sprite.bubble) {
    state.sprite.bubble.textContent = emoji ?? "";
    state.sprite.bubble.hidden = !emoji;
  }
}

function startSpriteTicker() {
  let step = 0;
  setInterval(() => {
    const sp = state.sprite;
    if (!sp.canvas) return;
    const moving = !sp.riding && performance.now() - sp.movingAt < SPRITE_FRAME_MS * 2;
    // 사진 캐릭터: 걷는 중이면 통통 튀는 애니메이션, 왼쪽으로 가면 좌우 뒤집기
    if (sp.el) {
      sp.el.classList.toggle("walking", moving);
      if (sp.dir === "left") sp.el.classList.add("face-left");
      else if (sp.dir === "right") sp.el.classList.remove("face-left");
    }
    const frame = moving ? step++ % WALK_FRAMES : null;
    if (!moving) step = 0;
    if (frame !== sp.frame || sp.dir !== sp.drawnDir) {
      drawSprite(sp.canvas, sp.dir, frame);
      sp.frame = frame;
      sp.drawnDir = sp.dir;
    }
  }, SPRITE_FRAME_MS);
}

function createCharacterOverlay(map, position) {
  const el = document.createElement("div");
  el.className = "char-sprite";
  const canvas = document.createElement("canvas");
  canvas.width = SPRITE_W;
  canvas.height = SPRITE_H;
  canvas.style.width = `${SPRITE_W * SPRITE_SCALE}px`;
  canvas.style.height = `${SPRITE_H * SPRITE_SCALE}px`;
  canvas.setAttribute("aria-label", "이로이");
  const bubble = document.createElement("span");
  bubble.className = "ride-bubble";
  bubble.hidden = true;
  el.appendChild(bubble);
  el.appendChild(canvas);
  // 옷장에서 입힌 코디(또는 기본 차림) 사진을 작게 보여주는 자리 — 사진이 있으면 도트 캐릭터 대신 이걸 쓴다
  const photoWrap = document.createElement("div");
  photoWrap.className = "char-photo-wrap";
  const photo = document.createElement("img");
  photo.className = "char-photo";
  photo.alt = "이로이";
  photo.draggable = false;
  photoWrap.appendChild(photo);
  el.appendChild(photoWrap);
  state.sprite.el = el;
  state.sprite.photo = photo;
  state.sprite.canvas = canvas;
  state.sprite.bubble = bubble;
  drawSprite(canvas, state.sprite.dir, null);
  startSpriteTicker();
  if (typeof refreshMapAvatar === "function") refreshMapAvatar();
  return new kakao.maps.CustomOverlay({
    map,
    position: new kakao.maps.LatLng(position.lat, position.lng),
    yAnchor: 1,
    content: el,
  });
}

// 정류장/역 아이콘: 동그라미 안에 유형 알파벳(B 버스, S 지하철) + 옆에 이름 레이블
// 지도 아이콘: 동그라미 안 글자(B 버스 · S 지하철 · 집 · 금 학교 · A 학원 · P 장소) + 이름 레이블
const MARKER_KIND = { B: "버스정류장", S: "지하철역", H: "우리집", P: "장소", A: "학원", school: "학교", park: "공원" };
// 집·학교·학원은 네모 아이콘 안에 짧은 이름을 바로 쓴다 — 학원은 개수가 많아질 수 있어 구체적인 이름 대신 "학원"으로 통일(지도 라벨 겹침 방지)
const MARKER_SQUARE = { H: "우리집", school: "금북초", A: "학원" };
// 동그라미 배지에 유형 글자 그대로 쓰기 애매한 것만 별도 지정 (나머지는 type 그대로: B/S/P)
const MARKER_BADGE = { park: "공" };

// 지도 아이콘을 기억해 두었다가, 다음 일정의 목적지 아이콘을 파랗게 깜빡이게 한다
function registerMapMarker(el, position, type, name) {
  state.mapMarkers ??= [];
  state.mapMarkers.push({ el, pos: { lat: position.lat, lng: position.lng }, type, name });
}

function createStationOverlay(map, position, type, name, address) {
  const el = document.createElement("div");
  el.className = `bus-stop-marker station-${type}`;
  const kindName = `${MARKER_KIND[type] ?? ""} — ${name}`;
  el.title = address ? `${kindName}\n${address}` : kindName;
  el.innerHTML = MARKER_SQUARE[type]
    ? `<span class="square-badge">${MARKER_SQUARE[type]}</span>${type === "A" ? `<span class="bus-label square-label">${name}</span>` : ""}`
    : `<span class="bus-badge">${MARKER_BADGE[type] ?? type}</span><span class="bus-label">${name}</span>`;
  registerMapMarker(el, position, type, name);
  return new kakao.maps.CustomOverlay({
    map,
    position: new kakao.maps.LatLng(position.lat, position.lng),
    content: el,
  });
}

function createHotplaceOverlay(map, position, place) {
  const el = document.createElement("div");
  el.className = "bus-stop-marker station-P";
  el.title = place.realName ? `${place.name} — ${place.realName}` : place.name;
  el.innerHTML = `<span class="bus-badge">P</span><span class="bus-label">${place.icon} ${place.name}</span>`;
  registerMapMarker(el, position, "P", place.name);
  return new kakao.maps.CustomOverlay({
    map,
    position: new kakao.maps.LatLng(position.lat, position.lng),
    content: el,
  });
}

function animate(durationMs, onFrame) {
  return new Promise((resolve) => {
    const startedAt = performance.now();
    function tick(now) {
      const t = Math.min(1, (now - startedAt) / durationMs);
      onFrame(t);
      if (t < 1) requestAnimationFrame(tick);
      else resolve();
    }
    requestAnimationFrame(tick);
  });
}

function showDpad(visible) {
  document.getElementById("dpad").hidden = !visible;
  document.getElementById("phone-btn").hidden = !visible;
  if (!visible) {
    keys.up = keys.down = keys.left = keys.right = false;
  }
}

function nearbyStationId(list) {
  const nearest = nearestStation(state.charPos, list);
  return nearest && nearest.dist <= ARRIVAL_RADIUS_M ? nearest.id : null;
}

function walkTo(target, startClock, label, { allowEarlyHome = false, roam = false } = {}) {
  if (typeof hideScene === "function") hideScene();
  return new Promise((resolve, reject) => {
    let clock = startClock;
    let last = performance.now();
    let paused = false;
    let walkedMinAcc = 0;
    let hasLeftHome = !(allowEarlyHome || roam) || distanceMeters(state.charPos, state.positions.home) > ARRIVAL_RADIUS_M;
    const suppressed = {
      bus: nearbyStationId(state.stations.bus),
      subway: nearbyStationId(state.stations.subway),
      hotplace: nearbyStationId(state.hotplaces),
      park: nearbyStationId(state.parks),
      library: nearbyStationId(state.libraries ?? []),
    };

    function pause() {
      paused = true;
      state.walkModeActive = false;
      showDpad(false);
    }

    function resume() {
      paused = false;
      state.walkModeActive = true;
      showDpad(true);
      last = performance.now();
      requestAnimationFrame(frame);
    }

    function finish() {
      state.walkModeActive = false;
      state.requestPhone = null;
      showDpad(false);
    }

    // 잠깐 멈추고 (창을 띄우고) 걸린 게임 시간(분)만큼 시계를 진행한 뒤 다시 걷기
    function pauseFor(task) {
      pause();
      Promise.resolve(task()).then((minutes) => {
        clock += minutes ?? 0;
        renderStats(state.character);
        resume();
      });
    }

    state.requestPhone = () => {
      if (paused || !state.walkModeActive) return;
      pauseFor(() => openPhone(clock));
    };

    function boardAt(kind, currentStation) {
      pause();
      const stations = kind === "bus" ? state.stations.bus : state.stations.subway;
      const modeLabel = kind === "bus" ? "버스" : "지하철";
      const fare = kind === "bus" ? BUS_FARE : SUBWAY_FARE;

      chooseRideDestination(kind, currentStation, stations).then((dest) => {
        if (!dest) {
          suppressed[kind] = currentStation.id;
          resume();
          return;
        }

        state.character.wallet -= fare;
        renderStats(state.character);
        logLine(`${modeLabel} 요금 ${fare}원 지불 (잔액 ${state.character.wallet}원)`);
        diary(`${currentStation.name}에서 ${modeLabel}를 타고 ${josa(dest.name, "까지/까지")} 갔다.`);

        rideTransit(dest.pos, clock, `${modeLabel}로 ${dest.name}까지 이동`).then((endClock) => {
          clock = endClock;
          logLine(`${minutesToClock(clock)} ${dest.name} 도착`);
          suppressed[kind] = dest.id;
          suppressed.hotplace = nearbyStationId(state.hotplaces);
          resume();
        });
      });
    }

    function frame(now) {
      if (paused) return;

      const dt = Math.min(0.1, (now - last) / 1000);
      last = now;

      const dir = { x: 0, y: 0 };
      if (keys.up) dir.y += 1;
      if (keys.down) dir.y -= 1;
      if (keys.left) dir.x -= 1;
      if (keys.right) dir.x += 1;
      const mag = Math.hypot(dir.x, dir.y);

      if (mag > 0) {
        // 대각선이면 좌우를 우선해서 바라본다
        const facing = dir.x !== 0 ? (dir.x > 0 ? "right" : "left") : dir.y > 0 ? "up" : "down";
        setSpriteFacing(facing, true);
        const nx = dir.x / mag;
        const ny = dir.y / mag;
        const metersPerDegLat = 111320;
        const metersPerDegLng = 111320 * Math.cos((state.charPos.lat * Math.PI) / 180);
        const moveM = MOVE_SPEED_MPS * dt;
        state.charPos = {
          lat: state.charPos.lat + (ny * moveM) / metersPerDegLat,
          lng: state.charPos.lng + (nx * moveM) / metersPerDegLng,
        };
        state.charOverlay.setPosition(new kakao.maps.LatLng(state.charPos.lat, state.charPos.lng));
        state.map.setCenter(new kakao.maps.LatLng(state.charPos.lat, state.charPos.lng));
        clock += dt * GAME_MIN_PER_REAL_SEC;
        walkedMinAcc += dt * GAME_MIN_PER_REAL_SEC;
      }

      const dist = distanceMeters(state.charPos, target);
      setStatus(`${minutesToClock(clock)} · ${label} (남은 거리 약 ${Math.round(dist)}m)`);

      // 자유롭게 놀러 나간 경우엔 집을 한 번 벗어났다가 돌아와야 끝난다
      if (roam && !hasLeftHome && distanceMeters(state.charPos, state.positions.home) > ARRIVAL_RADIUS_M) hasLeftHome = true;
      if (dist <= ARRIVAL_RADIUS_M && (!roam || hasLeftHome)) {
        finish();
        resolve(clock);
        return;
      }

      if (allowEarlyHome) {
        const homeDist = distanceMeters(state.charPos, state.positions.home);
        if (!hasLeftHome && homeDist > ARRIVAL_RADIUS_M) hasLeftHome = true;
        if (hasLeftHome && homeDist <= ARRIVAL_RADIUS_M) {
          pause();
          confirmGoHomeEarly().then((yes) => {
            if (yes) {
              finish();
              reject(new DayCancelledEarly(clock));
              return;
            }
            hasLeftHome = false;
            resume();
          });
          return;
        }
      }

      const nearBus = nearestStation(state.charPos, state.stations.bus);
      if (nearBus && nearBus.dist <= ARRIVAL_RADIUS_M && nearBus.id !== suppressed.bus) {
        logLine(`${minutesToClock(clock)} ${nearBus.name} 도착`);
        boardAt("bus", nearBus);
        return;
      }
      if (!nearBus || nearBus.dist > DEPART_RADIUS_M) suppressed.bus = null;

      const nearSubway = nearestStation(state.charPos, state.stations.subway);
      if (nearSubway && nearSubway.dist <= ARRIVAL_RADIUS_M && nearSubway.id !== suppressed.subway) {
        logLine(`${minutesToClock(clock)} ${nearSubway.name} 도착`);
        boardAt("subway", nearSubway);
        return;
      }
      if (!nearSubway || nearSubway.dist > DEPART_RADIUS_M) suppressed.subway = null;

      // 추억의 장소 근처를 잠시 서성이면 (하루 1번)
      for (const pe of state.placeEvents) {
        if (pe.doneToday || !pe.pos) continue;
        if (distanceMeters(state.charPos, pe.pos) <= pe.radiusM) {
          pe.dwell += dt;
          if (pe.dwell >= pe.dwellSec) {
            pe.doneToday = true;
            pauseFor(() => runPlaceMemory(pe, clock));
            return;
          }
        } else {
          pe.dwell = 0;
        }
      }

      const nearHot = nearestStation(state.charPos, state.hotplaces);
      if (nearHot && nearHot.dist <= ARRIVAL_RADIUS_M && nearHot.id !== suppressed.hotplace) {
        suppressed.hotplace = nearHot.id;
        logLine(`${minutesToClock(clock)} ${nearHot.icon} ${nearHot.name} 앞을 지나간다`);
        pauseFor(() => visitHotplace(nearHot, clock));
        return;
      }
      if (!nearHot || nearHot.dist > DEPART_RADIUS_M) suppressed.hotplace = null;

      const nearPark = nearestStation(state.charPos, state.parks);
      if (nearPark && nearPark.dist <= ARRIVAL_RADIUS_M && nearPark.id !== suppressed.park) {
        suppressed.park = nearPark.id;
        logLine(`${minutesToClock(clock)} ${nearPark.icon} ${nearPark.name} 안으로 들어갔다`);
        if (state.friendMeetup && state.friendMeetup.parkId === nearPark.id) {
          pauseFor(() => meetFriendAtPark(nearPark, state.friendMeetup, clock));
        } else {
          pauseFor(() => visitPark(nearPark, clock));
        }
        return;
      }
      if (!nearPark || nearPark.dist > DEPART_RADIUS_M) suppressed.park = null;

      const nearLib = nearestStation(state.charPos, state.libraries ?? []);
      if (nearLib && nearLib.dist <= ARRIVAL_RADIUS_M && nearLib.id !== suppressed.library) {
        suppressed.library = nearLib.id;
        logLine(`${minutesToClock(clock)} ${nearLib.icon} ${nearLib.name} 앞에 도착했다`);
        pauseFor(() => visitLibrary(nearLib, clock));
        return;
      }
      if (!nearLib || nearLib.dist > DEPART_RADIUS_M) suppressed.library = null;

      // 돌발사건: 실제로 걸은 게임 1분마다 한 번씩 판정
      while (walkedMinAcc >= 1) {
        walkedMinAcc -= 1;
        if (shouldTriggerEvent(clock)) {
          walkedMinAcc = 0;
          state.eventsToday += 1;
          state.lastEventClock = clock;
          pauseFor(() => runRandomEvent(clock));
          return;
        }
      }

      requestAnimationFrame(frame);
    }
    state.walkModeActive = true;
    showDpad(true);
    requestAnimationFrame(frame);
  });
}

function shouldTriggerEvent(clock) {
  if (state.events.length === 0) return false;
  if (state.eventsToday >= MAX_EVENTS_PER_DAY) return false;
  if (clock - state.lastEventClock < EVENT_COOLDOWN_MIN) return false;
  return Math.random() < EVENT_CHANCE_PER_MIN;
}

function pickWeighted(list) {
  const total = list.reduce((sum, e) => sum + (e.weight ?? 1), 0);
  let r = Math.random() * total;
  for (const e of list) {
    r -= e.weight ?? 1;
    if (r <= 0) return e;
  }
  return list[list.length - 1];
}

function pickRandom(list) {
  return list[Math.floor(Math.random() * list.length)];
}

function fillTemplate(text, vars) {
  return String(text ?? "").replace(/\{(\w+)\}/g, (_, k) => (vars[k] ?? `{${k}}`));
}

// 이펙트 값에 "{amount}" 같은 템플릿이 들어 있으면 숫자로 치환
function resolveEffect(effect, vars) {
  const out = {};
  Object.entries(effect ?? {}).forEach(([k, v]) => {
    out[k] = typeof v === "string" ? Number(fillTemplate(v, vars)) : v;
  });
  return out;
}

function nonZeroEffect(effect) {
  return Object.fromEntries(Object.entries(effect).filter(([, v]) => v !== 0));
}

// locationBoost: {placeName, radiusM, multiplier} — 그 장소 근처에 있으면 이 이벤트가 뽑힐 확률이 올라간다
function effectiveEventWeight(e) {
  const base = e.weight ?? 1;
  if (!e.locationBoost) return base;
  const pos = resolveNamedPlace(e.locationBoost.placeName);
  if (!pos || distanceMeters(state.charPos, pos) > e.locationBoost.radiusM) return base;
  return base * (e.locationBoost.multiplier ?? 1);
}

async function runEventObject(event, clock) {
  if (!event) return 0;
  const vars = {};
  if (event.amounts) vars.amount = pickRandom(event.amounts);
  if (event.variants) Object.assign(vars, pickRandom(event.variants));

  logLine(`${minutesToClock(clock)} ${event.title}`);

  const options = event.choices.map((choice) => ({
    label: choice.label,
    value: choice,
  }));
  const isFriendEvent = state.outdoors && (event.id === "friend_meet" || event.id === "poor_friend");
  if (isFriendEvent) window.set3DBgmMode?.("funny");
  try {
    const choice = await presentChoice("event-panel", event.title, options, {
      body: fillTemplate(event.text, vars),
      tone: "event",
      speaker: event.speaker ?? "iroi",
    });

    if (event.id === "stranger") {
      state.recentStranger = {
        pos: state.charPos ? { ...state.charPos } : null,
        pos3d: state.outdoors ? window.get3DCharacterPos?.() ?? null : null,
        called: new Set(),
      };
    }

    let result = choice.result;
    // "🏃 도망간다"(낯선 사람): 3D 거리에서는 패널을 닫고 진짜로 10초 추격을 돌려 잡혔는지/경찰에게 구조됐는지 본다.
    // 추격 동안은 3D 세계가 멈추면 안 되니 worldBusy를 잠깐 내린다. 3D 낯선 사람이 없으면(지도 산책 등) 반반.
    if (choice.chase) {
      let outcome = null;
      if (state.outdoors && window.start3DStrangerChase) {
        const wasBusy = state.worldBusy;
        state.worldBusy = false;
        try { outcome = await window.start3DStrangerChase(); } finally { state.worldBusy = wasBusy; }
      }
      if (!outcome) outcome = Math.random() < 0.5 ? "caught" : "escaped";
      if (event.id === "stranger" && state.recentStranger && state.outdoors) {
        state.recentStranger.pos3d = window.get3DCharacterPos?.() ?? state.recentStranger.pos3d;
      }
      if (outcome === "police") {
        await presentChoice("event-panel", "👮 경찰 아저씨!", [{ label: "▶", value: true }], {
          body: `"경찰아저씨! 이상한 사람이 쫓아와요 도와주세요!"`,
          tone: "danger",
          speaker: "iroi",
        });
        await presentChoice("event-panel", "👮 경찰 아저씨", [{ label: "▶", value: true }], {
          body: `"그래? 많이 놀랐겠구나 아저씨가 도와줄게 이제 안전할거야."`,
          tone: "event",
          speaker: "police_man",
        });
        await presentChoice("event-panel", "🕴️ 수상한 어른", [{ label: "▶", value: true }], {
          body: `"에잇... 도망쳐야겠다."`,
          tone: "event",
          speaker: "stranger",
        });
        result = {
          text: "경찰 아저씨가 도와주셔서 다행히 안전하게 도망칠 수 있었다.",
          effect: { selfEsteem: 3, stress: 5 },
          minutes: 5,
        };
      } else {
        result = outcome === "caught" ? choice.chase.caught : choice.chase.escaped;
      }
    }
    if (choice.check) {
      const stat = state.character.stats[choice.check.stat] ?? 0;
      const chance = Math.min(0.9, Math.max(0.1, stat / (choice.check.threshold * 2)));
      result = Math.random() < chance ? choice.success : choice.fail;
    }

    const effect = nonZeroEffect(resolveEffect(result.effect, vars));
    const applied = applyEffect(effect);
    window.onEventResolved?.(event, result); // 배지: 낯선 사람 피하기·착한 일(collection.js)
    renderStats(state.character);
    const effectNote = Object.keys(applied).length ? ` (${appliedText(applied)})` : "";
    const what = event.title.replace(/^[^가-힣]+/u, "").trim();
    const how = fillTemplate(result.text, vars).replace(/^[^가-힣"0-9A-Za-z]+/u, "").trim();
    diary(`${/[.!?…]$/.test(what) ? what : `${what}.`} ${how}`);
    logLine(`${choice.label.replace(/^[^\s가-힣A-Za-z0-9"]+\s/, "")} → ${fillTemplate(result.text, vars)}${effectNote}`);
    await presentChoice("event-panel", result.crisis ? "⚠️ 위기 발생" : "결과", [{ label: "계속 걷기", value: true }], {
      body: `${fillTemplate(result.text, vars)}${effectNote}`,
      tone: result.crisis ? "danger" : "event",
      speaker: result.speaker ?? event.resultSpeaker ?? "iroi",
    });
    if (event.id === "stranger") window.finish3DStrangerEncounter?.(); // 3D 낯선 사람은 이제 떠난다
    return result.minutes ?? 0;
  } finally {
    if (isFriendEvent) window.set3DBgmMode?.("ost");
  }
}

async function runEventById(eventId, clock) {
  const event = state.events?.find((e) => e.id === eventId);
  if (!event) return 0;
  return runEventObject(event, clock);
}

async function runRandomEvent(clock) {
  const weighted = state.events.map((e) => ({ ...e, weight: effectiveEventWeight(e) }));
  const event = pickWeighted(weighted);
  return runEventObject(event, clock);
}

const INTRO_SHOW_MS = 2500;
const INTRO_FADE_MS = 500;

// 매장/장소 전용 인트로 이미지(img/characters/intro_{id}.*)가 있으면 지도 중앙에 잠깐 띄웠다가 사라진다.
// 없으면(파일을 아직 안 넣었으면) 조용히 아무 일도 안 하고 바로 다음 대화로 넘어간다.
async function maybeShowIntro(id) {
  if (!id || typeof resolveCustomPortrait !== "function") return;
  const url = await resolveCustomPortrait(`intro_${id}`);
  if (!url) return;
  const panel = document.getElementById("intro-panel");
  if (!panel) return;
  panel.innerHTML = `<img src="${url}" alt="">`;
  panel.classList.remove("fade-out");
  panel.hidden = false;
  await new Promise((r) => setTimeout(r, INTRO_SHOW_MS));
  panel.classList.add("fade-out");
  await new Promise((r) => setTimeout(r, INTRO_FADE_MS));
  panel.hidden = true;
  panel.innerHTML = "";
  panel.classList.remove("fade-out");
}

// 여행 날짜별 이미지(img/characters/travel_{id}.*, travel_{id}_2.*, travel_{id}_3.* ...) — 5초간 띄운다(없으면 생략)
const TRAVEL_IMAGE_MS = 5000;
const TRAVEL_IMAGE_MAX_VARIANTS = 8;

// 한 여행지에 올려 둔 이미지를 전부 찾는다 — travel_{id}(기본) + travel_{id}_2, _3 ... 순서로, 있는 것만 모은다
async function resolveTravelImageUrls(id) {
  if (!id || typeof resolveCustomPortrait !== "function") return [];
  const candidates = [id, ...Array.from({ length: TRAVEL_IMAGE_MAX_VARIANTS - 1 }, (_, i) => `${id}_${i + 1}`)];
  const urls = await Promise.all(candidates.map((c) => resolveCustomPortrait(`travel_${c}`)));
  return urls.filter(Boolean);
}

async function showTravelImageUrl(url) {
  if (!url) return;
  const panel = document.getElementById("intro-panel");
  if (!panel) return;
  panel.innerHTML = `<img src="${url}" alt="">`;
  panel.classList.remove("fade-out");
  panel.hidden = false;
  await new Promise((r) => setTimeout(r, TRAVEL_IMAGE_MS));
  panel.classList.add("fade-out");
  await new Promise((r) => setTimeout(r, INTRO_FADE_MS));
  panel.hidden = true;
  panel.innerHTML = "";
  panel.classList.remove("fade-out");
}

async function visitHotplace(place, clock) {
  await maybeShowIntro(place.id);
  const options = [{ label: "그냥 지나가기", value: null }];
  place.menu.forEach((item) => {
    const priceText = item.price > 0 ? `${item.price}원` : "무료";
    options.push({
      label: `${item.icon} ${item.name} · ${priceText} · ${item.minutes}분`,
      value: item,
      disabled: state.character.wallet < item.price,
      hint: signedEffectText(item.effect),
    });
  });
  const item = await presentChoice("event-panel", `${place.icon} ${place.name}`, options, {
    body: `${place.greeting ?? "무엇을 할까?"}\n(지금 ${minutesToClock(clock)} · 용돈 ${state.character.wallet}원)`,
    tone: "hot",
    speaker: place.speaker ?? "iroi",
  });
  if (!item) {
    if (place.declineLine) {
      await presentChoice("event-panel", `${place.icon} ${place.name}`, [{ label: "▶ 계속 걷기", value: true }], {
        body: fillTemplate(place.declineLine, { doing: state.walkPurpose ?? "가야 할 데가 있어서 바빠야" }),
        speaker: "iroi",
      });
    }
    return 0;
  }
  if (place.acceptLine) {
    await presentChoice("event-panel", `${place.icon} ${place.name}`, [{ label: "▶", value: true }], {
      body: place.acceptLine,
      speaker: "iroi",
    });
  }
  state.character.wallet -= item.price;
  const applied = applyEffect(item.effect);
  renderStats(state.character);
  logLine(`${place.name}에서 ${item.name}${item.price ? ` (${item.price}원)` : ""} — ${appliedText(applied)}`);
  if (item.reaction) {
    await presentChoice("event-panel", `${item.icon} ${item.name}`, [{ label: "▶ 계속 걷기", value: true }], {
      body: `${item.reaction}\n(${appliedText(applied)})`,
      tone: "hot",
      speaker: "iroi",
    });
  }
  diary(
    item.price > 0
      ? `가는 길에 ${josa(place.name.split(" / ")[0], "에/에")} 들러서 ${josa(item.name, "을/를")} 샀다.`
      : `가는 길에 ${josa(place.name.split(" / ")[0], "에서/에서")} ${josa(item.name, "을/를")} 했다. 정말 신났다!`
  );
  return item.minutes;
}

// 공원에 들어가면 친구를 만나는 이벤트 — 매번 놀자는 친구 중 하나를 랜덤으로 뽑는다(weight로 빈도 조절)
// ── 도서관(2026-11-13 추가) — 일정 등록 없이, 운영시간에 들어가면 1시간씩 책을 읽는다 ──
const LIBRARY_OPEN_MIN = 9 * 60;
const LIBRARY_CLOSE_MIN = 18 * 60;
const LIBRARY_HOUR_MIN = 60;
const LIBRARY_HOUR_EFFECT = { language: 1, focus: 1, perception: 1, staminaNow: -3, stress: -2 };
const LIBRARY_PRAISE_CHANCE = 0.5;
const LIBRARY_PRAISE_EFFECT = { selfEsteem: 2, diligence: 1, logic: 1 };
const LIBRARY_BOOKS = [
  "Why? 인체",
  "Why? 곤충",
  "마법천자문",
  "그리스 로마 신화",
  "수학도둑",
  "어린이 과학동아",
  "전천당",
  "샬롯의 거미줄",
  "나무 집",
  "한국사 만화",
  "세계 지도 백과",
  "꼬마 니콜라",
];

async function visitLibrary(lib, clock) {
  if (clock < LIBRARY_OPEN_MIN || clock + LIBRARY_HOUR_MIN > LIBRARY_CLOSE_MIN) {
    await presentChoice("event-panel", `${lib.icon} ${lib.name}`, [{ label: "▶ 계속 걷기", value: true }], {
      body: `도서관 문이 닫혀 있다… (운영 ${minutesToClock(LIBRARY_OPEN_MIN)}~${minutesToClock(LIBRARY_CLOSE_MIN)})`,
      speaker: "iroi",
    });
    return 0;
  }
  const enter = await presentChoice(
    "event-panel",
    `${lib.icon} ${lib.name}`,
    [
      { label: "📖 들어가서 책 읽을래요", value: true, hint: "1시간씩 읽고, 더 볼지 고를 수 있어요" },
      { label: "다음에 올게요", value: false },
    ],
    { body: "\"어서 오렴~ 읽고 싶은 책 골라서 조용히 읽고 가렴.\"", speaker: "library_teacher" }
  );
  if (!enter) return 0;
  await maybeShowIntro("library");

  let t = clock;
  let hours = 0;
  const books = [];
  for (;;) {
    const book = pickRandom(LIBRARY_BOOKS.filter((b) => !books.includes(b))) ?? pickRandom(LIBRARY_BOOKS);
    books.push(book);
    const end = t + LIBRARY_HOUR_MIN;
    await waitUntil(t, end, `📚 도서관에서 『${book}』 읽는 중`, WAIT_PHASE_MS, { id: "reading" });
    t = end;
    hours += 1;
    const applied = applyEffect(LIBRARY_HOUR_EFFECT);
    renderStats(state.character);
    logLine(`${minutesToClock(t)} 도서관에서 『${book}』${josa(book, "을/를").slice(book.length)} 읽었다 (${appliedText(applied)})`);
    const canMore = t + LIBRARY_HOUR_MIN <= LIBRARY_CLOSE_MIN;
    const more = await presentChoice(
      "event-panel",
      `${lib.icon} ${lib.name}`,
      [
        { label: "📖 한 시간 더 읽기", value: true, disabled: !canMore, hint: canMore ? "" : "곧 문 닫을 시간이에요" },
        { label: "🚪 그만 보고 나가기", value: false },
      ],
      { body: `${minutesToClock(t)} · 『${book}』 다 읽었다! 재밌다~\n(${appliedText(applied)})`, speaker: "iroi" }
    );
    if (!more) break;
  }
  state.libraryHoursToday = (state.libraryHoursToday ?? 0) + hours;
  diary(`도서관에 가서 ${hours}시간 동안 책을 읽었다. ${books.map((b) => `『${b}』`).join(", ")}${josa(books[books.length - 1], "을/를").slice(books[books.length - 1].length)} 읽었다.`);
  await presentChoice("event-panel", `${lib.icon} ${lib.name}`, [{ label: "▶ 계속 걷기", value: true }], {
    body: "\"또 오렴~ 조심히 가!\"",
    speaker: "library_teacher",
  });
  return t - clock;
}

// 도서관에 다녀온 날, 집에 있을 때 엄마나 아빠가 스스로 공부하고 왔다며 칭찬할 수도 있다(하루 1번 판정)
async function libraryPraise() {
  const parent = Math.random() < 0.5 ? "mom" : "dad";
  const applied = applyEffect(LIBRARY_PRAISE_EFFECT);
  renderStats(state.character);
  const who = parent === "mom" ? "엄마" : "아빠";
  logLine(`🌟 도서관에서 스스로 공부하고 온 걸 ${who}가 칭찬해 주셨다 (${appliedText(applied)})`);
  diary(`도서관에 다녀왔다고 했더니 ${who}가 스스로 공부하고 왔다고 칭찬해 주셨다.`);
  const line =
    parent === "mom"
      ? "로이 오늘 도서관 다녀왔다며? 누가 시키지도 않았는데 스스로 공부하고 오다니, 정말 대견하다~"
      : "우리 로이가 혼자 도서관에 가서 책을 읽고 왔다고? 아빠가 다 뿌듯하네! 최고야!";
  await presentChoice("event-panel", "🌟 칭찬", [{ label: "헤헤, 또 갈 거예요!", value: true }], {
    body: `"${line}"\n(${appliedText(applied)})`,
    tone: "event",
    speaker: parent,
  });
}

async function visitPark(park, clock) {
  const base = pickWeighted(state.parkFriends);
  // 놀이 종류(술래잡기·그네…)는 park_friends.json 그대로 쓰되, 누구를 만나는지는 실제 동네 친구
  // 중에서 고른다 — 친할수록 자주 만나고, 그 친구 성향만큼 능력치가 더 붙는다.
  const who = pickFriend();
  const variant = who
    ? {
        ...base,
        friendName: who.name,
        icon: who.icon ?? base.icon,
        speaker: `friend_${who.id}`,
        greeting: Math.random() < 0.45 ? friendGreeting(who) : base.greeting,
        effect: { ...(base.effect ?? {}), ...mergeStatDelta(base.effect, who.boost, who.risk) },
      }
    : base;
  const accepted = await presentChoice(
    "event-panel",
    `${variant.icon ?? "🧒"} ${park.name}`,
    [
      {
        label: variant.acceptLabel ?? "같이 논다",
        value: true,
        disabled: variant.cost ? state.character.wallet < variant.cost : false,
        hint: signedEffectText(variant.cost ? { wallet: -variant.cost, ...variant.effect } : variant.effect ?? {}),
      },
      { label: variant.declineLabel ?? "다음에 놀자", value: false },
    ],
    { body: `"${variant.greeting}"`, tone: "event", speaker: variant.speaker ?? "friend_1" }
  );
  if (!accepted) {
    logLine(`${park.name}에서 ${variant.friendName ?? "친구"}를 만났지만 다음에 놀기로 했다`);
    await presentChoice("event-panel", `${variant.icon ?? "🧒"} ${park.name}`, [{ label: "▶ 계속 걷기", value: true }], {
      body: `"${variant.declineLine ?? "그래~ 다음에 꼭 같이 놀자!"}"`,
      speaker: variant.speaker ?? "friend_1",
    });
    return 0;
  }
  if (variant.acceptLine) {
    await presentChoice("event-panel", `${variant.icon ?? "🧒"} ${park.name}`, [{ label: "▶", value: true }], {
      body: `"${variant.acceptLine}"`,
      speaker: variant.speaker ?? "friend_1",
    });
  }
  const end = clock + (variant.minutes ?? 20);
  // 3D 거리에서는 친구가 로이 옆에 나타나 둘이 무작위 춤을 같이 춘다(친구와 공원에 놀러 갔을 때처럼)
  await withParkFriendDance3D(who?.gender, () =>
    waitUntil(clock, end, `${park.name}에서 ${variant.friendName ?? "친구"}랑 노는 중`, WAIT_PHASE_MS, { id: "play" })
  );
  if (variant.cost) state.character.wallet = Math.max(0, state.character.wallet - variant.cost);
  const applied = applyEffect(variant.effect ?? {});
  if (who) addFriendAffinity(who.id, 6 + Math.floor(Math.random() * 5)); // 같이 놀면 친해진다
  renderStats(state.character);
  logLine(`${park.name}에서 ${variant.friendName ?? "친구"}랑 놀았다${variant.cost ? ` (용돈 -${variant.cost}원)` : ""} — ${appliedText(applied)}`);
  diary(`${park.name}에서 친구를 만나서 같이 놀았다. ${variant.reaction ?? ""}`);
  await presentChoice("event-panel", `${variant.icon ?? "🧒"} ${park.name}`, [{ label: "▶ 계속 걷기", value: true }], {
    body: `"${variant.reaction ?? "진짜 재밌었다!"}"\n(${appliedText(applied)})`,
    speaker: "iroi",
  });
  return variant.minutes ?? 20;
}

// ── 친구에게 전화해서 공원에서 만나기로 약속(2026-11 추가) ──
const FRIEND_INVITE_RADIUS_M = 300;
const FRIEND_INVITE_ACCEPT_CHANCE = 0.6;
const FRIEND_MEETUP_MINUTES = 60;
const FRIEND_MEETUP_EFFECT = { social: 2, agility: 1, staminaNow: -12, stress: -15 };

async function inviteFriendCall(contact, clock) {
  let nearPark = null;
  if (state.outdoors) {
    const p3d = window.get3DNearbyContext?.()?.nearPark;
    if (p3d && p3d.distRaw <= FRIEND_INVITE_RADIUS_M) {
      nearPark = { id: p3d.id, name: p3d.name, dist: p3d.distRaw };
    }
  } else {
    nearPark = nearestStation(state.charPos, state.parks);
  }
  if (!nearPark || nearPark.dist > FRIEND_INVITE_RADIUS_M) {
    await presentChoice("event-panel", `📞 ${contact.name}`, [{ label: "끊기", value: true }], {
      body: "\"어? 지금 근처에 만날 만한 공원이 없나 봐~ 다음에 놀자!\"",
      tone: "phone",
      speaker: contact.portrait ?? contact.id,
      speakerName: contact.name,
    });
    logLine(`📱 ${contact.name}에게 전화했지만 근처에 만날 공원이 없어서 다음에 놀기로 했다`);
    return 0;
  }
  const accepted = Math.random() < FRIEND_INVITE_ACCEPT_CHANCE;
  if (!accepted) {
    const busy = recentInsaGain() >= INSA_GAIN_FOR_BUSY_EXCUSE;
    const line = busy ? "아쉬운데 엄마가 시킨 게 있어서 지금은 못 가ㅠ 담에 보자!" : "음… 다음에 놀자.";
    await presentChoice("event-panel", `📞 ${contact.name}`, [{ label: "끊기", value: true }], {
      body: `"${line}"`,
      tone: "phone",
      speaker: contact.portrait ?? contact.id,
      speakerName: contact.name,
    });
    logLine(`📱 ${contact.name}에게 ${nearPark.name}에서 놀자고 전화했지만 거절당했다`);
    diary(`${contact.name}에게 같이 놀자고 전화했는데 다음에 놀자고 했다.`);
    return 0;
  }
  await presentChoice("event-panel", `📞 ${contact.name}`, [{ label: "끊기", value: true }], {
    body: `"좋아! 지금 ${nearPark.name}으로 갈게~"`,
    tone: "phone",
    speaker: contact.portrait ?? contact.id,
    speakerName: contact.name,
  });
  logLine(`📱 ${contact.name}에게 전화해서 ${nearPark.name}에서 만나기로 했다`);
  diary(`${contact.name}에게 전화해서 ${nearPark.name}에서 만나기로 약속했다.`);
  state.friendMeetup = { parkId: nearPark.id, parkName: nearPark.name, contactId: contact.id, contactName: contact.name };
  return 0;
}

// 공원에서 친구와 노는 동안 3D 거리에서는 친구 모델이 옆에 나와 로이와 같은 춤을 무작위로 춘다.
// (3D 화면이 아니거나 모델을 못 불러오면 그냥 fn만 실행한다)
async function withParkFriendDance3D(gender, fn) {
  let started = false;
  try {
    started = !!(await window.startParkFriendDance3D?.(gender));
  } catch {
    started = false;
  }
  try {
    return await fn();
  } finally {
    if (started) window.stopHangoutDance3D?.();
  }
}

async function meetFriendAtPark(park, meetup, clock) {
  state.friendMeetup = null;
  const speaker = meetup.contactId;
  await presentChoice("event-panel", `🧒 ${park.name}`, [{ label: "▶", value: true }], {
    body: `"${meetup.contactName}아! 여기야 여기~"`,
    speaker: "iroi",
  });
  const end = clock + FRIEND_MEETUP_MINUTES;
  const metFriend = friendById(meetup.contactId) ?? friendById(String(meetup.contactId ?? "").replace(/^friend_/, ""));
  await withParkFriendDance3D(metFriend?.gender, () =>
    waitUntil(clock, end, `${park.name}에서 ${meetup.contactName}이랑 노는 중`, WAIT_PHASE_MS, { id: "play" })
  );
  const applied = applyEffect(FRIEND_MEETUP_EFFECT);
  renderStats(state.character);
  logLine(`${park.name}에서 ${meetup.contactName}이랑 ${FRIEND_MEETUP_MINUTES}분 동안 놀았다 — ${appliedText(applied)}`);
  diary(`${meetup.contactName}을(를) ${park.name}에서 만나서 신나게 놀았다.`);
  await presentChoice("event-panel", `🧒 ${park.name}`, [{ label: "▶ 계속 걷기", value: true }], {
    body: `"진짜 재밌었다! 다음에 또 놀자~"\n(${appliedText(applied)})`,
    tone: "event",
    speaker,
  });
  return FRIEND_MEETUP_MINUTES;
}

// ── 저녁 7시 이후 밖에서 엄마·아빠한테 전화 — "어디야? 얼른 조심히 들어와"(2026-11 추가) ──
const PARENTS_HOME_MIN = 19 * 60; // 이 시각부터 부모님이 집에 계신다
function nearbyPlaceName() {
  if (state.outdoors) {
    const name3d = window.get3DNearbyContext?.()?.nearestPlaceName;
    if (name3d) return name3d;
  }
  const pos = state.charPos;
  if (!pos) return null;
  const candidates = [
    ...Object.entries(state.places ?? {}).map(([name, p]) => ({ name, pos: p })),
    ...(state.hotplaces ?? []).map((h) => ({ name: h.name, pos: h.pos })),
    ...(state.parks ?? []).map((p) => ({ name: p.name, pos: p.pos })),
    ...(state.libraries ?? []).map((l) => ({ name: l.name, pos: l.pos })),
    ...[...(state.stations?.subway ?? []), ...(state.stations?.bus ?? [])].map((s) => ({ name: s.name, pos: s.pos })),
  ].filter((c) => c.pos);
  let best = null;
  candidates.forEach((c) => {
    const d = distanceMeters(pos, c.pos);
    if (!best || d < best.d) best = { name: c.name, d };
  });
  return best && best.d <= 400 ? best.name : null;
}

// 대화용 시각: 20:30 → "8시 반", 19:05 → "7시 5분"
function spokenTime(clock) {
  const h24 = Math.floor(clock / 60) % 24;
  const m = Math.round(clock % 60);
  const h = h24 % 12 === 0 ? 12 : h24 % 12;
  return m === 0 ? `${h}시` : m === 30 ? `${h}시 반` : `${h}시 ${m}분`;
}

function estimateDistanceFromHomeM() {
  if (state.outdoors) {
    const p3 = window.get3DCharacterPos?.();
    if (p3 && Number.isFinite(p3.rx) && Number.isFinite(p3.rz)) {
      return Math.round(Math.hypot(p3.rx, p3.rz));
    }
  }
  if (state.charPos && state.positions?.home) {
    return Math.round(distanceMeters(state.charPos, state.positions.home));
  }
  return 400;
}

async function eveningComeHomeCall(contact, clock) {
  const parent = contact.portrait ?? contact.id;
  const parentName = contact.name;
  const where = nearbyPlaceName();
  const lines = [
    { speaker: parent, name: parentName, text: `로이야, 벌써 ${spokenTime(clock)}인데 지금 어디야? 밖이 깜깜하잖아!` },
    { speaker: "iroi", name: null, text: where ? `${where} 근처예요!` : "아직 밖이에요… 동네에 있어요!" },
    {
      speaker: parent,
      name: parentName,
      text: parentName === "엄마" ? "엄마 아빠 다 집에 왔어. 얼른 조심히 들어와~ 차 조심하고!" : "아빠 집에 왔어. 너무 늦었다, 얼른 조심히 들어오렴. 길 건널 때 꼭 좌우 살피고!",
    },
  ];
  for (const line of lines) {
    await presentChoice("event-panel", `📞 ${parentName}`, [{ label: "▶", value: true }], {
      body: `"${line.text}"`,
      tone: "phone",
      speaker: line.speaker,
      speakerName: line.name ?? undefined,
    });
  }

  const replyChoice = await presentChoice("event-panel", `📞 ${parentName}`, [
    { label: "😊 네 알겠어요", value: "ok" },
    { label: "🚗 데리러 와주세요", value: "pickup" },
  ], {
    body: `${parentName}께 어떻게 대답할까?`,
    tone: "phone",
    speaker: "iroi",
    instant: true,
  });

  state.calledToday.add(contact.id);

  if (replyChoice === "pickup") {
    const placeText = where ? `${where} 근처` : "여기";
    await presentChoice("event-panel", `📞 ${parentName}`, [{ label: "▶", value: true }], {
      body: `"${parentName}, 저 ${placeText}(으)로 데리러 와주실 수 있어요?"`,
      tone: "phone",
      speaker: "iroi",
    });
    return parentPickupCall(contact, clock, { where: placeText });
  }

  await presentChoice("event-panel", `📞 ${parentName}`, [{ label: "끊기", value: true }], {
    body: `"네 알겠어요, 금방 들어갈게요!"`,
    tone: "phone",
    speaker: "iroi",
  });
  logLine(`📱 ${minutesToClock(clock)} ${parentName}한테 전화했더니 얼른 조심히 들어오라고 하셨다`);
  diary(`늦게까지 밖에 있다가 ${parentName}한테 전화했더니 얼른 조심히 들어오라고 하셨다.`);
  return state.phone?.callMinutes ?? 2;
}

// ── 주말에 집에서 엄마·아빠한테 전화 — 같은 집에 있는데 전화하는 개그(2026-11 추가) ──
async function weekendHomeGagCall(contact) {
  const parent = contact.portrait ?? contact.id;
  const parentName = contact.name;
  const lines = [
    { speaker: parent, name: parentName, text: "응 로이 어디야?", reply: "▶" },
    { speaker: "iroi", name: null, text: "내 방에 있어요", reply: "▶" },
    { speaker: parent, name: parentName, text: "응? 방에서 왜 전화를 했어?", reply: "▶" },
    { speaker: "iroi", name: null, text: "그냥 심심해서 ㅋ", reply: "▶" },
    { speaker: parent, name: parentName, text: "그래..ㅋㅋ", reply: "끊기" },
  ];
  for (const line of lines) {
    await presentChoice("event-panel", `📞 ${parentName}`, [{ label: line.reply, value: true }], {
      body: `"${line.text}"`,
      tone: "phone",
      speaker: line.speaker,
      speakerName: line.name ?? undefined,
    });
  }
  const firstCall = !state.calledToday.has(contact.id);
  state.calledToday.add(contact.id);
  const applied = applyEffect(firstCall ? { stress: -3 } : {});
  renderStats(state.character);
  const effectNote = Object.keys(applied).length ? ` (${appliedText(applied)})` : "";
  logLine(`📱 집에 있는데 심심해서 ${parentName}한테 전화했다 ㅋ${effectNote}`);
  diary(`심심해서 집에 있는 ${parentName}한테 내 방에서 전화를 걸었다. ${parentName}가 어이없어하셨다 ㅋㅋ`);
  return state.phone?.callMinutes ?? 2;
}

// ── 엄마한테 전화 — 일찍 퇴근 졸라보기(2026-11 추가) ──
const MOM_EARLY_HOME_LOGIC_THRESHOLD = 20;
const MOM_DATE_CLOCK = 17 * 60 + 30;
const MOM_DATE_MINUTES = 90;
const MOM_DATE_EFFECT = { stress: -15, social: 2, staminaNow: 10, selfEsteem: 1 };

async function callMomOptions(contact, clock) {
  const choice = await presentChoice(
    "event-panel",
    "📞 엄마",
    [
      { label: "엄마 보고 싶어서 전화했어, 사랑해!", value: "love" },
      { label: "엄마! 오늘 일찍 퇴근할 수 있어?", value: "ask" },
    ],
    { body: `${minutesToClock(clock)} · 엄마한테 전화했다. 뭐라고 할까?`, tone: "phone", speaker: "iroi" }
  );
  if (choice === "love") {
    logLine("📱 엄마에게 전화해서 사랑한다고 말했다");
    diary("엄마한테 전화해서 사랑한다고 말했다. 엄마도 사랑한다고 해 주셨다.");
    await presentChoice("event-panel", "📞 엄마", [{ label: "끊기", value: true }], {
      body: "\"우리 로이, 엄마도 보고 싶었어~ 사랑해 💕\"",
      tone: "phone",
      speaker: "mom",
    });
    return state.phone?.callMinutes ?? 2;
  }
  const hasEveningPlan = planFor(state.day).some((b) => b.startMin >= 17 * 60);
  if (hasEveningPlan) {
    logLine("📱 엄마에게 일찍 퇴근할 수 있냐고 물었지만 오늘은 저녁 일정이 있어서 거절당했다");
    await presentChoice("event-panel", "📞 엄마", [{ label: "끊기", value: true }], {
      body: "\"로이야 미안, 오늘은 저녁에도 일이 있어서 평소처럼 퇴근할 것 같아ㅠ 이따 집에서 보자, 사랑해!\"",
      tone: "phone",
      speaker: "mom",
    });
    return state.phone?.callMinutes ?? 2;
  }
  const chance = Math.min(0.9, Math.max(0.1, (state.character.stats.logic ?? 0) / (MOM_EARLY_HOME_LOGIC_THRESHOLD * 2)));
  const success = Math.random() < chance;
  if (success) {
    state.momEarlyHomeToday = true;
    logLine("📱 엄마에게 일찍 퇴근할 수 있냐고 물었더니 승낙했다");
    diary("엄마한테 일찍 퇴근해 달라고 졸랐더니 들어주셨다! 오늘은 엄마랑 같이 뭔가 할 수 있을 것 같다.");
    await presentChoice("event-panel", "📞 엄마", [{ label: "야호!", value: true }], {
      body: "\"그래? 음… 알았어, 엄마가 오늘은 특별히 서둘러서 일찍 퇴근할게! 이따 집에서 보자~\"",
      tone: "event",
      speaker: "mom",
    });
  } else {
    logLine("📱 엄마에게 일찍 퇴근할 수 있냐고 물었지만 거절당했다");
    await presentChoice("event-panel", "📞 엄마", [{ label: "끊기", value: true }], {
      body: "\"로이야 미안해, 엄마 아직 회사에서 할 일이 남았어. 이따 퇴근하고 꼭 같이 놀자! 사랑해 💕\"",
      tone: "phone",
      speaker: "mom",
    });
  }
  return state.phone?.callMinutes ?? 2;
}

async function momDateEvent(clock) {
  await maybeShowIntro("datewithmom");
  await presentChoice("event-panel", "🚗 엄마와의 외출", [{ label: "좋아요!", value: true }], {
    body: "\"로이야! 엄마 오늘 일찍 왔어~ 우리 같이 나가서 맛있는 거 먹고 올까?\"",
    tone: "event",
    speaker: "mom",
  });
  const end = clock + MOM_DATE_MINUTES;
  await waitUntil(clock, end, "엄마와 외출 중", WAIT_PHASE_MS, { id: "play" });
  const applied = applyEffect(MOM_DATE_EFFECT);
  renderStats(state.character);
  logLine(`🚗 엄마가 일찍 퇴근해서 함께 외출했다 (${appliedText(applied)})`);
  diary("엄마가 일찍 퇴근해서 같이 나가서 맛있는 걸 먹고 즐거운 시간을 보냈다.");
  await presentChoice("event-panel", "🚗 엄마와의 외출", [{ label: "▶", value: true }], {
    body: `"오늘 엄마랑 같이 있어서 너무 좋았어!"\n(${appliedText(applied)})`,
    speaker: "iroi",
  });
  return end;
}

// ── 나비정원 삼촌한테 전화 — 집에 놀러오라고 조르기(2026-11 추가) ──
const UNCLE_PARTY_CLOCK = 19 * 60;
const UNCLE_PARTY_MINUTES = 120;
const UNCLE_PARTY_EFFECT = { stress: -10, staminaNow: 10, social: 2, insa: 2 };

async function callButterflyUncle(contact, clock) {
  if (!(isWeekday(state.day) && clock < 18 * 60)) {
    const line = pickRandom(contact.lines);
    const firstCall = !state.calledToday.has(contact.id);
    state.calledToday.add(contact.id);
    const effect = firstCall ? contact.effect ?? {} : {};
    const applied = applyEffect(effect);
    renderStats(state.character);
    const effectNote = Object.keys(applied).length ? ` (${appliedText(applied)})` : "";
    logLine(`📱 ${contact.name}에게 전화 — "${line}"${effectNote}`);
    diary(`${contact.name}에게 전화를 했다. "${line}"`);
    await presentChoice("event-panel", `📞 ${contact.name}`, [{ label: "끊기", value: true }], {
      body: `"${line}"${effectNote}`,
      tone: "phone",
      speaker: contact.portrait ?? contact.id,
      speakerName: contact.name,
    });
    return state.phone?.callMinutes ?? 2;
  }
  await presentChoice("event-panel", `📞 ${contact.name}`, [{ label: "▶", value: true }], {
    body: "\"삼촌! 우리집에 와!\"",
    speaker: "iroi",
  });
  await presentChoice("event-panel", `📞 ${contact.name}`, [{ label: "▶", value: true }], {
    body: "\"삼촌도 너무 가고 싶은데… 지금 회사라서 못 가ㅠ\"",
    tone: "phone",
    speaker: contact.portrait ?? contact.id,
    speakerName: contact.name,
  });
  await presentChoice("event-panel", `📞 ${contact.name}`, [{ label: "▶", value: true }], {
    body: "\"그럼 퇴근하고 우리집에 와! 나 로블록스 레벨 175야!\"",
    speaker: "iroi",
  });
  const isFriday = weekdayOf(state.day) === 5;
  if (isFriday) {
    state.unclePartyPending = true;
    logLine(`📱 나비정원 삼촌에게 전화해서 집에 놀러오라고 했다 — 오늘(금) 저녁에 오기로 했다`);
    diary("나비정원 삼촌한테 전화해서 집에 놀러오라고 졸랐다. 삼촌이 오늘 저녁에 오기로 했다!");
    await presentChoice("event-panel", `📞 ${contact.name}`, [{ label: "야호!", value: true }], {
      body: "\"오, 레벨 175?! 삼촌이 아빠랑 바로 얘기해 볼게… 그래, 좋아! 오늘 19시까지 집으로 갈게~\"",
      tone: "event",
      speaker: contact.portrait ?? contact.id,
      speakerName: contact.name,
    });
  } else {
    const applied = applyEffect({ stress: 2 });
    renderStats(state.character);
    logLine(`📱 나비정원 삼촌에게 전화해서 집에 놀러오라고 했지만 오늘은 못 온다고 했다 (${appliedText(applied)})`);
    diary("나비정원 삼촌한테 놀러오라고 전화했는데, 오늘은 바쁘다고 못 온다고 하셔서 시무룩해졌다.");
    await presentChoice("event-panel", `📞 ${contact.name}`, [{ label: "칫, 알겠어요…", value: true }], {
      body: `"삼촌이 아빠랑 얘기해 봤는데… 오늘은 회사 일이 너무 많아서 못 갈 것 같아. 미안해, 다음에 꼭 갈게!"\n(${appliedText(applied)})`,
      tone: "danger",
      speaker: contact.portrait ?? contact.id,
      speakerName: contact.name,
    });
  }
  return state.phone?.callMinutes ?? 2;
}

async function unclePartyEvent(clock) {
  await maybeShowIntro("uncleparty");
  const end = clock + UNCLE_PARTY_MINUTES;
  await waitUntil(clock, end, "엄마·아빠·나비정원 삼촌과 저녁 파티 중", WAIT_PHASE_MS, { id: "play" });
  state.dinnerDone = true;
  const partyTotal = { ...MEAL_EFFECT };
  Object.entries(UNCLE_PARTY_EFFECT).forEach(([k, v]) => {
    partyTotal[k] = (partyTotal[k] ?? 0) + v;
  });
  const applied = applyEffect(partyTotal);
  renderStats(state.character);
  logLine(`🎉 나비정원 삼촌이 집에 놀러와서 엄마·아빠와 함께 즐거운 저녁 파티를 했다 (${appliedText(applied)})`);
  diary("나비정원 삼촌이 집에 놀러와서 엄마, 아빠랑 다 같이 맛있는 저녁을 먹으며 신나게 놀았다.");
  await presentChoice("event-panel", "🎉 가족 파티", [{ label: "▶", value: true }], {
    body: `"오늘 진짜 최고의 저녁이었어!"\n(${appliedText(applied)})`,
    tone: "event",
    speaker: "iroi",
  });
  return end;
}

async function openPhone(clock) {
  const contacts = state.phone?.contacts ?? [];
  const groups = [...new Set(contacts.map((c) => c.group))];
  const options = [{ label: "📵 전화 끊기", value: null }];
  groups.forEach((group) => {
    contacts
      .filter((c) => c.group === group)
      .forEach((c) => options.push({ label: `${c.icon} ${c.name}`, value: c, group, hint: c.note }));
  });
  const contact = await presentChoice("event-panel", "📱 휴대전화", options, {
    body: `${minutesToClock(clock)} · 누구한테 전화하지?`,
    tone: "phone",
    speaker: "iroi",
    instant: true,
  });
  if (!contact) return 0;

  const report = state.phone?.strangerReport;
  const rs = state.recentStranger;
  const curPos3d = state.outdoors ? window.get3DCharacterPos?.() : null;
  const withinStrangerRange = rs && report
    ? state.outdoors
      ? !!(rs.pos3d && curPos3d && Math.hypot(curPos3d.rx - rs.pos3d.rx, curPos3d.rz - rs.pos3d.rz) <= report.radiusM)
      : !!(rs.pos && state.charPos && distanceMeters(state.charPos, rs.pos) <= report.radiusM)
    : false;
  if (report && rs && report.calls[contact.id] && !rs.called.has(contact.id) && withinStrangerRange) {
    return strangerReportCall(contact, report);
  }

  const visit = state.phone?.companyVisit;
  const companyPos = visit ? state.places[visit.placeName] : null;
  if (
    contact.companyVisit &&
    companyPos &&
    !state.companyVisitedToday &&
    !state.outdoors &&
    state.charPos &&
    distanceMeters(state.charPos, companyPos) <= visit.radiusM
  ) {
    if (visit.persuade && contact.id === visit.persuade.contactId) {
      return offerMomCompanyOptions(contact, visit, clock);
    }
    return visitParentsCompany(contact, visit);
  }

  // 주말 또는 저녁 7시 이후(부모님이 집에 계실 때) 집에서 엄마·아빠한테 걸면 같은 집 전화 개그
  if ((contact.id === "mom" || contact.id === "dad") && isAtHome() && (!isWeekday(state.day) || clock >= PARENTS_HOME_MIN)) {
    return weekendHomeGagCall(contact);
  }
  // 저녁 7시 이후 밖에서 걸면: 어디냐고 묻고 얼른 조심히 들어오라고 하신다
  if ((contact.id === "mom" || contact.id === "dad") && !isAtHome() && clock >= PARENTS_HOME_MIN) {
    return eveningComeHomeCall(contact, clock);
  }

  const near3D = state.outdoors ? window.get3DNearbyContext?.() : null;
  const placeCall = state.placeEvents.find(
    (pe) =>
      pe.calls?.[contact.id] &&
      !pe.callsToday?.has(contact.id) &&
      ((near3D?.nearPlaceEventIds?.includes(pe.id)) ||
        (!state.outdoors && pe.pos && state.charPos && distanceMeters(state.charPos, pe.pos) <= pe.callRadiusM))
  );
  if (placeCall) return placeSpecialCall(placeCall, contact, clock);

  // 동네 친구(friends.json에서 만든 연락처)에게 걸면 놀자고 부르는 흐름으로
  if (contact.friendId) return inviteFriendCall(contact, clock);

  // 밖에 있을 때 부모님께 걸면 "데리러 와 주세요"를 고를 수 있다
  if ((contact.id === "mom" || contact.id === "dad") && state.outdoors && typeof window.startParentPickupRide === "function") {
    const picked = await presentChoice("event-panel", `📞 ${contact.name}`, [
      { label: "🚗 데리러 와 주세요", value: "pickup" },
      { label: "그냥 안부만", value: "talk" },
    ], {
      body: `"여보세요? 우리 로이구나, 무슨 일이야?"`,
      tone: "phone",
      speaker: contact.portrait ?? contact.id,
      speakerName: contact.name,
    });
    if (picked === "pickup") return parentPickupCall(contact, clock);
  }

  if (contact.id === "mom" && isWeekdayWorkHours8to18(clock)) return callMomOptions(contact, clock);

  if (contact.id === "butterfly_uncle") return callButterflyUncle(contact, clock);

  const line = pickRandom(contact.lines);
  const firstCall = !state.calledToday.has(contact.id);
  state.calledToday.add(contact.id);
  const effect = firstCall ? contact.effect ?? {} : {};
  const applied = applyEffect(effect);
  if (firstCall && contact.friendId) addFriendAffinity(contact.friendId, 3); // 전화도 챙기는 만큼 친해진다
  renderStats(state.character);
  const effectNote = Object.keys(applied).length ? ` (${appliedText(applied)})` : "";
  logLine(`📱 ${contact.name}에게 전화 — "${line}"${effectNote}`);
  diary(`${contact.name}에게 전화를 했다. "${line}"`);
  await presentChoice("event-panel", `📞 ${contact.name}`, [{ label: "끊기", value: true }], {
    body: `"${line}"${effectNote}`,
    tone: "phone",
    speaker: contact.portrait ?? contact.id,
    speakerName: contact.name,
  });
  return state.phone?.callMinutes ?? 2;
}

// 📞 "데리러 와 주세요" — 집에서 현재 위치까지의 대략적 거리를 산정해 기다린 뒤,
// 부모님 차(알티마)가 도로를 따라 와서 집까지 태워다 준다.
async function parentPickupCall(contact, clock, { where = null } = {}) {
  const distM = estimateDistanceFromHomeM();
  const waitMin = Math.max(4, Math.min(25, Math.round(distM / 180) + 3));
  const driveMin = Math.max(3, Math.min(20, Math.round(distM / 220) + 2));
  const distText = distM >= 1000 ? `약 ${(distM / 1000).toFixed(1)}km` : `약 ${distM}m`;
  const placeText = where || nearbyPlaceName() || "여기";

  logLine(`📱 ${contact.name}에게 전화해서 ${placeText}(으)로 데리러 와 달라고 했다 (집에서 ${distText} · 대기 ${waitMin}분)`);
  await presentChoice("event-panel", `📞 ${contact.name}`, [{ label: "기다릴게요!", value: true }], {
    body: `"그래, ${placeText}에 그대로 있어! 집에서 지금 바로 차 끌고 갈게~"\n(집에서 ${distText} · 약 ${waitMin}분 기다리는 중…)`,
    tone: "phone",
    speaker: contact.portrait ?? contact.id,
    speakerName: contact.name,
  });

  // 집에서 차를 타고 오는 대기 시간 경과
  state.dayClock = Math.min(BEDTIME_MIN, (state.dayClock ?? clock) + waitMin);
  window.syncNeighborhoodClock?.(state.dayClock);
  await quickFade(`🚗 ${contact.name} 차를 기다리는 중… (${waitMin}분 경과)`, () => {
    renderHomeHub();
  });

  let arrived = false;
  if (state.outdoors && typeof window.startParentPickupRide === "function") {
    arrived = await window.startParentPickupRide({ parent: contact.name });
  }
  if (!arrived && state.outdoors) {
    // 차가 들어올 길을 못 찾았을 때도 차를 타고 집으로 바로 복귀시켜 준다
    await quickFade(`🚗 ${contact.name} 차를 타고 집으로 가는 중…`, () => {
      state.outdoors = false;
      showView("home");
    });
  }
  const applied = applyEffect({ stress: -6, staminaNow: 8 });
  renderStats(state.character);
  recordMemory(`🚗 ${contact.name} 차를 타고 집에 왔다`, "event");
  logLine(`🚗 ${contact.name} 차를 타고 집에 돌아왔다 (이동 ${driveMin}분) — ${appliedText(applied)}`);
  diary(`${contact.name}가 차로 데리러 와서 같이 집에 왔다. 편하고 좋았다.`);
  await presentChoice("event-panel", `🚗 ${contact.name} 차`, [{ label: "집에 왔다!", value: true }], {
    body: `"오늘 재밌었어? 집에 다 왔다~"\n(${appliedText(applied)})`,
    tone: "event",
    speaker: contact.portrait ?? contact.id,
    speakerName: contact.name,
  });
  return driveMin;
}

async function runPlaceMemory(pe, clock) {
  const line = pickRandom(pe.lines);
  const applied = applyEffect(pe.effect);
  renderStats(state.character);
  logLine(`${minutesToClock(clock)} ${pe.icon} ${pe.placeName} — "${line}" (${appliedText(applied)})`);
  diary(`${josa(pe.placeName, "을/를")} 지나가다가 옛날 생각이 났다. "${line}"`);
  await presentChoice("event-panel", `${pe.icon} ${pe.title}`, [{ label: "다시 걷기", value: true }], {
    body: `${pe.text}\n\n"${line}"\n(${appliedText(applied)})`,
    tone: "event",
    speaker: "iroi",
  });
  return pe.minutes ?? 0;
}

async function placeSpecialCall(pe, contact, clock) {
  pe.callsToday ??= new Set();
  pe.callsToday.add(contact.id);
  const call = pe.calls[contact.id];
  // 평일 9~16시(부모님 근무중)에는 "집으로 돌아와" 대신 준비된 workLine("이따 보자" 톤)을 쓴다
  const atWork = isParentAtWork(clock) && (contact.id === "mom" || contact.id === "dad");
  const line = atWork && call.workLine ? call.workLine : call.line;
  const applied = applyEffect(call.effect);
  renderStats(state.character);
  const note = Object.keys(applied).length ? ` (${appliedText(applied)})` : "";
  logLine(`📱 ${pe.placeName}에서 ${contact.name}에게 전화 — "${line}"${note}`);
  diary(`${josa(pe.placeName, "에서/에서")} ${contact.name}에게 전화했더니 ${call.diary}`);
  await presentChoice("event-panel", `📞 ${contact.name}`, [{ label: "끊기", value: true }], {
    body: `"${line}"${note}`,
    tone: call.tone ?? "phone",
    speaker: contact.portrait ?? contact.id,
    speakerName: contact.name,
  });
  return state.phone?.callMinutes ?? 2;
}

// 수상한 어른을 만난 직후(그 자리에서 100m 안) 경찰·엄마·아빠에게 전화하면
async function strangerReportCall(contact, report) {
  state.recentStranger.called.add(contact.id);
  const call = report.calls[contact.id];
  await presentChoice("event-panel", `📞 ${contact.name}`, [{ label: "▶", value: true }], {
    body: call.iroiLine,
    tone: call.tone ?? "danger",
    speaker: "iroi",
  });
  const applied = applyEffect(call.effect);
  renderStats(state.character);
  const note = Object.keys(applied).length ? `\n(${appliedText(applied)})` : "";
  logLine(`📱 ${contact.name}에게 수상한 어른을 만났다고 전화 — "${call.reply}"${note.replace("\n", " ")}`);
  diary(call.diary);
  await presentChoice("event-panel", `📞 ${contact.name}`, [{ label: "끊기", value: true }], {
    body: `${call.reply}${note}`,
    tone: "phone",
    speaker: contact.portrait ?? contact.id,
    speakerName: contact.name,
  });
  return state.phone?.callMinutes ?? 2;
}

// 엄마·아빠 회사(삼성메디슨) 근처에서 전화하면 → 회사 앞으로 나와서 간식 선물
async function visitParentsCompany(contact, visit) {
  state.companyVisitedToday = true;
  const who = contact.name;
  await presentChoice("event-panel", `📞 ${who}`, [{ label: "▶", value: true }], {
    body: `"${who}! 나 지금 ${who} 회사 앞이야. 잠깐 나와 줄 수 있어?"`,
    tone: "phone",
    speaker: "iroi",
  });
  await presentChoice("event-panel", `📞 ${who}`, [{ label: "기다리기", value: true }], {
    body: "\"뭐? 로이가 여기까지 왔다고? 금방 나갈게!\"",
    tone: "phone",
    speaker: contact.id,
  });

  const snacks = [...visit.snacks].sort(() => Math.random() - 0.5).slice(0, visit.pickCount);
  const total = { ...visit.baseEffect };
  snacks.forEach((snack) => {
    Object.entries(snack.effect).forEach(([k, v]) => {
      total[k] = (total[k] ?? 0) + v;
    });
  });
  const applied = applyEffect(total);
  renderStats(state.character);

  const snackNames = snacks.map((x) => `${x.icon} ${x.name}`).join(", ");
  const snackPlain = snacks.map((x) => x.name).join(", ");
  logLine(`🏢 ${visit.placeName} 앞 — ${josa(who, "이/가")} 나와서 간식을 줬다: ${snackPlain} (${appliedText(applied)})`);
  diary(
    `${visit.placeName} 앞에서 ${who}에게 전화했더니 ${josa(who, "이/가")} 회사에서 나왔다! ` +
      `회사 식권으로 받은 ${josa(snackPlain, "을/를")} 간식으로 선물해 줘서 맛있게 먹었다.`
  );
  await presentChoice("event-panel", `🏢 ${visit.placeName} 앞`, [{ label: "😋 맛있게 먹기", value: true }], {
    body: `(${josa(who, "이/가")} 회사에서 나와 꼭 안아 주었다!)\n"우리 로이 왔어? 회사 식권으로 받은 간식이야, 맛있게 먹어!"\n${snackNames}\n(${appliedText(applied)})`,
    tone: "event",
    speaker: contact.id,
  });
  return visit.minutes;
}

// 회사 근처에서 엄마에게 전화할 때 — 잠깐 나와달라고 할지, 아예 일찍 퇴근하자고 조를지 고른다
async function offerMomCompanyOptions(contact, visit, clock) {
  const choice = await presentChoice(
    "event-panel",
    `📞 ${contact.name}`,
    [
      { label: "🍪 회사 앞으로 잠깐 나와줄 수 있어?", value: "visit" },
      { label: `🏃 ${visit.persuade.message}`, value: "persuade" },
      { label: "📵 그냥 끊는다", value: null },
    ],
    {
      body: `${minutesToClock(clock)} · ${visit.placeName} 근처다. ${contact.name}한테 뭐라고 하지?`,
      tone: "phone",
      speaker: "iroi",
    }
  );
  if (choice === "visit") return visitParentsCompany(contact, visit);
  if (choice === "persuade") return persuadeMomLeaveWork(contact, visit);
  return 0;
}

async function persuadeMomLeaveWork(contact, visit) {
  state.companyVisitedToday = true;
  const p = visit.persuade;
  const logic = state.character.stats.logic ?? 0;
  const chance = Math.min(0.9, Math.max(0.1, logic / (p.logicThreshold * 2)));
  const success = Math.random() < chance;

  const line = success ? p.successLine : p.failLine;
  const applied = applyEffect(success ? p.successEffect : p.failEffect);
  renderStats(state.character);
  const note = Object.keys(applied).length ? ` (${appliedText(applied)})` : "";
  logLine(`📱 ${visit.placeName}에서 엄마에게 전화 — "${p.message}" → "${line}"${note}`);
  diary(
    success
      ? "엄마한테 빨리 퇴근하고 놀아달라고 졸랐더니, 엄마가 오늘은 특별히 일찍 퇴근하기로 했다! 너무 신났다."
      : "엄마한테 빨리 와달라고 졸랐는데, 엄마는 아직 일이 안 끝났다고 했다. 이따 보기로 했다."
  );
  await presentChoice("event-panel", `📞 ${contact.name}`, [{ label: success ? "야호!" : "알겠어요", value: true }], {
    body: `"${line}"${note}`,
    tone: success ? "event" : "phone",
    speaker: contact.id,
  });
  return state.phone?.callMinutes ?? 2;
}

// 공용 대화창 (프린세스 메이커 2 메시지 창 스타일)
// options: [{ label, value, disabled, hint, group }]
// speaker: 초상화 id (iroi, mom, dad, …) — 없으면 해설(초상화 없음). speakerName으로 이름표만 바꿀 수 있다.
const TYPE_MS = 22;

// 대화창 초상화 — 직접 넣은 사진이 있으면 사진이 다 받아진 뒤에만 보여준다.
// (예전엔 기본 그림을 먼저 그렸다가 사진으로 바꿔서 0.5초쯤 기본 그림이 비쳤다)
const PORTRAIT_FALLBACK_MS = 2000;
function fillPortraitFrame(frame, speaker, alt) {
  const showImage = (url) => {
    const img = document.createElement("img");
    img.src = url;
    img.alt = alt;
    frame.replaceChildren(img);
  };
  const showDrawn = () => {
    const el = portraitElement(speaker);
    if (el) frame.replaceChildren(el);
  };
  if (typeof resolveCustomPortrait !== "function") return showDrawn();
  const known = typeof cachedCustomPortrait === "function" ? cachedCustomPortrait(speaker) : undefined;
  if (known === null) return showDrawn();
  const ready = (url) => (typeof preloadPortraitImage === "function" ? preloadPortraitImage(url) : Promise.resolve(true));

  let settled = false;
  // 인터넷이 아주 느릴 때만 기본 그림을 먼저 보여준다
  const fallbackTimer = setTimeout(() => {
    if (!settled && frame.isConnected && !frame.firstChild) showDrawn();
  }, PORTRAIT_FALLBACK_MS);
  (known !== undefined ? Promise.resolve(known) : resolveCustomPortrait(speaker)).then(async (url) => {
    if (!url) {
      settled = true;
      clearTimeout(fallbackTimer);
      if (frame.isConnected && !frame.firstChild) showDrawn();
      return;
    }
    const ok = await ready(url);
    settled = true;
    clearTimeout(fallbackTimer);
    if (!frame.isConnected) return;
    if (ok) showImage(url);
    else if (!frame.firstChild) showDrawn();
  });
}

const pendingChoiceDismiss = {}; // dismissKey → 클릭 없이 지금 뜬 선택지를 강제로 닫는 함수
window.dismissChoicePrompt = function dismissChoicePrompt(key, value) {
  pendingChoiceDismiss[key]?.(value);
};
function ensureInFullscreenHost(el) {
  if (!el) return;
  const fs = document.fullscreenElement || document.webkitFullscreenElement;
  if (fs && fs !== document.documentElement && fs !== document.body) {
    if (!el._fsHomeParent && el.parentElement !== fs) el._fsHomeParent = el.parentElement;
    if (el.parentElement !== fs) fs.appendChild(el);
  } else if (el._fsHomeParent && el.parentElement !== el._fsHomeParent) {
    el._fsHomeParent.appendChild(el);
  }
}
window.ensureInFullscreenHost = ensureInFullscreenHost;
["fullscreenchange", "webkitfullscreenchange"].forEach((ev) => {
  document.addEventListener(ev, () => {
    ["event-panel", "store-modal", "intro-panel", "scene-panel", "help-modal", "settings-modal", "slot-modal"].forEach((id) => {
      const el = document.getElementById(id);
      if (el && (!el.hidden || el._fsHomeParent)) ensureInFullscreenHost(el);
    });
  });
});

function presentChoice(panelId, heading, options, { body = null, tone = null, speaker = null, speakerName = null, dismissKey = null, autoCloseMs = 0, autoCloseValue = null, instant = null } = {}) {
  if (typeof hideScene === "function") hideScene();
  return new Promise((resolve) => {
    const panel = document.getElementById("event-panel");
    ensureInFullscreenHost(panel);
    const spec = speaker && typeof portraitSpec === "function" ? portraitSpec(speaker) : null;
    panel.className = `map-overlay-panel pm-dialog${spec ? "" : " no-portrait"}`;
    panel.dataset.tone = tone ?? "";
    panel.dataset.dismissKey = dismissKey ?? "";
    panel.innerHTML = "";
    panel.hidden = false;

    if (spec) {
      const frame = document.createElement("div");
      frame.className = "pm-portrait";
      frame.style.background = spec.bg ?? "#3d4a78";
      panel.appendChild(frame);
      fillPortraitFrame(frame, speaker, speakerName ?? spec.name);
    }

    const main = document.createElement("div");
    main.className = "pm-main";
    panel.appendChild(main);

    if (spec) {
      const name = document.createElement("div");
      name.className = "pm-name";
      name.textContent = speakerName ?? spec.name;
      main.appendChild(name);
    }

    const h = document.createElement("p");
    h.className = "choice-heading";
    h.textContent = heading;
    // 이름표와 같은 말("📞 엄마" 등)이면 제목은 숨겨서 이름이 두 번 나오지 않게
    if (spec && heading.includes(speakerName ?? spec.name)) h.hidden = true;
    main.appendChild(h);

    const bodyEl = document.createElement("p");
    bodyEl.className = "choice-body";
    main.appendChild(bodyEl);

    const choices = document.createElement("div");
    choices.className = "pm-choices";
    choices.hidden = true;
    main.appendChild(choices);

    let timer = 0;
    let autoCloseTimer = 0;
    let settled = false;
    const close = (value) => {
      if (settled) return;
      settled = true;
      if (dismissKey && pendingChoiceDismiss[dismissKey] === close) delete pendingChoiceDismiss[dismissKey];
      clearInterval(timer);
      clearTimeout(autoCloseTimer);
      panel.hidden = true;
      resolve(value);
    };
    if (dismissKey) pendingChoiceDismiss[dismissKey] = close;
    let row = null;
    let currentGroup;
    options.forEach((opt) => {
      if (!row || opt.group !== currentGroup) {
        currentGroup = opt.group;
        if (opt.group) {
          const g = document.createElement("p");
          g.className = "choice-group";
          g.textContent = opt.group;
          choices.appendChild(g);
        }
        row = document.createElement("div");
        row.className = "chip-row";
        choices.appendChild(row);
      }
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "transport-btn";
      btn.disabled = !!opt.disabled;
      if (opt.labelHtml) btn.innerHTML = opt.labelHtml;
      else btn.textContent = opt.label;
      if (opt.hint) btn.title = opt.hint;
      btn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        close(opt.value);
      });
      if (opt.hint) {
        const wrap = document.createElement("span");
        wrap.className = "choice-opt";
        const hint = document.createElement("span");
        hint.className = "choice-hint";
        hint.textContent = opt.hint;
        wrap.appendChild(btn);
        wrap.appendChild(hint);
        row.appendChild(wrap);
      } else {
        row.appendChild(btn);
      }
    });

    // 대화(화자가 있거나 instant=false)는 한 글자씩 써 내려가고, 버스정류장 안내·메뉴 같은
    // 비대화 안내창(화자 없음 또는 instant=true)은 한 번에 바로 표시한다.
    const full = body ?? "";
    const showInstantly = instant === true || (instant !== false && !speaker && !speakerName);
    let shown = 0;
    const finish = () => {
      clearInterval(timer);
      bodyEl.textContent = full;
      bodyEl.classList.add("done");
      choices.hidden = false;
      if (autoCloseMs > 0 && !autoCloseTimer) {
        autoCloseTimer = setTimeout(() => close(autoCloseValue), autoCloseMs);
      }
    };
    panel.onclick = (ev) => {
      if (ev.target.closest("button")) return;
      if (!choices.hidden) return;
      finish();
    };
    if (!full || showInstantly) {
      finish();
    } else {
      timer = setInterval(() => {
        shown += 1;
        bodyEl.textContent = full.slice(0, shown);
        if (shown >= full.length) finish();
      }, TYPE_MS);
    }
  });
}

async function waitUntil(startClock, endClock, label, durationMs = WAIT_PHASE_MS, scene = null) {
  setStatus(`${minutesToClock(startClock)} · ${label}`);
  if (scene && typeof showScene === "function") showScene(scene, `${minutesToClock(startClock)} · ${label}`);
  await animate(durationMs, (t) => {
    const text = `${minutesToClock(startClock + (endClock - startClock) * t)} · ${label}`;
    setStatus(text);
    if (scene && typeof setSceneCaption === "function") setSceneCaption(text);
  });
  setStatus(`${minutesToClock(endClock)} · ${label}`);
}

function chooseRideDestination(kind, currentStation, stations) {
  const modeLabel = kind === "bus" ? "버스" : "지하철";
  const fare = kind === "bus" ? BUS_FARE : SUBWAY_FARE;
  return presentChoice(
    "event-panel",
    `${kind === "bus" ? "🚌" : "🚇"} ${currentStation.name}`,
    [
      { label: "🚶 그냥 걷기", value: null },
      ...stations
        .filter((st) => st.id !== currentStation.id)
        .map((st) => ({ label: `${st.name} (${fare}원)`, value: st, disabled: state.character.wallet < fare })),
    ],
    { body: `${currentStation.name}에 왔다! ${josa(modeLabel, "을/를")} 타고 어디로 갈까? (용돈 ${state.character.wallet}원)`, speaker: "iroi" }
  );
}

function confirmGoHomeEarly() {
  return presentChoice(
    "event-panel",
    "🏠 우리집 앞",
    [
      { label: "예 — 일정을 취소하고 집에 들어간다", value: true },
      { label: "아니오 — 가던 길을 간다", value: false },
    ],
    { body: "어? 집 앞까지 와 버렸네… 오늘 남은 일정은 그만하고 집에 들어갈까?", speaker: "iroi" }
  );
}

async function rideTransit(target, startClock, label) {
  const dist = distanceMeters(state.charPos, target);
  const gameMinutes = Math.max(5, Math.round(dist / TRANSIT_M_PER_MIN));
  const endClock = startClock + gameMinutes;
  const fromPos = { ...state.charPos };
  const dLat = target.lat - fromPos.lat;
  const dLng = (target.lng - fromPos.lng) * Math.cos((fromPos.lat * Math.PI) / 180);
  setSpriteFacing(Math.abs(dLng) >= Math.abs(dLat) ? (dLng > 0 ? "right" : "left") : dLat > 0 ? "up" : "down", false);
  setSpriteRide(label.includes("지하철") ? "🚇" : "🚌");

  await animate(TRANSIT_RIDE_MS, (t) => {
    const lat = lerp(fromPos.lat, target.lat, t);
    const lng = lerp(fromPos.lng, target.lng, t);
    state.charPos = { lat, lng };
    state.charOverlay.setPosition(new kakao.maps.LatLng(lat, lng));
    state.map.setCenter(new kakao.maps.LatLng(lat, lng));
    setStatus(`${minutesToClock(lerp(startClock, endClock, t))} · ${label}`);
  });

  state.charPos = { ...target };
  state.charOverlay.setPosition(new kakao.maps.LatLng(target.lat, target.lng));
  setSpriteRide(null);
  setStatus(`${minutesToClock(endClock)} · ${label}`);
  return endClock;
}


// CSV의 P 장소를 이름으로 찾는다 (학원·활동은 `place` 필드 또는 이름이 같으면 연결)
function csvAcademy(...names) {
  for (const n of names) {
    if (n && state.academyPlaces?.[n]) return state.academyPlaces[n];
  }
  return null;
}

function csvPlace(...names) {
  for (const n of names) {
    if (n && state.places[n]) return state.places[n];
  }
  return null;
}

// 이벤트의 locationBoost 등에서 쓰는, 이름으로 아무 장소(P/역/정류장)나 찾는 범용 조회
function resolveNamedPlace(name) {
  if (!name) return null;
  if (state.places[name]) return state.places[name];
  const station = [...(state.stations?.subway ?? []), ...(state.stations?.bus ?? [])].find((s) =>
    s.name.includes(name)
  );
  return station ? station.pos : null;
}

async function renderMap(character, academies, activities, csvRows, hotplaces) {
  const stations = csvRows.filter((r) => r.type === "B" || r.type === "S");
  state.places = Object.fromEntries(csvRows.filter((r) => r.type === "P").map((r) => [r.name, r.pos]));
  state.academyPlaces = Object.fromEntries(csvRows.filter((r) => r.type === "A").map((r) => [r.name, r.pos]));
  const csvHome = csvRows.find((r) => r.type === "H");
  const csvSchool = csvRows.find((r) => r.type === "school");

  const map = new kakao.maps.Map(document.getElementById("map"), {
    center: new kakao.maps.LatLng(HOME_FALLBACK.lat, HOME_FALLBACK.lng),
    level: MAP_ZOOM_LEVEL,
  });
  state.map = map;

  const homePos = csvHome ? csvHome.pos : await resolveHomePosition(character.home);
  state.positions.home = homePos;
  map.setCenter(new kakao.maps.LatLng(homePos.lat, homePos.lng));
  createStationOverlay(map, homePos, "H", csvHome?.name ?? "우리집", csvHome?.address);

  const schoolFallback = offsetLatLng(homePos.lat, homePos.lng, HOME_SCHOOL_WALK_MIN * CHILD_WALK_M_PER_MIN, 45);
  state.positions.school = csvSchool ? csvSchool.pos : await resolvePlace(character.school.address, null, schoolFallback);
  createStationOverlay(map, state.positions.school, "school", csvSchool?.name ?? character.school.name, csvSchool?.address);

  const placeableAcademies = academies.filter((a) => a.location.etaMinFromHome != null);
  for (let i = 0; i < placeableAcademies.length; i++) {
    const academy = placeableAcademies[i];
    const bearingDeg = (360 / placeableAcademies.length) * i;
    const isWalk = academy.location.mode === "walk";
    const mPerMin = isWalk ? CHILD_WALK_M_PER_MIN : TRANSIT_M_PER_MIN;
    const distanceM = academy.location.etaMinFromHome * mPerMin;
    const fallbackPos = offsetLatLng(homePos.lat, homePos.lng, distanceM, bearingDeg);
    const fromCsv = csvAcademy(academy.place, academy.name) ?? csvPlace(academy.place, academy.name);
    const pos = fromCsv ?? (await resolvePlace(academy.address, null, fallbackPos));
    state.positions.academies[academy.id] = pos;
    const category = state.categoryMap[academy.categoryId];
    const etaText = isWalk ? `도보 ${academy.location.etaMinFromHome}분` : `버스/지하철 약 ${academy.location.etaMinFromHome}분`;
    // CSV의 "학원" 행과 같은 좌표면 아래 블록 전체 렌더링에서 이미 핀을 그리므로 중복 생성하지 않는다
    if (!fromCsv) createStationOverlay(map, pos, "A", academy.name, academy.address);
  }

  for (const activity of activities) {
    if (activity.location === "home") continue;
    const fallbackPos = offsetLatLng(homePos.lat, homePos.lng, (activity.travelMin ?? 15) * CHILD_WALK_M_PER_MIN, 200);
    const fromCsv = csvPlace(activity.place, activity.name);
    const pos = fromCsv ?? (await resolvePlace(activity.address, activity.placeQuery, fallbackPos));
    state.positions.activities[activity.id] = pos;
    if (!fromCsv) createStationOverlay(map, pos, "P", activity.name);
  }

  for (const station of stations) {
    const list = station.type === "S" ? state.stations.subway : state.stations.bus;
    list.push(station);
    createStationOverlay(map, station.pos, station.type, station.name);
  }

  // P(장소)·학원·공원도 동그라미/네모 아이콘 + 레이블 — 핫플레이스와 이름이 겹치는 P는
  // 아래 핫플레이스 루프가 전용 오버레이를 그리므로 여기서는 제외(중복 방지)
  const hotplaceNames = new Set(hotplaces.map((h) => h.name));
  csvRows
    .filter((r) => (r.type === "P" && !hotplaceNames.has(r.name)) || r.type === "A" || r.type === "park")
    .forEach((r) => createStationOverlay(map, r.pos, r.type, r.name, r.address));

  // 공원에 들어가면 친구를 만나는 이벤트가 발동한다(walkTo 참고)
  state.parks = csvRows.filter((r) => r.type === "park").map((r) => ({ id: r.id, name: r.name, pos: r.pos, icon: "🌳" }));
  // 도서관: place.csv에서 이름에 "도서관"이 들어간 장소(지금은 성동구립금호도서관)
  state.libraries = csvRows.filter((r) => r.name.includes("도서관")).map((r) => ({ id: r.id, name: r.name, pos: r.pos, icon: "📚" }));

  for (const place of hotplaces) {
    const fromCsv = csvPlace(place.name);
    const fallbackPos = place.fallback
      ? offsetLatLng(homePos.lat, homePos.lng, place.fallback.distanceM, place.fallback.bearing)
      : homePos;
    let pos = fromCsv ?? fallbackPos;
    let realName = null;
    if (!fromCsv && place.address) {
      pos = await resolvePlace(place.address, null, fallbackPos);
    } else if (!fromCsv && place.placeQuery) {
      try {
        const found = await keywordSearchNear(place.placeQuery, homePos, HOTPLACE_SEARCH_RADIUS_M);
        pos = { lat: found.lat, lng: found.lng };
        realName = found.placeName;
      } catch (err) {
        console.warn(err);
      }
    }
    const entry = { ...place, pos, realName };
    state.hotplaces.push(entry);
    createHotplaceOverlay(map, pos, entry);
  }

  state.charPos = { ...homePos };
  state.charOverlay = createCharacterOverlay(map, homePos);
  if (state.outdoors) syncMapPosFrom3D();
}

function renderStats(character) {
  document.getElementById("char-name").textContent = character.name;

  const statsEl = document.getElementById("stats");
  statsEl.innerHTML = "";
  // 신체 · 학습 · 성격 · 비행 4개 능력치를 아이콘·막대기 없이 한 줄에 표시
  const inlineBar = document.createElement("div");
  inlineBar.className = "stat-inline-bar";
  STAT_GROUPS.forEach((group) => {
    const avg = groupAverage(character, group);
    const item = document.createElement("span");
    item.className = "stat-inline-item";
    item.innerHTML = `${group.shortLabel ?? group.label} <strong>${avg}</strong>`;
    inlineBar.appendChild(item);
  });
  const delinquency = character.stats.delinquency ?? 0;
  const delItem = document.createElement("span");
  delItem.className = `stat-inline-item${delinquency > 0 ? " warn" : ""}`;
  delItem.innerHTML = `비행 <strong>${delinquency}</strong>`;
  inlineBar.appendChild(delItem);
  statsEl.appendChild(inlineBar);

  const more = document.createElement("button");
  more.type = "button";
  more.className = "stat-more";
  more.textContent = "전체 능력치 보기";
  more.addEventListener("click", () => showView("status"));
  statsEl.appendChild(more);

  const condEl = document.getElementById("condition");
  const hunger = character.condition.hunger;
  const hungerWarning = hunger >= HIGH_HUNGER;
  const stress = character.condition.stress;
  const stressWarning = stress >= STRESS_ILLNESS_THRESHOLD;
  condEl.innerHTML = `
    <div class="condition-row">
      <span class="condition-badge${hungerWarning ? " warning" : ""}">${CONDITION_ICONS.hunger} 배고픔 ${hunger}</span>
      <span class="condition-badge">${CONDITION_ICONS.staminaNow} 기력 ${character.condition.staminaNow}</span>
      <span class="condition-badge${stressWarning ? " warning" : ""}">${CONDITION_ICONS.stress} 스트레스 ${stress}</span>
      <span class="condition-badge">${CONDITION_ICONS.wallet} 용돈 ${character.wallet.toLocaleString()}원</span>
    </div>
  `;
  renderActiveBuffsBar();
  renderStatusView();
}

const REG_WEEKDAYS = [1, 2, 3, 4, 5];

function regSummary(reg) {
  if (!reg || reg.days.length === 0) return "등록 안 함";
  return `${reg.days.map((d) => WEEKDAY_LABELS[d]).join("·")} ${minutesToClock(reg.startMin)}`;
}

function sameReg(a, b) {
  const na = a && a.days.length ? a : null;
  const nb = b && b.days.length ? b : null;
  if (!na || !nb) return !na && !nb;
  return na.startMin === nb.startMin && na.days.join() === nb.days.join();
}

function groupAverage(character, group) {
  const positive = group.stats.filter((key) => !NEGATIVE_STATS.has(key));
  return Math.round(positive.reduce((sum, key) => sum + (character.stats[key] ?? 0), 0) / positive.length);
}

function conditionComment(character) {
  const c = character.condition;
  if (c.stress >= 70) return "😵 스트레스가 많이 쌓였어요. 오늘은 일정을 줄이고 쉬게 해 주세요.";
  if (c.hunger >= HIGH_HUNGER) return "🍚 배가 고파요. 배고프면 능력치가 절반만 자라요.";
  if (c.staminaNow <= LOW_ENERGY) return "🔋 기력이 바닥났어요. 지치면 능력치가 절반만 자라요.";
  if ((character.stats.delinquency ?? 0) >= 10) return "😈 요즘 행동이 조금 걱정돼요. 바른 선택을 할 수 있게 도와주세요.";
  if (c.stress <= 20) return "😊 컨디션 최고! 오늘은 무엇이든 잘 배울 수 있을 것 같아요.";
  return "🙂 평소처럼 씩씩하게 지내고 있어요.";
}

// 프린세스 메이커 2의 상태 화면처럼 — 프로필 + 분류별 전체 능력치
function renderStatusView() {
  const character = state.character;
  const profile = document.getElementById("status-profile");
  if (!profile) return;
  const positiveKeys = Object.keys(STAT_LABELS).filter((k) => !NEGATIVE_STATS.has(k));
  const sorted = [...positiveKeys].sort((a, b) => (character.stats[b] ?? 0) - (character.stats[a] ?? 0));
  const best = sorted[0];
  const worst = sorted[sorted.length - 1];
  const delta = state.lastDay?.delta ?? {};
  const hasDelta = Object.keys(delta).length > 0;

  profile.innerHTML = `
    <img class="status-avatar" src="${PORTRAIT_SPECS?.iroi?.image ?? "img/character-face.webp"}" alt="${character.name}">
    <div class="status-info">
      <p class="status-name">${character.name} <span class="muted">초등학교 ${character.grade}학년</span></p>
      <p class="muted">${formatGameDate(gameDateForDay(state.day))} · Day ${state.day} · 💰 ${character.wallet}원</p>
      <p class="status-cond">🍚 배고픔 ${character.condition.hunger} · 🔋 기력 ${character.condition.staminaNow} · 😵 스트레스 ${character.condition.stress}</p>
      <p class="status-comment">${conditionComment(character)}</p>
      <p class="muted">가장 자신 있는 능력: <strong>${STAT_ICONS[best]} ${STAT_LABELS[best]} ${character.stats[best]}</strong> · 더 키워야 할 능력: <strong>${STAT_ICONS[worst]} ${STAT_LABELS[worst]} ${character.stats[worst]}</strong></p>
      <p class="muted">${dreamSummaryText()}${bestFriendSummaryText()}</p>
    </div>
  `;

  const groupsEl = document.getElementById("status-groups");
  groupsEl.innerHTML = "";
  STAT_GROUPS.forEach((group) => {
    const card = document.createElement("section");
    card.className = `status-group status-${group.id}`;
    card.innerHTML = `<h3>${group.icon} ${group.label} <span class="group-avg">평균 ${groupAverage(character, group)}</span></h3>`;
    group.stats.forEach((key) => {
      const value = character.stats[key] ?? 0;
      const d = delta[key] ?? 0;
      const good = NEGATIVE_STATS.has(key) ? d < 0 : d > 0;
      const row = document.createElement("div");
      row.className = `stat-row${NEGATIVE_STATS.has(key) ? " negative" : ""}`;
      row.title = STAT_INFO[key] ?? "";
      row.innerHTML = `
        <span class="icon">${STAT_ICONS[key] ?? ""}</span>
        <span class="label">${STAT_LABELS[key] ?? key}</span>
        <span class="bar"><span style="width:${Math.min(value, 100)}%"></span></span>
        <span class="value">${value}</span>
        <span class="delta ${d === 0 ? "" : good ? "up" : "down"}">${d === 0 ? "" : `${d > 0 ? "+" : ""}${d}`}</span>
      `;
      card.appendChild(row);
      const info = document.createElement("p");
      info.className = "stat-info";
      info.textContent = STAT_INFO[key] ?? "";
      card.appendChild(info);
    });
    groupsEl.appendChild(card);
  });

  document.getElementById("status-delta-note").textContent = hasDelta
    ? `오른쪽 숫자는 지난 일과(Day ${state.lastDay.day}) 동안의 변화예요.`
    : "일과를 한 번 마치면 그날 능력치가 얼마나 변했는지 함께 보여 줘요.";
}

function statDelta(before, after) {
  const out = {};
  Object.keys(STAT_LABELS).forEach((key) => {
    const d = (after[key] ?? 0) - (before[key] ?? 0);
    if (d !== 0) out[key] = d;
  });
  return out;
}

// ── 저장 / 불러오기 (localStorage는 항상, Firebase가 설정돼 있으면 클라우드에도) ──
function buildSaveData() {
  return {
    version: 2,
    hungerScaleV2: true, // 0=배부름, 100=배고픔 척도
    day: state.day,
    stats: state.character.stats,
    condition: state.character.condition,
    wallet: state.character.wallet,
    trust: state.character.trust ?? 0, // 신뢰도 — 아직 능력치 16종에는 없는 값(§13-5 재이 이벤트에서 오른다)
    jaeiNextDay: state.jaeiNextDay ?? 0, // 재이(§13-5)가 다시 나올 수 있는 날 — 데려다주면 5일 뒤
    registrations: state.registrations,
    taekwondoDobokGiven: state.taekwondoDobokGiven,
    examLastFinishedAt: state.examLastFinishedAt,
    examMonthKey: state.examMonthKey,
    creativeCount: state.creativeCount,
    ui: { afterschoolCourse: state.ui.afterschoolCourse, careProgram: state.ui.careProgram },
    lastDay: state.lastDay ?? null,
    weekPlan: state.weekPlan,
    logicHistory: state.logicHistory ?? [],
    diligenceHistory: state.diligenceHistory ?? [],
    insaHistory: state.insaHistory ?? [],
    statHistory: state.statHistory ?? [],
    wardrobe: state.wardrobe,
    ownedItems: Array.isArray(state.ownedItems) ? state.ownedItems : [],
    activeBuffs: typeof getActiveBuffs === "function" ? getActiveBuffs() : [],
    dayClock: state.dayClock ?? FREE_DAY_START_MIN,
    breakfastDone: !!state.breakfastDone,
    lunchDone: !!state.lunchDone,
    dinnerDone: !!state.dinnerDone,
    partyDone: !!state.partyDone,
    completedBlockIds: Array.isArray(state.completedBlockIds) ? state.completedBlockIds : [],
    statsAtStart: state.statsAtStart ?? null,
    dayInitializedDay: state.dayInitializedDay ?? 0,
    friends: state.friends ?? {},
    dream: state.dream ?? null,
    album: state.album ?? { memories: [], pages: [] },
    collection: state.collection ?? null, // 배지·도감·명소·안전 점수·방 꾸미기(collection.js)
  };
}

function applySaveData(data) {
  state.day = data.day;
  Object.assign(state.character.stats, data.stats);
  Object.assign(state.character.condition, data.condition);
  // 구 세이브(허기 100=배부름)를 새 척도(배고픔 0=배부름, 100=배고픔)로 1회 자동 변환
  if (!data.hungerScaleV2 && Number.isFinite(state.character.condition.hunger)) {
    state.character.condition.hunger = Math.max(0, Math.min(100, 100 - state.character.condition.hunger));
  }
  state.character.wallet = data.wallet;
  state.character.trust = data.trust ?? 0; // 옛 저장에는 없으니 0으로 시작한다
  state.jaeiNextDay = data.jaeiNextDay ?? 0;
  state.registrations = data.registrations ?? { active: {}, pending: {} };
  state.taekwondoDobokGiven = !!data.taekwondoDobokGiven;
  state.examLastFinishedAt = data.examLastFinishedAt ?? 0;
  state.examMonthKey = data.examMonthKey ?? null;
  state.creativeCount = data.creativeCount ?? 0;
  if (data.ui?.afterschoolCourse) state.ui.afterschoolCourse = data.ui.afterschoolCourse;
  if (data.ui?.careProgram) state.ui.careProgram = data.ui.careProgram;
  state.lastDay = data.lastDay ?? null;
  state.weekPlan = data.weekPlan ?? {};
  state.logicHistory = data.logicHistory ?? [];
  state.diligenceHistory = data.diligenceHistory ?? [];
  state.insaHistory = data.insaHistory ?? [];
  state.statHistory = data.statHistory ?? [];
  state.wardrobe = data.wardrobe ?? { owned: [], equipped: { set: null, top: null, bot: null, shoe: null, etc: null } };
  state.ownedItems = Array.isArray(data.ownedItems) ? data.ownedItems : [];
  state.activeBuffs = Array.isArray(data.activeBuffs) ? data.activeBuffs : [];
  state.dayClock = Number.isFinite(data.dayClock) ? data.dayClock : FREE_DAY_START_MIN;
  state.breakfastDone = !!data.breakfastDone;
  state.lunchDone = !!data.lunchDone;
  state.dinnerDone = !!data.dinnerDone;
  state.partyDone = !!data.partyDone;
  state.completedBlockIds = Array.isArray(data.completedBlockIds) ? data.completedBlockIds : [];
  state.statsAtStart = data.statsAtStart ? { ...data.statsAtStart } : { ...state.character.stats };
  state.dayInitializedDay = data.dayInitializedDay === state.day ? state.day : 0;
  state.friends = data.friends && typeof data.friends === "object" ? data.friends : {};
  state.dream = data.dream ?? null;
  state.album = data.album && Array.isArray(data.album.pages) ? data.album : { memories: [], pages: [] };
  if (!Array.isArray(state.album.memories)) state.album.memories = [];
  state.collection = data.collection && typeof data.collection === "object" ? data.collection : null;
  state.outdoors = false;
  state.worldBusy = false;
}

function saveGame() {
  const data = buildSaveData();
  try {
    localStorage.setItem(SAVE_KEY, JSON.stringify(data));
  } catch (err) {
    console.warn("저장 실패", err);
  }
  if (state.cloud.ready) {
    state.cloud.docRef.set(data).catch((err) => console.warn("클라우드 저장 실패 — 이 기기엔 저장됐어요", err));
  }
  if (typeof markLocalSaved === "function") markLocalSaved(); // 깃허브 자동 저장(github-save.js)
}

function loadScript(src) {
  return new Promise((resolve, reject) => {
    const el = document.createElement("script");
    el.src = src;
    el.onload = () => resolve();
    el.onerror = () => reject(new Error(`스크립트 로드 실패: ${src}`));
    document.head.appendChild(el);
  });
}

// firebase-config.js에 실제 값이 채워져 있을 때만 SDK를 불러와 연결한다 — 없으면 이 기기 저장만 쓴다
async function initCloudSave() {
  if (typeof FIREBASE_CONFIG === "undefined" || !FIREBASE_CONFIG.apiKey) return;
  try {
    await loadScript(`https://www.gstatic.com/firebasejs/${FIREBASE_SDK_VERSION}/firebase-app-compat.js`);
    await loadScript(`https://www.gstatic.com/firebasejs/${FIREBASE_SDK_VERSION}/firebase-auth-compat.js`);
    await loadScript(`https://www.gstatic.com/firebasejs/${FIREBASE_SDK_VERSION}/firebase-firestore-compat.js`);
    firebase.initializeApp(FIREBASE_CONFIG);
    await firebase.auth().signInAnonymously();
    state.cloud.db = firebase.firestore();
    state.cloud.docRef = state.cloud.db.collection("saves").doc(CLOUD_SAVE_ID);
    state.cloud.ready = true;
  } catch (err) {
    console.warn("클라우드 저장 연결 실패 — 이 기기 저장만 사용합니다", err);
    state.cloud.ready = false;
  }
}

async function loadFromCloud() {
  if (!state.cloud.ready) return false;
  try {
    const snap = await state.cloud.docRef.get();
    if (!snap.exists) return false;
    const data = snap.data();
    if (data.version !== 2) return false;
    applySaveData(data);
    return true;
  } catch (err) {
    console.warn("클라우드 불러오기 실패 — 이 기기 저장을 대신 확인합니다", err);
    return false;
  }
}

// ── 저장 슬롯 (최대 20개, 이 브라우저에 저장) ──
const SLOT_KEY = "roymaker-slots-v1";
const SLOT_COUNT = 20;

function readSlots() {
  try {
    const arr = JSON.parse(localStorage.getItem(SLOT_KEY) ?? "[]");
    return Array.from({ length: SLOT_COUNT }, (_, i) => arr[i] ?? null);
  } catch (err) {
    console.warn("저장 슬롯 읽기 실패", err);
    return Array(SLOT_COUNT).fill(null);
  }
}

function writeSlots(slots) {
  try {
    localStorage.setItem(SLOT_KEY, JSON.stringify(slots));
    if (typeof markLocalSaved === "function") markLocalSaved();
    return true;
  } catch (err) {
    console.warn("저장 슬롯 쓰기 실패", err);
    return false;
  }
}

function slotSummary(slot) {
  const d = gameDateForDay(slot.data.day);
  const saved = new Date(slot.savedAt);
  const savedText = `${saved.getMonth() + 1}/${saved.getDate()} ${pad2(saved.getHours())}:${pad2(saved.getMinutes())}`;
  return `Day ${slot.data.day} · ${d.getUTCMonth() + 1}월 ${d.getUTCDate()}일 ${WEEKDAY_LABELS[d.getUTCDay()]}요일 · 💰${slot.data.wallet}원 (저장 ${savedText})`;
}

function openSlotModal(mode) {
  const modal = document.getElementById("slot-modal");
  const list = document.getElementById("slot-list");
  const note = document.getElementById("slot-note");
  document.getElementById("slot-title").textContent = mode === "save" ? "💾 저장하기" : "📂 불러오기";
  note.textContent =
    mode === "save"
      ? state.dayRunning
        ? "일과가 진행 중일 때는 저장할 수 없어요. 하루를 마치고 저장해 주세요."
        : "저장할 칸을 고르세요. 이미 저장된 칸은 덮어씁니다."
      : state.dayRunning
      ? "일과가 진행 중일 때는 불러올 수 없어요."
      : "불러올 칸을 고르세요. 지금 진행 상황은 사라집니다(자동 저장분 제외).";
  list.innerHTML = "";
  readSlots().forEach((slot, i) => {
    const li = document.createElement("li");
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "slot-btn";
    btn.innerHTML = `<strong>${i + 1}</strong><span>${slot ? slotSummary(slot) : "— 빈 칸 —"}</span>`;
    btn.disabled = state.dayRunning || (mode === "load" && !slot);
    btn.addEventListener("click", () => {
      if (mode === "save") saveToSlot(i);
      else loadFromSlot(i);
    });
    li.appendChild(btn);
    list.appendChild(li);
  });
  modal.hidden = false;
}

function closeSlotModal() {
  document.getElementById("slot-modal").hidden = true;
  const panel = document.getElementById("transfer-panel");
  if (panel) panel.hidden = true;
}

function saveToSlot(i) {
  if (state.dayRunning) return;
  const slots = readSlots();
  if (slots[i] && !window.confirm(`${i + 1}번 칸에 덮어쓸까요?\n(${slotSummary(slots[i])})`)) return;
  slots[i] = { savedAt: Date.now(), data: JSON.parse(JSON.stringify(buildSaveData())) };
  if (writeSlots(slots)) {
    openSlotModal("save");
    document.getElementById("slot-note").textContent = `✅ ${i + 1}번 칸에 저장했어요.`;
  }
}

function loadFromSlot(i) {
  if (state.dayRunning) return;
  const slot = readSlots()[i];
  if (!slot) return;
  if (!window.confirm(`${i + 1}번 칸을 불러올까요?\n(${slotSummary(slot)})`)) return;
  applySaveData(JSON.parse(JSON.stringify(slot.data)));
  renderDayHeader();
  pruneWeekPlan();
  renderAcademies(state.academies, state.categoryMap);
  renderTimetable();
  renderStats(state.character);
  renderShop();
  saveGame();
  closeSlotModal();
  showView("home");
}

// ── 다른 기기로 옮기기: 진행 상황 + 20칸 저장을 파일/세이브 코드로 내보내고 가져온다 ──
// 코드 형식: "ROY2:" + base64(gzip(JSON)) — 압축을 못 하는 브라우저면 "ROY1:" + base64(JSON)
function bytesToBase64(bytes) {
  let bin = "";
  for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(bin);
}
function base64ToBytes(b64) {
  const bin = atob(b64.replace(/\s+/g, ""));
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}
async function makeTransferCode() {
  const payload = { app: "roymaker", v: 1, exportedAt: Date.now(), autosave: buildSaveData(), slots: readSlots() };
  const bytes = new TextEncoder().encode(JSON.stringify(payload));
  if (typeof CompressionStream === "function") {
    const zipped = new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(new CompressionStream("gzip"))).arrayBuffer());
    return `ROY2:${bytesToBase64(zipped)}`;
  }
  return `ROY1:${bytesToBase64(bytes)}`;
}
async function readTransferCode(code) {
  const text = String(code ?? "").trim();
  const m = text.match(/ROY([12]):([A-Za-z0-9+/=\s]+)/);
  if (!m) throw new Error("세이브 코드가 아니에요 (ROY로 시작해야 해요)");
  let bytes = base64ToBytes(m[2]);
  if (m[1] === "2") {
    if (typeof DecompressionStream !== "function") throw new Error("이 브라우저는 압축된 코드를 못 읽어요. 크롬 최신 버전으로 열어 주세요");
    bytes = new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
  }
  const payload = JSON.parse(new TextDecoder().decode(bytes));
  if (payload?.app !== "roymaker" || !payload.autosave || payload.autosave.version !== 2) throw new Error("이 게임의 세이브가 아니에요");
  return payload;
}
function applyTransfer(payload) {
  applySaveData(JSON.parse(JSON.stringify(payload.autosave)));
  if (Array.isArray(payload.slots)) writeSlots(payload.slots);
  renderDayHeader();
  pruneWeekPlan();
  renderAcademies(state.academies, state.categoryMap);
  renderTimetable();
  renderStats(state.character);
  renderShop();
  saveGame();
}
function setTransferMsg(text) {
  document.getElementById("transfer-panel").hidden = false;
  document.getElementById("transfer-msg").textContent = text;
}
function wireTransfer() {
  const panel = document.getElementById("transfer-panel");
  const codeEl = document.getElementById("transfer-code");
  if (!panel || !codeEl) return;
  document.getElementById("export-save-btn").addEventListener("click", async () => {
    if (state.dayRunning) return setTransferMsg("일과가 진행 중일 때는 내보낼 수 없어요. 하루를 마치고 해 주세요.");
    const code = await makeTransferCode();
    codeEl.value = code;
    // 파일로 내려받기
    const d = gameDateForDay(state.day);
    const blob = new Blob([code], { type: "text/plain" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `roymaker-save-day${state.day}-${d.getUTCFullYear()}${pad2(d.getUTCMonth() + 1)}${pad2(d.getUTCDate())}.txt`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
    let copied = false;
    try {
      await navigator.clipboard.writeText(code);
      copied = true;
    } catch (err) {
      // 클립보드를 못 쓰면 아래 칸에서 직접 복사
    }
    setTransferMsg(`✅ 세이브 파일을 내려받았어요${copied ? "(코드도 복사됨)" : ""}. 이 파일이나 아래 코드를 다른 기기로 보내서 "가져오기" 하세요.`);
  });
  document.getElementById("import-save-btn").addEventListener("click", () => {
    codeEl.value = "";
    setTransferMsg("받은 세이브 파일을 고르거나, 세이브 코드를 아래 칸에 붙여 넣고 \"이 코드로 가져오기\"를 누르세요.");
    codeEl.focus();
  });
  const doImport = async (code) => {
    if (state.dayRunning) return setTransferMsg("일과가 진행 중일 때는 가져올 수 없어요.");
    try {
      const payload = await readTransferCode(code);
      const when = new Date(payload.exportedAt);
      if (!window.confirm(`Day ${payload.autosave.day} 세이브(${when.getMonth() + 1}/${when.getDate()} ${pad2(when.getHours())}:${pad2(when.getMinutes())}에 내보냄)를 가져올까요?\n지금 이 기기의 진행 상황과 20칸 저장은 이걸로 바뀝니다.`)) return;
      applyTransfer(payload);
      openSlotModal("load");
      setTransferMsg(`✅ 가져왔어요! Day ${state.day}부터 이어서 할 수 있어요.`);
    } catch (err) {
      setTransferMsg(`⚠️ ${err.message || "가져오지 못했어요"}`);
    }
  };
  document.getElementById("transfer-apply").addEventListener("click", () => doImport(codeEl.value));
  document.getElementById("transfer-copy").addEventListener("click", async () => {
    if (!codeEl.value) codeEl.value = await makeTransferCode();
    codeEl.select();
    try {
      await navigator.clipboard.writeText(codeEl.value);
      setTransferMsg("📋 세이브 코드를 복사했어요. 메시지로 보내서 다른 기기에서 붙여 넣으세요.");
    } catch (err) {
      setTransferMsg("아래 코드를 길게 눌러 전체 선택 후 복사하세요.");
    }
  });
  document.getElementById("transfer-file").addEventListener("change", async (ev) => {
    const file = ev.target.files?.[0];
    ev.target.value = "";
    if (!file) return;
    const text = await file.text();
    codeEl.value = text.trim();
    doImport(text);
  });
}

function wireSlots() {
  wireTransfer();
  document.getElementById("save-btn").addEventListener("click", () => openSlotModal("save"));
  document.getElementById("load-btn").addEventListener("click", () => openSlotModal("load"));
  document.getElementById("slot-close").addEventListener("click", closeSlotModal);
  const modal = document.getElementById("slot-modal");
  modal.addEventListener("click", (ev) => {
    if (ev.target === modal) closeSlotModal();
  });
  window.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape" && !modal.hidden) closeSlotModal();
  });
}

// 여행 길이별 안내 문구
function travelNoteFor(days) {
  const span = days > 7 ? `다음주 일요일까지 ${days}일간` : `이번 주 ${days}일간`;
  return `여행을 가면 ${span}의 학교·학원·활동을 모두 쉬고 부모님과 함께 떠난다.`;
}

function openTravelModal() {
  const modal = document.getElementById("travel-modal");
  const list = document.getElementById("travel-list");
  const note = document.getElementById("travel-note");
  if (note) note.hidden = true; // 목록에서는 여행지 묶음마다 안내를 따로 보여준다
  list.innerHTML = "";
  const season = seasonForDay(state.day);
  ["near", "far"].forEach((category) => {
    const heading = document.createElement("h4");
    heading.className = "travel-group-heading";
    heading.textContent = category === "near" ? "가까운 여행지 (7일 · 월~일)" : "먼 여행지 (14일 · 월~다음 주 일요일)";
    list.appendChild(heading);
    const groupDays = (state.travel ?? []).find((d) => d.category === category)?.durationDays ?? (category === "near" ? 7 : 14);
    const groupNote = document.createElement("p");
    groupNote.className = "travel-group-note";
    groupNote.textContent = travelNoteFor(groupDays);
    list.appendChild(groupNote);
    const row = document.createElement("div");
    row.className = "travel-row";
    (state.travel ?? [])
      .filter((d) => d.category === category)
      .forEach((dest) => {
        const blocked = dest.blockedSeasons?.includes(season);
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "travel-dest-btn";
        btn.disabled = blocked;
        btn.innerHTML = `<span class="travel-dest-icon">${dest.icon}</span><span>${dest.name}</span>`;
        btn.title = blocked ? `지금(${SEASON_LABELS[season]})은 갈 수 없는 계절이에요` : `${dest.durationDays}일간 여행`;
        btn.addEventListener("click", () => showTravelConfirm(dest));
        row.appendChild(btn);
      });
    list.appendChild(row);
  });
  modal.hidden = false;
}

function closeTravelModal() {
  document.getElementById("travel-modal").hidden = true;
}

// 여행지를 누르면 브라우저 확인창 대신 여행 창 안에서 예/아니오를 묻는다
function showTravelConfirm(dest) {
  const list = document.getElementById("travel-list");
  list.innerHTML = "";
  const box = document.createElement("div");
  box.className = "travel-confirm";
  const icon = document.createElement("div");
  icon.className = "travel-confirm-icon";
  icon.textContent = dest.icon;
  const q = document.createElement("p");
  q.className = "travel-confirm-text";
  q.textContent = `${josa(dest.name, "으로/로")} ${dest.durationDays}일간 여행을 떠날까요?`;
  const sub = document.createElement("p");
  sub.className = "travel-confirm-sub";
  sub.textContent = travelNoteFor(dest.durationDays);
  const row = document.createElement("div");
  row.className = "travel-confirm-row";
  const yes = document.createElement("button");
  yes.type = "button";
  yes.className = "travel-confirm-yes";
  yes.textContent = "예, 떠날래요!";
  yes.addEventListener("click", () => {
    closeTravelModal();
    startTravel(dest);
  });
  const no = document.createElement("button");
  no.type = "button";
  no.className = "travel-confirm-no";
  no.textContent = "아니오";
  no.addEventListener("click", () => openTravelModal());
  row.append(yes, no);
  box.append(icon, q, sub, row);
  list.appendChild(box);
  yes.focus();
}

const TRAVEL_BG_FILENAMES = {
  austria: "travel_austria.webp",
  danang: "travel_danang.webp",
  germany: "travel_germany.webp",
  guam: "travel_guam.webp",
  iceland: "travel_icelands.webp",
  india: "travel_india.webp",
  italy: "travel_italy.webp",
  jeju: "travel_jeju.webp",
  madagascar: "travel_madagaskar.webp",
  osaka: "travel_osaka.webp",
  sapporo: "travel_sapporo.webp",
  shanghai: "travel_shanghai.webp",
  spain: "travel_spain.webp",
  greatbritain: "travel_uk.webp",
  usa: "travel_usa.webp",
  yangyang: "travel_yangyang.webp",
};

function showTravelBackdrop(destination) {
  const el = document.getElementById("travel-backdrop");
  const img = document.getElementById("travel-backdrop-img");
  const badge = document.getElementById("travel-backdrop-badge");
  document.body.classList.add("travel-fullscreen");
  syncMainBgm();
  if (!el) return;
  if (badge) badge.textContent = `${destination.icon ?? "✈️"} ${destination.name}`;
  if (img) {
    img.hidden = false;
    img.alt = `${destination.name} 여행 배경`;
    img.onerror = () => {
      img.hidden = true;
    };
    const file = TRAVEL_BG_FILENAMES[destination.id] ?? `travel_${destination.id}.webp`;
    img.src = `img/travel/${file}`;
  }
  el.hidden = false;
}

function hideTravelBackdrop() {
  document.body.classList.remove("travel-fullscreen");
  const el = document.getElementById("travel-backdrop");
  if (el) el.hidden = true;
  syncMainBgm();
}

function startTravel(destination) {
  if (state.dayRunning) return;
  state.dayRunning = true;
  document.getElementById("start-day-btn").disabled = true;
  document.getElementById("rest-day-btn")?.setAttribute("disabled", "");
  document.getElementById("travel-btn").disabled = true;
  syncRoomTravelButton();
  renderShop();
  showTravelBackdrop(destination);
  runTravel(destination);
}

function wireTravel() {
  const btn = document.getElementById("travel-btn");
  if (!btn) return;
  btn.addEventListener("click", () => {
    if (state.dayRunning) return;
    openTravelModal();
  });
  document.getElementById("travel-close").addEventListener("click", closeTravelModal);
  const modal = document.getElementById("travel-modal");
  modal.addEventListener("click", (ev) => {
    if (ev.target === modal) closeTravelModal();
  });
  window.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape" && !modal.hidden) closeTravelModal();
  });
}

function loadGame() {
  try {
    const raw = localStorage.getItem(SAVE_KEY);
    if (!raw) return false;
    const data = JSON.parse(raw);
    if (data.version !== 2) return false;
    applySaveData(data);
    return true;
  } catch (err) {
    console.warn("불러오기 실패", err);
    return false;
  }
}

function renderAcademies(academies, categoryMap) {
  const el = document.getElementById("academies");
  el.innerHTML = "";

  academies.forEach((academy) => {
    const category = categoryMap[academy.categoryId];
    const growthText = Object.entries(category.growth)
      .map(([stat, amount]) => `${STAT_LABELS[stat] ?? stat} +${amount}`)
      .join(" · ");
    const hoursText = academy.hours ? `운영 ${academy.hours.open}~${academy.hours.close}` : "운영시간 미정";
    const addressText = academy.address ?? "위치 미정";

    const li = document.createElement("li");
    li.innerHTML = `
      <span class="item-icon">${category.icon ?? "🏫"}</span>
      <span class="academy-body">
        <strong>${academy.name}</strong> (${category.label})<br>
        <span class="muted">${growthText} · ${hoursText} · ${addressText}</span>
      </span>
    `;

    if (academy.hours) {
      const body = li.querySelector(".academy-body");
      const regEl = document.createElement("div");
      regEl.className = "reg-row";

      const pending = state.registrations.pending[academy.id] ?? { days: [], startMin: clockToMinutes(academy.hours.open) };
      const open = clockToMinutes(academy.hours.open);
      const close = clockToMinutes(academy.hours.close);

      REG_WEEKDAYS.forEach((dow) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = `reg-day${pending.days.includes(dow) ? " on" : ""}`;
        btn.textContent = WEEKDAY_LABELS[dow];
        btn.setAttribute("aria-pressed", pending.days.includes(dow) ? "true" : "false");
        btn.addEventListener("click", () => {
          const days = pending.days.includes(dow) ? pending.days.filter((d) => d !== dow) : [...pending.days, dow].sort();
          state.registrations.pending[academy.id] = { days, startMin: pending.startMin };
          saveGame();
          renderAcademies(state.academies, state.categoryMap);
        });
        regEl.appendChild(btn);
      });

      const select = document.createElement("select");
      select.className = "reg-time";
      select.setAttribute("aria-label", `${academy.name} 수업 시작 시각`);
      for (let m = open; m + ACADEMY_LESSON_MIN <= close; m += 60) {
        const opt = document.createElement("option");
        opt.value = String(m);
        opt.textContent = minutesToClock(m);
        opt.selected = m === pending.startMin;
        select.appendChild(opt);
      }
      select.addEventListener("change", () => {
        state.registrations.pending[academy.id] = { days: pending.days, startMin: Number(select.value) };
        saveGame();
        renderAcademies(state.academies, state.categoryMap);
      });
      regEl.appendChild(select);

      const active = state.registrations.active[academy.id];
      const status = document.createElement("span");
      status.className = "muted reg-status";
      status.textContent = sameReg(active, state.registrations.pending[academy.id])
        ? `이번 주 등록: ${regSummary(active)}`
        : `이번 주: ${regSummary(active)} → 다음 주(월)부터: ${regSummary(state.registrations.pending[academy.id])}`;
      regEl.appendChild(status);

      body.appendChild(regEl);
    }
    el.appendChild(li);
  });
}

// "📅 학원일정 등록하기" — 학원정보에서 고른 요일·시각을 월요일까지 기다리지 않고 바로 이번 주에 적용하고,
// 오늘부터 이번 주 금요일까지 남은 날의 시간표에 학원 수업을 한 번에 넣는다(겹치는 시간은 건너뜀)
function applyAcademyScheduleThisWeek() {
  const note = document.getElementById("academy-apply-note");
  const say = (text) => {
    if (!note) return;
    note.textContent = text;
    note.hidden = false;
  };
  if (state.dayRunning) return say("일과가 진행 중일 때는 등록할 수 없어요. 하루를 마치고 해 주세요.");
  state.registrations.active = JSON.parse(JSON.stringify(state.registrations.pending));
  const dowToday = weekdayOf(state.day);
  if (dowToday < 1 || dowToday > 5) {
    saveGame();
    renderAcademies(state.academies, state.categoryMap);
    return say("오늘은 주말이라 이번 주에 남은 학원 날이 없어요. 다음 주 월요일부터 이 일정대로 들어가요.");
  }
  let added = 0;
  let skipped = 0;
  let days = 0;
  for (let d = state.day; weekdayOf(d) >= 1 && weekdayOf(d) <= 5 && d - state.day < 5; d++) {
    days += 1;
    const dow = weekdayOf(d);
    // 예전에 등록 일정으로 들어간 학원 칸은 지우고 새 일정으로 다시 넣는다(직접 끌어다 놓은 칸은 그대로)
    const plan = planFor(d).filter((b) => !(b.kind === "academy" && String(b.id).endsWith("-reg")));
    Object.entries(state.registrations.active).forEach(([academyId, reg]) => {
      if (!reg.days.includes(dow)) return;
      const startMin = reg.startMin;
      const endMin = startMin + ACADEMY_LESSON_MIN;
      if (plan.some((b) => rangesOverlap(b.startMin, b.endMin, startMin, endMin))) {
        skipped += 1;
        return;
      }
      plan.push({ id: `academy-${academyId}-reg`, kind: "academy", academyId, startMin, endMin });
      added += 1;
    });
    state.weekPlan[d] = plan.sort((a, b) => a.startMin - b.startMin);
  }
  saveGame();
  renderAcademies(state.academies, state.categoryMap);
  renderTimetable();
  say(
    added || skipped
      ? `✅ 이번 주 남은 ${days}일(오늘~금요일)에 학원 수업 ${added}개를 넣었어요.${skipped ? ` 다른 일정과 시간이 겹쳐서 ${skipped}개는 못 넣었어요.` : ""} 주간 일정에서 확인해 보세요.`
      : "학원정보에서 다니고 싶은 요일과 시각을 먼저 골라 주세요. 고른 일정이 이번 주 남은 날에 바로 들어가요."
  );
}

// 배고프거나(배고픔 ≥ 70) 지치면(기력 ≤ 20) 능력치 성장이 절반으로 줄어든다
function growthMultiplier() {
  const c = state.character.condition;
  return c.hunger >= HIGH_HUNGER || c.staminaNow <= LOW_ENERGY ? 0.5 : 1;
}

const STUDY_STAT_KEYS = new Set(STAT_GROUPS.find((g) => g.id === "study")?.stats ?? []);
const SOCIAL_STAT_KEYS = new Set(
  (STAT_GROUPS.find((g) => g.id === "character")?.stats ?? []).filter((k) => !NEGATIVE_STATS.has(k))
);

function getActiveBuffs() {
  const today = state.day ?? 1;
  if (!Array.isArray(state.activeBuffs)) state.activeBuffs = [];
  state.activeBuffs = state.activeBuffs.filter((b) => b && Number.isFinite(b.expiresDay) && b.expiresDay >= today);
  return state.activeBuffs;
}

function getMoveSpeedBuff() {
  const buffs = getActiveBuffs();
  let best = 0;
  buffs.forEach((b) => {
    if (b.type === "move_stamina" && Number(b.value) > best) best = Number(b.value);
  });
  return best;
}
window.getMoveSpeedBuff = getMoveSpeedBuff;

function activateItemBuff(item) {
  if (!item?.buff) return null;
  const dur = Math.max(1, Number(item.buff.durationDays ?? 1));
  const expiresDay = (state.day ?? 1) + dur - 1;
  const list = getActiveBuffs();
  const existing = list.find((b) => b.itemId === item.id || b.type === item.buff.type);
  const entry = {
    id: `${item.id}_${Date.now()}`,
    itemId: item.id,
    name: item.name,
    icon: item.icon ?? "✨",
    type: item.buff.type,
    value: Number(item.buff.value ?? 0),
    staminaSave: Number(item.buff.staminaSave ?? 0),
    label: item.buff.label || item.description || item.name,
    expiresDay,
  };
  if (existing) {
    // 같은 계열 버프가 있으면 더 강한 효과 또는 더 긴 기간으로 갱신
    if (entry.value >= existing.value) {
      Object.assign(existing, entry, { expiresDay: Math.max(existing.expiresDay, expiresDay) });
    } else {
      existing.expiresDay = Math.max(existing.expiresDay, expiresDay);
    }
    return existing;
  }
  list.push(entry);
  return entry;
}

function buffRemainText(expiresDay) {
  const left = Math.max(1, (expiresDay ?? state.day) - (state.day ?? 1) + 1);
  return left <= 1 ? "오늘까지" : `${left}일간`;
}

function renderActiveBuffsBar() {
  const bar = document.getElementById("active-buffs-bar");
  if (!bar) return;
  const buffs = getActiveBuffs();
  if (!buffs.length) {
    bar.hidden = true;
    bar.innerHTML = "";
    return;
  }
  bar.hidden = false;
  bar.innerHTML = buffs
    .map(
      (b) =>
        `<span class="active-buff-pill" title="${b.name}: ${b.label} (${buffRemainText(b.expiresDay)})">${b.icon} ${b.label} · ${buffRemainText(b.expiresDay)}</span>`
    )
    .join("");
}

function itemEffectSummary(item) {
  const parts = [];
  const eff = item?.effect && Object.keys(item.effect).length ? signedEffectText(item.effect) : "";
  if (eff) parts.push(eff);
  if (item?.buff?.label) {
    const d = Math.max(1, Number(item.buff.durationDays ?? 1));
    parts.push(`✨ ${item.buff.label} (${d === 1 ? "오늘" : `${d}일`})`);
  }
  return parts.join(" · ");
}

function useInventoryItem(item, { fromBag = true } = {}) {
  if (!item || !state.character) return null;
  if (fromBag) {
    const idx = state.ownedItems.indexOf(item.id);
    if (idx < 0) return null;
    state.ownedItems.splice(idx, 1);
  }
  const applied = item.effect && Object.keys(item.effect).length
    ? applyEffect(item.effect, { modifier: false, skipBuffs: true })
    : {};
  const buff = item.buff ? activateItemBuff(item) : null;
  renderStats(state.character);
  renderShop();
  saveGame();
  const effSummary = [];
  const appliedStr = signedEffectText(applied);
  if (appliedStr) effSummary.push(appliedStr);
  if (buff) effSummary.push(`✨ ${buff.label} (${buffRemainText(buff.expiresDay)})`);
  const summaryText = effSummary.join(" · ");
  logLine(`${item.icon ?? "🎁"} ${item.name} 사용${summaryText ? ` (${summaryText})` : ""}`);
  diary(`${josa(item.name, "을/를")} 사용했다.${buff ? ` (${buff.label})` : ""}`);
  return { applied, buff, summaryText };
}

// 효과를 적용하고 실제로 적용된 값을 돌려준다 (로그는 이 값으로 찍는다)
function applyEffect(effect, { modifier = true, skipBuffs = false } = {}) {
  const mult = modifier ? growthMultiplier() : 1;
  const buffs = skipBuffs ? [] : getActiveBuffs();
  let stressShield = 0;
  let staminaSave = 0;
  let walletBonus = 0;
  let allGrowth = 0;
  let studyGrowth = 0;
  let socialGrowth = 0;
  buffs.forEach((b) => {
    if (b.type === "stress_shield") stressShield = Math.max(stressShield, b.value || 0);
    if (b.type === "move_stamina") staminaSave = Math.max(staminaSave, b.staminaSave || 0);
    if (b.type === "wallet_bonus") walletBonus = Math.max(walletBonus, b.value || 0);
    if (b.type === "all_growth") allGrowth = Math.max(allGrowth, b.value || 0);
    if (b.type === "study_growth") studyGrowth = Math.max(studyGrowth, b.value || 0);
    if (b.type === "social_growth") socialGrowth = Math.max(socialGrowth, b.value || 0);
  });

  const applied = {};
  let halved = false;
  Object.entries(effect).forEach(([key, amount]) => {
    if (key === "wallet") {
      let delta = amount;
      if (modifier && amount > 0 && walletBonus > 0) {
        delta = Math.round((amount * (1 + walletBonus)) / 10) * 10;
      }
      state.character.wallet = Math.max(0, state.character.wallet + delta);
      applied[key] = delta;
    } else if (key === "hunger" || key === "staminaNow" || key === "stress") {
      let delta = amount;
      if (key === "stress" && amount > 0 && stressShield > 0) {
        delta = Math.max(1, Math.round(amount * (1 - stressShield)));
      } else if (key === "staminaNow" && amount < 0 && staminaSave > 0) {
        delta = Math.min(-1, Math.round(amount * (1 - staminaSave)));
      }
      state.character.condition[key] = Math.min(100, Math.max(0, state.character.condition[key] + delta));
      applied[key] = delta;
    } else {
      let gain = amount;
      if (amount > 0 && !NEGATIVE_STATS.has(key)) {
        let totalMult = mult;
        if (modifier) {
          let bonus = allGrowth;
          if (STUDY_STAT_KEYS.has(key)) bonus = Math.max(bonus, studyGrowth);
          if (SOCIAL_STAT_KEYS.has(key)) bonus = Math.max(bonus, socialGrowth);
          totalMult *= 1 + bonus;
        }
        if (totalMult !== 1) {
          // 확률 반올림: +1에 1.5배면 50% 확률로 +2, 0.5배면 50% 확률로 0
          const scaled = amount * totalMult;
          gain = Math.floor(scaled) + (Math.random() < scaled - Math.floor(scaled) ? 1 : 0);
          if (mult < 1 && gain < amount) halved = true;
        }
      }
      state.character.stats[key] = Math.min(100, Math.max(0, (state.character.stats[key] ?? 0) + gain));
      if (gain !== 0) applied[key] = gain;
    }
  });
  Object.defineProperty(applied, "halved", { value: halved, enumerable: false });
  return applied;
}

function appliedText(applied) {
  const text = signedEffectText(applied);
  if (!applied.halved) return text;
  return `${text ? `${text} · ` : ""}배고프거나 지쳐서 덜 자랐다`;
}

function effectText(effect) {
  return signedEffectText(effect);
}

function signedEffectText(effect) {
  return Object.entries(effect)
    .map(([key, amount]) => {
      const sign = amount >= 0 ? "+" : "";
      if (key === "wallet") return `용돈 ${sign}${amount}원`;
      const label = STAT_LABELS[key] ?? CONDITION_LABELS[key] ?? key;
      return `${label} ${sign}${amount}`;
    })
    .join(" · ");
}

function renderActivityInfo() {
  const el = document.getElementById("activities-info");
  el.innerHTML = "";

  state.activities.forEach((activity) => {
    const hoursText = activity.hours ? `운영 ${activity.hours.open}~${activity.hours.close}` : "시간 제한 없음";
    const locationText = activity.location === "home" ? "집" : activity.address ?? "위치 미정";

    const li = document.createElement("li");
    li.innerHTML = `
      <span class="item-icon">${activity.icon}</span>
      <span>
        <strong>${activity.name}</strong> (${activity.durationMin}분)<br>
        <span class="muted">${signedEffectText(activity.effect)} · ${locationText}${activity.location === "home" ? "" : ` · ${hoursText}`}</span>
      </span>
    `;
    el.appendChild(li);
  });
}

function showShopFeedback(text) {
  const el = document.getElementById("shop-feedback");
  if (!el) return;
  el.hidden = false;
  el.textContent = text;
}

function renderShop() {
  const el = document.getElementById("shop-items");
  if (!el) return;
  el.innerHTML = "";

  let hasAny = false;

  // 0) 현재 적용 중인 아이템 버프 효과
  const activeBuffs = getActiveBuffs();
  if (activeBuffs.length > 0) {
    hasAny = true;
    const head = document.createElement("li");
    head.className = "inv-section-title";
    head.textContent = "✨ 현재 적용 중인 아이템 효과";
    el.appendChild(head);

    activeBuffs.forEach((b) => {
      const li = document.createElement("li");
      li.className = "inv-buff-card";
      li.innerHTML = `
        <div class="item-row">
          <span class="item-icon">${b.icon ?? "✨"}</span>
          <span><strong>${b.name}</strong> <span class="store-tag buff">${buffRemainText(b.expiresDay)}</span><br><span class="muted">${b.label}</span></span>
        </div>
      `;
      el.appendChild(li);
    });
  }

  // 1) 보유 중인 소비·버프 아이템 (각 상점에서 구매한 아이템)
  const ownedIds = Array.isArray(state.ownedItems) ? state.ownedItems : [];
  if (ownedIds.length > 0) {
    const counts = {};
    ownedIds.forEach((id) => {
      counts[id] = (counts[id] ?? 0) + 1;
    });
    const ownedEntries = Object.entries(counts)
      .map(([id, count]) => ({ item: state.items.find((x) => x.id === id), count }))
      .filter((x) => x.item);

    if (ownedEntries.length > 0) {
      hasAny = true;
      const head = document.createElement("li");
      head.className = "inv-section-title";
      head.textContent = "🎒 사용 가능한 아이템";
      el.appendChild(head);

      ownedEntries.forEach(({ item, count }) => {
        const isBuff = item.useType === "buff" || !!item.buff;
        const li = document.createElement("li");
        if (isBuff) li.className = "inv-buff-card";
        const itemRow = document.createElement("div");
        itemRow.className = "item-row";
        const tagHtml = isBuff
          ? `<span class="store-tag buff">버프 ${Math.max(1, Number(item.buff?.durationDays ?? 1))}일</span>`
          : `<span class="store-tag instant">즉시</span>`;
        itemRow.innerHTML = `
          <span class="item-icon">${item.icon ?? "🎁"}</span>
          <span><strong>${item.name}</strong> × ${count} ${tagHtml}<br><span class="muted">${item.description} (${itemEffectSummary(item)})</span></span>
        `;

        const useBtn = document.createElement("button");
        useBtn.type = "button";
        useBtn.className = "shop-buy-btn";
        useBtn.textContent = isBuff ? "효과 발동" : "사용";
        useBtn.disabled = !!state.dayRunning;
        useBtn.addEventListener("click", () => {
          if (state.dayRunning) return;
          const res = useInventoryItem(item, { fromBag: true });
          if (res) {
            showShopFeedback(`${item.icon ?? ""} ${item.name}을(를) 사용했다!${res.summaryText ? ` (${res.summaryText})` : ""}`);
          }
        });

        li.append(itemRow, useBtn);
        el.appendChild(li);
      });
    }
  }

  // 2) 보유 중인 옷 · 코디 아이템 (착용/벗기)
  const ownedClothIds = new Set(state.wardrobe?.owned ?? []);
  const ownedClothes = (state.clothing ?? []).filter(
    (c) => ownedClothIds.has(c.id) || (typeof ownsClothing === "function" && ownsClothing(c))
  );
  if (ownedClothes.length > 0) {
    hasAny = true;
    const head = document.createElement("li");
    head.className = "inv-section-title";
    head.textContent = "👕 보유 중인 옷 · 액세서리";
    el.appendChild(head);

    ownedClothes.forEach((item) => {
      const worn = state.wardrobe?.equipped?.[item.slot] === item.id;
      const li = document.createElement("li");
      const row = document.createElement("div");
      row.className = "item-row";
      const icon = (typeof WARDROBE_SLOTS !== "undefined"
        ? WARDROBE_SLOTS.find((s) => s.id === item.slot)?.label.split(" ")[0]
        : null) ?? "👕";
      const eff = Object.keys(item.effect ?? {}).length ? ` (${signedEffectText(item.effect)})` : "";
      row.innerHTML = `<span class="item-icon">${icon}</span><span><strong></strong>${worn ? " · 착용 중" : ""}<br><span class="muted"></span></span>`;
      row.querySelector("strong").textContent = item.name;
      row.querySelector(".muted").textContent = `${item.description ?? ""}${eff}`;

      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "shop-buy-btn";
      btn.textContent = worn ? "벗기" : "착용";
      btn.disabled = !!state.dayRunning;
      btn.addEventListener("click", () => {
        if (state.dayRunning) return;
        if (typeof equipClothing === "function") equipClothing(item.id);
        renderShop();
        showShopFeedback(worn ? `${icon} ${item.name}을(를) 벗었어요.` : `${icon} ${item.name}을(를) 착용했어요!`);
      });
      li.append(row, btn);
      el.appendChild(li);
    });
  }

  // 3) 보유 중인 방 꾸미기 아이템 (배치/숨기기)
  const decorOwned = state.collection?.decor?.owned ?? [];
  const decorHidden = state.collection?.decor?.hidden ?? [];
  const decorDefs = window.COLL?.defs?.decor ?? [];
  const ownedDecor = decorOwned
    .map((id) => decorDefs.find((d) => d.id === id))
    .filter(Boolean);
  if (ownedDecor.length > 0) {
    hasAny = true;
    const head = document.createElement("li");
    head.className = "inv-section-title";
    head.textContent = "🛋️ 보유 중인 방 꾸미기";
    el.appendChild(head);

    ownedDecor.forEach((d) => {
      const hidden = decorHidden.includes(d.id);
      const li = document.createElement("li");
      const row = document.createElement("div");
      row.className = "item-row";
      row.innerHTML = `<span class="item-icon">${d.icon ?? "🎁"}</span><span><strong>${d.name}</strong>${hidden ? "" : " · 배치 중"}<br><span class="muted">${d.spot === "hat" ? "로이가 방에서 써요" : "내 방 장식"}</span></span>`;

      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "shop-buy-btn";
      btn.textContent = hidden ? "배치" : "치우기";
      btn.disabled = !!state.dayRunning;
      btn.addEventListener("click", () => {
        if (state.dayRunning) return;
        const arr = state.collection.decor.hidden;
        const idx = arr.indexOf(d.id);
        if (idx >= 0) arr.splice(idx, 1);
        else arr.push(d.id);
        window.renderRoomDecor?.();
        saveGame();
        renderShop();
        showShopFeedback(hidden ? `${d.icon ?? "🎁"} ${d.name}을(를) 내 방에 놓았어요.` : `${d.icon ?? "🎁"} ${d.name}을(를) 잠시 치웠어요.`);
      });
      li.append(row, btn);
      el.appendChild(li);
    });
  }

  if (!hasAny) {
    const empty = document.createElement("li");
    empty.className = "inv-empty-note";
    empty.textContent = "아직 가지고 있는 아이템이 없어요. 외출해서 동네 상점에서 아이템을 구매해 보세요!";
    el.appendChild(empty);
  }

  // 4) 동네 상점 안내 (현재 방문 가능한 상점 & 오픈 예정 상점)
  const activeShops = state.shops ?? [];
  const plannedShops = state.shopData?.plannedShops ?? [];
  if (activeShops.length > 0) {
    const guide = document.createElement("li");
    guide.className = "inv-shop-guide";
    const shopNames = activeShops.map((s) => `${s.icon ?? "🏪"} ${s.name}`).join(" · ");
    const plannedNames = plannedShops.map((s) => s.name).join(" · ");
    guide.innerHTML = `
      <div><strong>🗺️ 거리 모험에서 찾아갈 수 있는 상점</strong></div>
      <div>${shopNames}</div>
      ${plannedNames ? `<div style="margin-top:4px;"><strong>🚧 오픈 예정</strong>: ${plannedNames}</div>` : ""}
    `;
    el.appendChild(guide);
  }
}

function minutesToRow(min) {
  return (min - DAY_TIMELINE_START_MIN) / ROW_MIN;
}

function rowToMinutes(row) {
  return DAY_TIMELINE_START_MIN + row * ROW_MIN;
}

function rangesOverlap(aStart, aEnd, bStart, bEnd) {
  return aStart < bEnd && bStart < aEnd;
}

// ── 주간 계획 ──
function planFor(day) {
  if (!state.weekPlan[day]) state.weekPlan[day] = buildDefaultBlocks(day);
  return state.weekPlan[day];
}

// 평일이면 이번 주 월~금 5칸, 주말이면 오늘 하루만
function plannerDays() {
  const dow = weekdayOf(state.day);
  if (dow >= 1 && dow <= 5) {
    const monday = state.day - (dow - 1);
    return [0, 1, 2, 3, 4].map((i) => monday + i);
  }
  return [state.day];
}

function isDayEditable(day) {
  return !state.dayRunning && day >= state.day;
}

function pruneWeekPlan() {
  const first = plannerDays()[0];
  Object.keys(state.weekPlan).forEach((key) => {
    if (Number(key) < first) delete state.weekPlan[key];
  });
}

function dayHeaderInfo(day) {
  const date = gameDateForDay(day);
  const key = gameDateKey(date);
  const holiday = state.holidays?.find((h) => h.date === key);
  const vacation = vacationOf(day);
  return {
    title: `${WEEKDAY_LABELS[date.getUTCDay()]} ${date.getUTCMonth() + 1}/${date.getUTCDate()}`,
    tag: holiday ? holiday.name : vacation ? vacation.name : null,
  };
}

// 포인터 아래의 요일 칸과 시간 줄
function cellFromPoint(clientX, clientY) {
  const wrap = document.getElementById("timetable-wrap").getBoundingClientRect();
  if (clientX < wrap.left || clientX > wrap.right || clientY < wrap.top || clientY > wrap.bottom) return null;
  for (const col of document.querySelectorAll("#timetable .tt-col")) {
    const r = col.getBoundingClientRect();
    if (clientX >= r.left && clientX <= r.right && clientY >= r.top && clientY <= r.bottom) {
      const row = Math.min(Math.max(Math.floor((clientY - r.top) / ROW_PX), 0), TOTAL_ROWS - 1);
      return { day: Number(col.dataset.day), col, row };
    }
  }
  return null;
}

function flashReject() {
  const el = document.getElementById("timetable-wrap");
  el.classList.add("tt-reject");
  setTimeout(() => el.classList.remove("tt-reject"), 350);
}

function rangeConflicts(day, range) {
  return range.invalid || planFor(day).some((b) => rangesOverlap(b.startMin, b.endMin, range.startMin, range.endMin));
}

let previewEl = null;
function updatePreview(hit) {
  clearPreview();
  if (!hit) return;
  const { range, col, day } = hit;
  const bad = rangeConflicts(day, range);
  previewEl = document.createElement("div");
  previewEl.className = `tt-preview ${bad ? "tt-preview-bad" : "tt-preview-ok"}`;
  previewEl.style.top = `${minutesToRow(range.startMin) * ROW_PX}px`;
  previewEl.style.height = `${(minutesToRow(range.endMin) - minutesToRow(range.startMin)) * ROW_PX}px`;
  col.appendChild(previewEl);
}
function clearPreview() {
  if (previewEl) {
    previewEl.remove();
    previewEl = null;
  }
}

function moveGhostTo(el, x, y) {
  el.style.left = `${x}px`;
  el.style.top = `${y}px`;
}

function makeDraggable(chipEl, spec) {
  chipEl.addEventListener("pointerdown", (event) => {
    if (state.dayRunning) return;
    event.preventDefault();

    const ghost = chipEl.cloneNode(true);
    ghost.classList.add("drag-ghost");
    document.body.appendChild(ghost);
    moveGhostTo(ghost, event.clientX, event.clientY);

    function hitTest(clientX, clientY) {
      const cell = cellFromPoint(clientX, clientY);
      if (!cell) return null;
      const range = rangeForSpec(spec, rowToMinutes(cell.row), cell.day);
      if (!range) return null;
      if (!isDayEditable(cell.day)) range.invalid = true;
      return { ...cell, range };
    }

    function onMove(ev) {
      moveGhostTo(ghost, ev.clientX, ev.clientY);
      updatePreview(hitTest(ev.clientX, ev.clientY));
    }

    function onUp(ev) {
      window.removeEventListener("pointermove", onMove);
      window.removeEventListener("pointerup", onUp);
      ghost.remove();
      clearPreview();

      const hit = hitTest(ev.clientX, ev.clientY);
      if (!hit) return;
      if (rangeConflicts(hit.day, hit.range)) {
        flashReject();
        return;
      }
      const plan = planFor(hit.day);
      plan.push({
        id: spec.kind === "school" ? "school" : `${spec.kind}-${spec.academyId ?? spec.activityId ?? spec.careSlot ?? "x"}-${Date.now()}`,
        kind: spec.kind,
        academyId: spec.academyId,
        activityId: spec.activityId,
        courseId: spec.kind === "afterschool" ? state.ui.afterschoolCourse : undefined,
        careSlot: spec.careSlot,
        programId: spec.kind === "care" && spec.careSlot !== "morning" ? state.ui.careProgram : undefined,
        startMin: hit.range.startMin,
        endMin: hit.range.endMin,
      });
      plan.sort((x, y) => x.startMin - y.startMin);
      saveGame();
      renderTimetable();
    }

    window.addEventListener("pointermove", onMove);
    window.addEventListener("pointerup", onUp);
  });
}

function careSlotById(id) {
  return state.neulbom?.slots.find((slot) => slot.id === id);
}

function careProgramById(id) {
  for (const group of state.neulbom?.programs ?? []) {
    const item = group.items.find((i) => i.id === id);
    if (item) return { ...item, groupLabel: group.label };
  }
  return null;
}

function afterschoolCourseById(id) {
  return state.afterschoolCourses.find((c) => c.id === id) ?? null;
}

// 팔레트 항목을 그 날(day)의 rowStartMin에 떨어뜨렸을 때의 시간 범위. invalid면 놓을 수 없다.
function rangeForSpec(spec, rowStartMin, day) {
  const vacation = vacationOf(day);
  const weekday = isWeekday(day);
  if (spec.kind === "school") return { ...schoolTimesFor(day), invalid: !!vacation || !weekday };
  if (spec.kind === "afterschool") {
    const t = afterschoolTimesFor(day);
    return { startMin: t.startMin, endMin: t.endMin, invalid: !weekday || !!vacation };
  }
  if (spec.kind === "care") {
    const slot = careSlotById(spec.careSlot);
    const dayOk = slot.vacationOnly ? weekday && !!vacation : weekday && !vacation;
    let endMin = clockToMinutes(slot.end);
    let startMin;
    if (slot.start) {
      startMin = clockToMinutes(slot.start);
    } else {
      // 오후돌봄: 정규수업/방과후교육이 끝나는 시각에 맞춰 시작
      const plan = planFor(day);
      const schoolish = plan.filter((b) => b.kind === "school" || b.kind === "afterschool");
      startMin = schoolish.length ? Math.max(...schoolish.map((b) => b.endMin)) : rowStartMin;
      // 뒤에 학원 등 다른 일정이 있으면 그 전까지만 돌봄
      const nextStarts = plan.map((b) => b.startMin).filter((m) => m >= startMin);
      if (nextStarts.length) endMin = Math.min(endMin, ...nextStarts);
    }
    return { startMin, endMin, invalid: !dayOk || startMin >= endMin };
  }
  const durationMin = spec.kind === "activity" ? spec.durationMin : ACADEMY_LESSON_MIN;
  const startMin = rowStartMin;
  const endMin = startMin + durationMin;
  if (endMin > DAY_TIMELINE_END_MIN) return null;
  const place =
    spec.kind === "academy"
      ? state.academies.find((a) => a.id === spec.academyId)
      : state.activities.find((a) => a.id === spec.activityId);
  const hours = place?.hours;
  const outsideHours = !!hours && (startMin < clockToMinutes(hours.open) || endMin > clockToMinutes(hours.close));
  return { startMin, endMin, invalid: outsideHours };
}

function createChip(icon, label, spec, extraClass, tooltip = "") {
  const chip = document.createElement("div");
  chip.className = `chip${extraClass ? ` ${extraClass}` : ""}`;
  chip.innerHTML = `<span class="chip-icon">${icon}</span><span class="chip-label">${label}</span>`;
  if (tooltip) chip.title = tooltip;
  makeDraggable(chip, spec);
  return chip;
}

function paletteGroup(parent, title) {
  const group = document.createElement("div");
  group.className = "palette-group";
  const h = document.createElement("p");
  h.className = "palette-title";
  h.textContent = title;
  group.appendChild(h);
  const row = document.createElement("div");
  row.className = "chip-row";
  group.appendChild(row);
  parent.appendChild(group);
  return { group, row };
}

function paletteSelect(label, groups, selected, onChange) {
  const wrap = document.createElement("label");
  wrap.className = "palette-select";
  wrap.textContent = `${label} `;
  const select = document.createElement("select");
  groups.forEach((g) => {
    const og = document.createElement("optgroup");
    og.label = g.label;
    g.items.forEach((item) => {
      const opt = document.createElement("option");
      opt.value = item.id;
      opt.textContent = `${item.icon ? `${item.icon} ` : ""}${item.name}`;
      opt.title = item.description ?? "";
      opt.selected = item.id === selected;
      og.appendChild(opt);
    });
    select.appendChild(og);
  });
  select.addEventListener("change", () => onChange(select.value));
  wrap.appendChild(select);
  return wrap;
}

function renderPalette() {
  const el = document.getElementById("schedule-palette");
  if (!el) return;
  el.innerHTML = "";

  const filter = state.ui.paletteFilter ?? null;
  document.querySelectorAll("#schedule-filter-bar .schedule-filter-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.filter === filter);
  });

  if (!filter) {
    el.hidden = true;
    return;
  }
  el.hidden = false;

  const days = plannerDays();
  const schoolDays = days.filter((d) => isWeekday(d) && !vacationOf(d));
  const vacationDays = days.filter((d) => isWeekday(d) && vacationOf(d));

  if (filter === "school" || filter === "all") {
    const school = paletteGroup(el, "🏫 학교 수업");

    if (days.some((d) => isWeekday(d) && !vacationOf(d))) {
      school.row.appendChild(
        createChip(SCHOOL_ICON, "정규수업", { kind: "school" }, "chip-school", "08:30 등교 (08:50 넘으면 지각)\n월·금 12:50 하교 / 화·수·목 13:40 하교")
      );
    }

    if (schoolDays.length) {
      const course = afterschoolCourseById(state.ui.afterschoolCourse);
      school.row.appendChild(
        createChip(
          course?.icon ?? "🎒",
          "방과후 수업",
          { kind: "afterschool" },
          "chip-afterschool",
          `${course?.name ?? ""}\n마지막 수업 20분 뒤 시작 · 40분 + 10분 휴식 + 40분\n${course ? signedEffectText(course.growth) : ""}`
        )
      );
    }

    const careSlots = (state.neulbom?.slots ?? []).filter((slot) => (slot.vacationOnly ? vacationDays.length : schoolDays.length));
    careSlots.forEach((slot) => {
      const timeText = slot.start ? `${slot.start}–${slot.end}` : `~${slot.end}`;
      school.row.appendChild(
        createChip(slot.icon, slot.name, { kind: "care", careSlot: slot.id }, "chip-care", `${timeText}\n${slot.description ?? ""}`)
      );
    });

    if (schoolDays.length || vacationDays.length) {
      const opts = document.createElement("div");
      opts.className = "palette-options";
      if (schoolDays.length && state.afterschoolCourses.length) {
        opts.appendChild(
          paletteSelect(
            "방과후 과목",
            (state.afterschoolGroups ?? []).map((g) => ({ label: g.label, items: g.courses })),
            state.ui.afterschoolCourse,
            (value) => {
              state.ui.afterschoolCourse = value;
              renderPalette();
            }
          )
        );
      }
      if (careSlots.length && state.neulbom) {
        opts.appendChild(
          paletteSelect("늘봄 프로그램", state.neulbom.programs, state.ui.careProgram, (value) => {
            state.ui.careProgram = value;
          })
        );
      }
      school.group.appendChild(opts);
    }
  }

  if (filter === "academy" || filter === "all") {
    const acads = paletteGroup(el, "🏢 학원 수업 — 등록하지 않아도 운영시간 안이면 언제든 수업을 듣는다. 각 수업은 60분 진행한다.");
    state.academies
      .filter((a) => a.location.etaMinFromHome != null)
      .forEach((academy) => {
        const category = state.categoryMap[academy.categoryId];
        const hoursText = academy.hours ? `운영 ${academy.hours.open}~${academy.hours.close}` : "운영시간 미정";
        acads.row.appendChild(
          createChip(
            category.icon ?? "🏫",
            academy.name,
            { kind: "academy", academyId: academy.id },
            "chip-academy",
            `${category.label} · 수업 ${ACADEMY_LESSON_MIN}분\n${hoursText}\n${signedEffectText(category.growth)}`
          )
        );
      });
  }

  if (filter === "activity" || filter === "all") {
    const acts = paletteGroup(el, "🧹 개인 활동");
    state.activities.forEach((activity) => {
      const hoursText = activity.hours ? `\n운영 ${activity.hours.open}~${activity.hours.close}` : "";
      acts.row.appendChild(
        createChip(
          activity.icon,
          activity.name,
          { kind: "activity", activityId: activity.id, durationMin: activity.durationMin },
          "chip-activity",
          `${activity.durationMin}분${hoursText}\n${signedEffectText(activity.effect)}`
        )
      );
    });
  }
}

function blockDisplay(block, day = state.day) {
  const dow = weekdayOf(day);
  if (block.kind === "school") return { icon: SCHOOL_ICON, label: "정규수업", cls: "tt-school" };
  if (block.kind === "afterschool") {
    const course = afterschoolCourseById(block.courseId);
    return { icon: course?.icon ?? "🎒", label: `방과후 · ${course?.name ?? "?"}`, cls: "tt-afterschool" };
  }
  if (block.kind === "care") {
    const slot = careSlotById(block.careSlot);
    const program = careProgramById(block.programId);
    return { icon: slot?.icon ?? "🏠", label: `${slot?.name ?? ""}${program ? ` · ${program.name}` : ""}`, cls: "tt-care" };
  }
  if (block.kind === "activity") {
    const activity = state.activities.find((a) => a.id === block.activityId);
    return { icon: activity.icon, label: activity.name, cls: "tt-activity" };
  }
  const academy = state.academies.find((a) => a.id === block.academyId);
  const inClass = academyClassOpen(academy, dow, block.startMin, block.endMin);
  return {
    icon: state.categoryMap[academy.categoryId]?.icon ?? "🏫",
    label: `${academy.name}${inClass ? " (수업)" : " (자율학습)"}`,
    cls: "tt-academy",
  };
}

function renderTimetable() {
  const el = document.getElementById("timetable");
  el.innerHTML = "";
  const days = plannerDays();
  el.style.setProperty("--tt-cols", days.length);
  el.classList.toggle("tt-week", days.length > 1);

  const head = document.createElement("div");
  head.className = "tt-head";
  head.appendChild(document.createElement("div"));
  days.forEach((day) => {
    const info = dayHeaderInfo(day);
    const h = document.createElement("div");
    h.className = `tt-day-head${day === state.day ? " today" : ""}${day < state.day ? " past" : ""}${info.tag ? " holiday" : ""}`;
    h.innerHTML = `<strong>${info.title}</strong>${day === state.day ? '<span class="tt-tag">오늘</span>' : ""}${
      info.tag ? `<span class="tt-tag">${info.tag}</span>` : ""
    }`;
    head.appendChild(h);
  });
  el.appendChild(head);

  const body = document.createElement("div");
  body.className = "tt-body";
  body.style.height = `${TOTAL_ROWS * ROW_PX}px`;

  const gutter = document.createElement("div");
  gutter.className = "tt-gutter";
  for (let row = 0; row <= TOTAL_ROWS; row += 2) {
    const label = document.createElement("span");
    label.style.top = `${row * ROW_PX}px`;
    label.textContent = minutesToClock(rowToMinutes(row));
    gutter.appendChild(label);
  }
  body.appendChild(gutter);

  days.forEach((day) => {
    const editable = isDayEditable(day);
    const col = document.createElement("div");
    col.className = `tt-col${day === state.day ? " today" : ""}${!editable ? " locked" : ""}`;
    col.dataset.day = String(day);

    planFor(day).forEach((block) => {
      const top = minutesToRow(block.startMin) * ROW_PX;
      const height = minutesToRow(block.endMin) * ROW_PX - top;
      const { icon, label, cls } = blockDisplay(block, day);
      const div = document.createElement("div");
      div.className = `tt-block ${cls}`;
      div.style.top = `${top}px`;
      div.style.height = `${height}px`;
      div.title = `${minutesToClock(block.startMin)}–${minutesToClock(block.endMin)} ${label}`;

      const span = document.createElement("span");
      span.className = "tt-label";
      span.innerHTML = `<span>${icon}</span><span>${minutesToClock(block.startMin)} ${label}</span>`;
      div.appendChild(span);

      if (editable) {
        const removeBtn = document.createElement("button");
        removeBtn.type = "button";
        removeBtn.className = "tt-remove";
        removeBtn.setAttribute("aria-label", "일정 삭제");
        removeBtn.textContent = "×";
        removeBtn.addEventListener("click", () => {
          if (!isDayEditable(day)) return;
          state.weekPlan[day] = planFor(day).filter((b) => b.id !== block.id);
          saveGame();
          renderTimetable();
        });
        div.appendChild(removeBtn);
      }
      col.appendChild(div);
    });
    body.appendChild(col);
  });
  el.appendChild(body);

  const note = document.getElementById("planner-note");
  if (note) {
    const dow = weekdayOf(state.day);
    note.textContent =
      dow === 1
        ? "월요일: 이번주 일정을 짜는 날이에요. 요일 칸에 항목을 끌어다 놓으세요."
        : dow >= 2 && dow <= 5
        ? "이번 주 계획대로 진행해요. 오늘과 남은 요일 일정은 아직 고칠 수 있어요(지난 요일은 잠김)."
        : "주말이에요 — 오늘 하루 일정만 짜요. 월요일이 되면 새 한 주 일정을 짭니다.";
  }
  document.getElementById("start-day-btn").textContent = `🚪 오늘(${WEEKDAY_LABELS[weekdayOf(state.day)]}) 외출하기`;
  const travelBtn = document.getElementById("travel-btn");
  if (travelBtn) travelBtn.hidden = weekdayOf(state.day) !== 1; // 여행은 월요일에만 떠날 수 있다
  syncRoomTravelButton();
  if (typeof renderHomeHub === "function") renderHomeHub();

  renderPalette();
  window.renderPlanForecast?.(); // 이번 주 계획의 예상 성장·스트레스·놀 시간(collection.js)
}

// ── 오늘의 일기 ──
// 받침 유무에 따라 조사 고르기: josa("떡볶이", "을/를") → "떡볶이를"
function josa(word, pair) {
  const [withBatchim, withoutBatchim] = pair.split("/");
  const core = String(word).replace(/\s*\([^)]*\)\s*$/, "").trim();
  const last = core.charCodeAt(core.length - 1);
  if (last >= 0xac00 && last <= 0xd7a3) {
    const jong = (last - 0xac00) % 28;
    if (pair === "으로/로") return `${word}${jong === 0 || jong === 8 ? "로" : "으로"}`;
    return `${word}${jong === 0 ? withoutBatchim : withBatchim}`;
  }
  return `${word}${withBatchim}(${withoutBatchim})`;
}

function diary(text) {
  state.diaryEntries.push(text);
}

const DIARY_WEATHER = ["☀️ 맑음", "⛅ 구름 조금", "☁️ 흐림", "🌧️ 비", "🌬️ 바람", "🌈 맑게 갬"];


function diaryClosing(character, gotSick) {
  const c = character.condition;
  if (gotSick) return "몸이 안 좋아서 오늘은 일찍 자야겠다. 내일은 꼭 나아야지.";
  if (c.stress >= 60) return "오늘은 정말 정말 피곤한 하루였다. 푹 자고 싶다.";
  if (c.stress <= 20) return "오늘도 즐거운 하루였다! 내일은 또 무슨 일이 생길까?";
  return "오늘 하루도 끝! 내일도 힘내자.";
}

function showDiary({ delta, gotSick }) {
  const overlay = document.getElementById("diary-overlay");
  const date = gameDateForDay(state.day);
  document.getElementById("diary-title").textContent = `[오늘의 일기] ${formatGameDate(date)}`;
  document.getElementById("diary-weather").textContent = `날씨: ${DIARY_WEATHER[(state.day * 7 + 3) % DIARY_WEATHER.length]}`;

  const body = document.getElementById("diary-body");
  body.innerHTML = "";
  const entries = state.diaryEntries.length ? state.diaryEntries : ["오늘은 별일 없이 조용히 지나갔다."];
  [...entries, diaryClosing(state.character, gotSick)].forEach((text) => {
    const p = document.createElement("p");
    p.textContent = text;
    body.appendChild(p);
  });

  const statsEl = document.getElementById("diary-stats");
  statsEl.innerHTML = "";
  const keys = Object.keys(delta);
  if (keys.length === 0) {
    statsEl.innerHTML = '<span class="diary-chip">능력치 변화 없음</span>';
  } else {
    keys.forEach((key) => {
      const d = delta[key];
      const good = NEGATIVE_STATS.has(key) ? d < 0 : d > 0;
      const chip = document.createElement("span");
      chip.className = `diary-chip ${good ? "up" : "down"}`;
      chip.textContent = `${STAT_ICONS[key] ?? ""} ${STAT_LABELS[key] ?? key} ${d > 0 ? "+" : ""}${d}`;
      statsEl.appendChild(chip);
    });
  }
  const c = state.character.condition;
  document.getElementById("diary-condition").textContent =
    `🍚 배고픔 ${c.hunger} · 🔋 기력 ${c.staminaNow} · 😵 스트레스 ${c.stress} · 💰 ${state.character.wallet}원`;

  overlay.hidden = false;
  overlay.scrollTop = 0;
  document.getElementById("sleep-btn").focus();
}

// 화면 전체가 어두워지며 문구(text)가 떴다가, 어두운 동안 duringDark()를 실행하고 다시 밝아진다
function screenFade(text, duringDark) {
  return new Promise((resolve) => {
    const fade = document.getElementById("sleep-fade");
    if (!fade) {
      Promise.resolve(duringDark?.()).then(resolve);
      return;
    }
    const label = fade.querySelector("span");
    if (label) label.textContent = text;
    fade.hidden = false;
    requestAnimationFrame(() => fade.classList.add("on"));
    setTimeout(async () => {
      await duringDark?.();
      fade.classList.remove("on");
      setTimeout(() => {
        fade.hidden = true;
        resolve();
      }, SLEEP_FADE_MS);
    }, SLEEP_FADE_MS + SLEEP_HOLD_MS);
  });
}

// 외출·귀가 등 짧은 화면 전환용 페이드(취침 페이드보다 빠르고 경쾌하게)
function quickFade(text, duringDark, { fadeMs = 320, holdMs = 240 } = {}) {
  return new Promise((resolve) => {
    const fade = document.getElementById("sleep-fade");
    if (!fade) {
      Promise.resolve(duringDark?.()).then(resolve);
      return;
    }
    const label = fade.querySelector("span");
    if (label) label.textContent = text;
    fade.hidden = false;
    requestAnimationFrame(() => fade.classList.add("on"));
    setTimeout(async () => {
      await duringDark?.();
      fade.classList.remove("on");
      setTimeout(() => {
        fade.hidden = true;
        resolve();
      }, fadeMs);
    }, fadeMs + holdMs);
  });
}

// 하루 일정 짤 때 "오늘은 아무것도 안 한다" — 일과를 건너뛰고 바로 하루를 마친 뒤 Zzz…로 다음 날
const REST_DAY_MESSAGE_MS = 1800;
async function restWholeDay() {
  if (state.dayRunning) return;
  state.dayRunning = true;
  const buttons = ["start-day-btn", "rest-day-btn", "travel-btn"].map((id) => document.getElementById(id)).filter(Boolean);
  buttons.forEach((b) => (b.disabled = true));
  syncRoomTravelButton();
  const statsAtStart = { ...state.character.stats };
  logLine("😴 오늘은 아무것도 안 하고 집에서 뒹굴뒹굴 쉬었다");
  applyEndOfDay(NO_SCHEDULE_STRESS_RECOVERY);
  state.lastDay = { day: state.day, delta: statDelta(statsAtStart, state.character.stats) };

  const fade = document.getElementById("sleep-fade");
  const label = fade.querySelector("span");
  if (label) label.textContent = "오늘은 아무것도 안 하고 하루가 끝났다…";
  fade.hidden = false;
  requestAnimationFrame(() => fade.classList.add("on"));
  await new Promise((r) => setTimeout(r, SLEEP_FADE_MS + REST_DAY_MESSAGE_MS));
  if (label) label.textContent = "Zzz…";
  await new Promise((r) => setTimeout(r, SLEEP_HOLD_MS + 600));
  advanceToNextDay();
  showView("home");
  window.scrollTo(0, 0);
  fade.classList.remove("on");
  await new Promise((r) => setTimeout(r, SLEEP_FADE_MS));
  fade.hidden = true;
  buttons.forEach((b) => (b.disabled = false));
  syncRoomTravelButton();
}

// 잠자기: 화면이 잠시 어두워졌다가 다음 날 일정 화면으로
function sleepAndAdvance() {
  const fade = document.getElementById("sleep-fade");
  const btn = document.getElementById("sleep-btn");
  btn.disabled = true;
  const label = fade.querySelector("span");
  if (label) label.textContent = "Zzz…";
  fade.hidden = false;
  requestAnimationFrame(() => fade.classList.add("on"));
  setTimeout(() => {
    document.getElementById("diary-overlay").hidden = true;
    advanceToNextDay();
    showView("home");
    window.scrollTo(0, 0);
    fade.classList.remove("on");
    setTimeout(() => {
      fade.hidden = true;
      btn.disabled = false;
    }, SLEEP_FADE_MS);
  }, SLEEP_FADE_MS + SLEEP_HOLD_MS);
}

function advanceToNextDay() {
  state.day += 1;
  recordStatSnapshot();
  renderDayHeader();

  // 월요일이 되면 지난주에 미리 등록해 둔 학원 일정이 이번 주 일정으로 확정된다
  if (weekdayOf(state.day) === 1) {
    state.registrations.active = JSON.parse(JSON.stringify(state.registrations.pending));
    logLine("📋 새 주가 시작됐다 — 미리 등록한 학원 일정이 이번 주에 적용된다");
    applyEffect({ wallet: WEEKLY_ALLOWANCE }, { modifier: false });
    renderStats(state.character);
    logLine(`💰 이번 주 용돈 ${WEEKLY_ALLOWANCE}원을 받았다 (잔액 ${state.character.wallet}원)`);
  }
  renderAcademies(state.academies, state.categoryMap);
  window.onCollectionNewDay?.(); // 주간 통지표·학년 마무리 엔딩·친구 생일(collection.js)

  pruneWeekPlan();
  renderTimetable();
  renderStats(state.character);
  saveGame();

  state.dayRunning = false;
  state.outdoors = false;
  state.worldBusy = false;
  state.dayInitializedDay = 0;
  ensureTodayInitialized();
  const startBtn = document.getElementById("start-day-btn");
  startBtn.disabled = false;
  document.getElementById("rest-day-btn")?.removeAttribute("disabled");
  renderShop();
  renderHomeHub();
}

function logLine(text) {
  const el = document.getElementById("day-log");
  const li = document.createElement("li");
  li.textContent = text;
  el.appendChild(li);
  el.scrollTop = el.scrollHeight;
}

function setStatus(text) {
  document.getElementById("day-status").textContent = text;
}

// ════════════════════════════════════════════════════════════════════════════
// ── 동네 친구 · 진로(꿈) · 앨범 ──
// 프린세스메이커식 육성에서 "숫자를 올린다"가 의미를 가지려면, 그 숫자가 아이의 사람 관계와
// 장래희망으로 드러나고 나중에 돌아볼 기록으로 남아야 한다. 이 세 가지를 한 묶음으로 둔다.
// ════════════════════════════════════════════════════════════════════════════

// 친구 초상화를 공용 PORTRAIT_SPECS에 등록한다(data/friends.json의 portrait 그대로).
function registerFriendPortraits() {
  if (typeof PORTRAIT_SPECS === "undefined") return;
  (state.friendDefs || []).forEach((f) => {
    PORTRAIT_SPECS[`friend_${f.id}`] = { name: f.name, ...(f.portrait || {}) };
  });
  // 예전 데이터(park_friends.json 등)가 쓰던 friend_1·friend_2는 실제 친구 둘에 이어 붙인다
  const list = state.friendDefs || [];
  if (list[0]) PORTRAIT_SPECS.friend_1 = { name: list[0].name, ...(list[0].portrait || {}) };
  if (list[3]) PORTRAIT_SPECS.friend_2 = { name: list[3].name, ...(list[3].portrait || {}) };
}
function friendById(id) {
  return (state.friendDefs || []).find((f) => f.id === id) || null;
}
// 연락처의 "같은 반 친구 1·2"를 실제 동네 친구들로 갈아 끼운다 — 친구는 data/friends.json 한 곳에만
// 적어 두고, 전화번호부는 거기서 만들어 쓴다(두 군데에 같은 이름을 적지 않게).
function applyFriendContacts(phone) {
  if (!phone || !Array.isArray(phone.contacts) || !(state.friendDefs || []).length) return;
  phone.contacts = phone.contacts.filter((c) => c.id !== "friend_1" && c.id !== "friend_2");
  const made = state.friendDefs.map((f) => ({
    id: `friend_${f.id}`,
    group: "친구",
    name: f.name,
    icon: f.icon ?? "🧒",
    lines: (f.phoneLines && f.phoneLines.length ? f.phoneLines : f.greetings) || ["안녕! 뭐 해?"],
    effect: { social: 1, stress: -2 },
    friendId: f.id,
  }));
  // 가족 바로 뒤, 기타 앞에 끼워 넣는다
  const firstOther = phone.contacts.findIndex((c) => c.group !== "가족");
  const at = firstOther < 0 ? phone.contacts.length : firstOther;
  phone.contacts.splice(at, 0, ...made);
}
// 호감도: 0~100. 60 이상이면 "친한 친구", 가장 높고 75 이상이면 단짝.
function friendAffinity(id) {
  return Math.max(0, Math.min(100, state.friends?.[id]?.affinity ?? 0));
}
const FRIEND_CLOSE_MIN = 60;
const BEST_FRIEND_MIN = 75;
function addFriendAffinity(id, amount) {
  if (!friendById(id)) return 0;
  if (!state.friends) state.friends = {};
  if (!state.friends[id]) state.friends[id] = { affinity: 0, met: 0 };
  const rec = state.friends[id];
  const before = rec.affinity;
  rec.affinity = Math.max(0, Math.min(100, before + amount));
  rec.met = (rec.met || 0) + (amount > 0 ? 1 : 0);
  const f = friendById(id);
  // 단짝이 새로 생기면 기념으로 남긴다
  if (before < BEST_FRIEND_MIN && rec.affinity >= BEST_FRIEND_MIN && bestFriendId() === id) {
    recordMemory(`${f.icon} ${f.name}(와)과 단짝이 되었다`, "friend");
    logLine(`💞 ${f.name}(와)과 단짝이 되었다!`);
  }
  return rec.affinity - before;
}
// 친구 성향(boost)·부작용(risk)을 기존 효과에 더한 증분만 돌려준다
function mergeStatDelta(baseEffect, boost, risk) {
  const out = {};
  const add = (src) => {
    Object.entries(src || {}).forEach(([k, v]) => {
      out[k] = (out[k] ?? baseEffect?.[k] ?? 0) + v;
    });
  };
  add(boost);
  add(risk);
  return out;
}
function bestFriendId() {
  let best = null, top = -1;
  Object.entries(state.friends || {}).forEach(([id, rec]) => {
    if (!friendById(id)) return;
    if ((rec.affinity ?? 0) > top) { top = rec.affinity ?? 0; best = id; }
  });
  return top >= BEST_FRIEND_MIN ? best : null;
}
// 그날 만날 친구를 고른다 — 아직 안 친한 아이도 가끔 나오도록 호감도에 바닥을 깔아 가중 추첨한다.
// 전학생(shy)은 초반엔 잘 안 나오고, 친해질수록 자주 나온다.
function pickFriend() {
  const list = state.friendDefs || [];
  if (!list.length) return null;
  const weights = list.map((f) => {
    const a = friendAffinity(f.id);
    let w = 10 + a * 0.6; // 친할수록 자주 만난다
    if (f.shy && a < 20) w *= 0.35; // 전학생은 처음엔 좀처럼 먼저 다가오지 않는다
    return w;
  });
  const total = weights.reduce((s, w) => s + w, 0);
  let r = Math.random() * total;
  for (let i = 0; i < list.length; i++) {
    r -= weights[i];
    if (r <= 0) return list[i];
  }
  return list[list.length - 1];
}
function friendGreeting(f) {
  const close = friendAffinity(f.id) >= FRIEND_CLOSE_MIN && (f.closeLines || []).length;
  const pool = close && Math.random() < 0.5 ? f.closeLines : f.greetings;
  return pool[Math.floor(Math.random() * pool.length)] ?? "안녕!";
}

// ── 진로(꿈) ──
// 부모가 정해주는 게 아니라, 그동안 쌓인 능력치에서 아이가 "스스로" 갖게 된다.
// 월말에 한 번씩 다시 재서, 키운 방향이 바뀌면 꿈도 바뀐다.
const DREAM_MIN_SCORE = 36; // 이 아래면 아직 "모르겠어"
function evaluateDream() {
  const defs = (state.dreamDefs || []).filter((d) => (d.stats || []).length);
  if (!defs.length) return null;
  const stats = state.character?.stats || {};
  let best = null, bestScore = -1;
  defs.forEach((d) => {
    const score = d.stats.reduce((s, k) => s + (stats[k] ?? 0), 0) / d.stats.length;
    if (score > bestScore) { bestScore = score; best = d; }
  });
  if (!best || bestScore < DREAM_MIN_SCORE) return (state.dreamDefs || []).find((d) => d.id === "unknown") || null;
  return best;
}
function currentDream() {
  const id = state.dream?.id;
  return (state.dreamDefs || []).find((d) => d.id === id) || null;
}
// 꿈이 바뀌면 로그·앨범에 남긴다. 월말시험 등 달이 넘어갈 때 부른다.
function refreshDream(opts = {}) {
  const next = evaluateDream();
  if (!next) return;
  const prevId = state.dream?.id ?? null;
  if (prevId === next.id) return;
  state.dream = { id: next.id, since: state.day };
  if (prevId === null) {
    if (next.id !== "unknown") {
      logLine(`${next.icon} 로이가 꿈이 생겼다 — "${next.name}"`);
      recordMemory(`${next.icon} 장래희망이 '${next.name}'(으)로 정해졌다`, "dream");
    }
  } else if (next.id !== "unknown") {
    logLine(`${next.icon} 로이의 꿈이 바뀌었다 — "${next.name}"`);
    recordMemory(`${next.icon} 장래희망이 '${next.name}'(으)로 바뀌었다`, "dream");
  }
  if (!opts.silent) saveGame();
}

function renderAlbumView() {
  const head = document.getElementById("album-head");
  const pagesEl = document.getElementById("album-pages");
  const recentEl = document.getElementById("album-recent");
  if (!head || !pagesEl || !recentEl) return;
  const album = state.album || { memories: [], pages: [] };
  const bfId = bestFriendId();
  const bf = bfId ? friendById(bfId) : null;
  const d = currentDream();

  // 맨 위: 지금의 로이 한 줄 + 친구들 호감도
  const friendChips = (state.friendDefs || [])
    .map((f) => ({ f, a: friendAffinity(f.id) }))
    .sort((x, y) => y.a - x.a)
    .map(({ f, a }) => {
      const cls = a >= BEST_FRIEND_MIN ? " best" : a >= FRIEND_CLOSE_MIN ? " close" : "";
      return `<span class="album-friend${cls}" title="${f.type} · ${f.typeLine}">${f.icon} ${f.name} <b>${a}</b></span>`;
    })
    .join("");
  head.innerHTML = `
    <p class="album-now">Day ${state.day} · ${dreamSummaryText()}${bf ? ` · 단짝 <strong>${bf.icon} ${bf.name}</strong>` : ""}</p>
    ${d && d.id !== "unknown" ? `<p class="album-dreamline">"${d.line}"</p>` : ""}
    <div class="album-friends">${friendChips || '<span class="muted">아직 친해진 친구가 없어요</span>'}</div>
  `;

  // 달마다 한 장
  if (!album.pages.length) {
    pagesEl.innerHTML = '<p class="muted">아직 묶인 페이지가 없어요. 월말 시험을 보면 그달의 모습이 한 장으로 남아요.</p>';
  } else {
    pagesEl.innerHTML = album.pages
      .slice()
      .reverse()
      .map((p) => {
        const pd = (state.dreamDefs || []).find((x) => x.id === p.dream);
        const pf = p.bestFriend ? friendById(p.bestFriend) : null;
        const tops = (p.top || []).map((t) => `<span>${STAT_ICONS[t.key] ?? ""} ${t.label} <b>${t.value}</b></span>`).join("");
        const mems = (p.memories || []).length
          ? `<ul>${p.memories.map((m) => `<li><span class="muted">Day ${m.day}</span> ${m.text}</li>`).join("")}</ul>`
          : '<p class="muted">특별한 일은 없었던 달</p>';
        return `
          <section class="album-page">
            <h3>${p.monthKey} <span class="muted">· Day ${p.endDay}까지</span></h3>
            <p class="album-page-meta">${pd ? `${pd.icon} ${pd.name}` : "🌈 아직 모르겠어"}${pf ? ` · 단짝 ${pf.icon} ${pf.name}` : ""}</p>
            <div class="album-tops">${tops}</div>
            ${mems}
          </section>`;
      })
      .join("");
  }

  // 아직 페이지로 묶이지 않은 최근 기록
  const lastEnd = album.pages.length ? album.pages[album.pages.length - 1].endDay : 0;
  const recent = (album.memories || []).filter((m) => m.day > lastEnd).slice(-20).reverse();
  recentEl.innerHTML = recent.length
    ? recent.map((m) => `<li><span class="muted">Day ${m.day}</span> ${m.text}</li>`).join("")
    : '<li class="muted">아직 기록이 없어요</li>';
}

function dreamSummaryText() {
  const d = currentDream();
  if (!d || d.id === "unknown") return "장래희망: <strong>아직 찾는 중</strong>";
  return `장래희망: <strong>${d.icon} ${d.name}</strong>`;
}
function bestFriendSummaryText() {
  const id = bestFriendId();
  if (!id) return "";
  const f = friendById(id);
  return f ? ` · 단짝: <strong>${f.icon} ${f.name}</strong>` : "";
}

// ── 앨범(연대기) ──
// 기억에 남을 일만 골라 쌓고, 달이 바뀔 때 그달의 모습을 한 장으로 묶는다.
const MEMORY_MAX = 300;
function recordMemory(text, kind = "event") {
  if (!state.album) state.album = { memories: [], pages: [] };
  state.album.memories.push({ day: state.day, text, kind });
  if (state.album.memories.length > MEMORY_MAX) state.album.memories.splice(0, state.album.memories.length - MEMORY_MAX);
}
// 그달의 한 장 — 능력치 상위 3개, 꿈, 단짝, 그달에 쌓인 기억
function closeAlbumPage(monthKey) {
  if (!state.album) state.album = { memories: [], pages: [] };
  if (state.album.pages.some((p) => p.monthKey === monthKey)) return;
  const stats = state.character?.stats || {};
  const top = Object.entries(stats)
    .filter(([k]) => k !== "delinquency")
    .sort((a, b) => b[1] - a[1])
    .slice(0, 3)
    .map(([k, v]) => ({ key: k, label: STAT_LABELS[k] || k, value: v }));
  const startDay = state.album.pages.length ? (state.album.pages[state.album.pages.length - 1].endDay + 1) : 1;
  const bf = bestFriendId();
  state.album.pages.push({
    monthKey,
    endDay: state.day,
    top,
    dream: state.dream?.id ?? null,
    bestFriend: bf,
    outfit: { ...(state.wardrobe?.equipped || {}) },
    memories: state.album.memories.filter((m) => m.day >= startDay).map((m) => ({ day: m.day, text: m.text, kind: m.kind })),
  });
}

function addStress(amount) {
  state.character.condition.stress = Math.max(0, Math.min(100, state.character.condition.stress + amount));
}

function applyAcademyEffects(academy) {
  const category = state.categoryMap[academy.categoryId];
  const applied = applyEffect(category.growth);
  state.character.condition.staminaNow = Math.max(0, state.character.condition.staminaNow - category.staminaCost);
  state.character.condition.hunger = Math.min(100, state.character.condition.hunger + 15);
  addStress(ACADEMY_STRESS);
  renderStats(state.character);

  logLine(`${academy.name} 수업 완료 — ${appliedText(applied)}`);
  diary(`${josa(academy.name, "에서/에서")} 열심히 수업을 들었다.`);
}

// 운영시간 밖에 간 경우 — 자율학습
function applyAutonomousStudy(academy) {
  const applied = applyEffect(AUTONOMOUS_STUDY_EFFECT);
  state.character.condition.hunger = Math.min(100, state.character.condition.hunger + 10);
  addStress(AUTONOMOUS_STUDY_STRESS);
  renderStats(state.character);
  logLine(`${academy.name} — 수업 시간이 아니라 자율학습을 했다 (${appliedText(applied)})`);
  diary(`${josa(academy.name, "에/에")} 갔는데 내 수업 시간이 아니라서 혼자 자습을 했다.`);
}

function applyActivityEffects(activity) {
  const applied = applyEffect(activity.effect);
  renderStats(state.character);
  logLine(`${activity.name} 완료 — ${appliedText(applied)}`);
  diary(
    applied.wallet > 0
      ? `${josa(activity.name, "을/를")} 해서 용돈 ${applied.wallet}원을 벌었다!`
      : `${josa(activity.name, "을/를")} 했다.`
  );
}

function triggerIllness() {
  state.character.condition.stress = Math.max(0, state.character.condition.stress - STRESS_ILLNESS_RELIEF);
  renderStats(state.character);
  logLine("스트레스가 너무 쌓여 몸살이 났다 — 나머지 일정을 취소하고 집으로 돌아갔다");
  diary("너무 무리했는지 몸살이 나서 남은 일정을 못 하고 집에 왔다.");
}

// 배고픔 해소는 아침밥/저녁밥·간식(doHomeMeal/serveBreakfast/serveDinner/lateDinnerTalk)이 맡는다 — 여기서는 잠들기 전 기력·스트레스만 추가로 회복
function applyEndOfDay(stressRecovery) {
  state.character.condition.staminaNow = Math.min(100, state.character.condition.staminaNow + 10);
  state.character.condition.stress = Math.max(0, state.character.condition.stress - stressRecovery);
  renderStats(state.character);
  logLine("하루를 마쳤다");
}

function scaleGrowth(perHour, hours) {
  const out = {};
  Object.entries(perHour ?? {}).forEach(([k, v]) => {
    const amount = Math.round(v * hours);
    if (amount !== 0) out[k] = amount;
  });
  return out;
}

// 정규수업: 자율독서 → 교시별 과목 → 중간놀이/점심 … 요일별 마지막 교시까지
// ── 선생님 인사 ──
const AFTERSCHOOL_TEACHERS = ["afterschool_1", "afterschool_2", "afterschool_3"];

// 같은 과목은 늘 같은 선생님이 맡도록 이름으로 골라 준다
function teacherFor(key) {
  let h = 0;
  for (const ch of String(key)) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return AFTERSCHOOL_TEACHERS[h % AFTERSCHOOL_TEACHERS.length];
}

function teacherSays(speaker, heading, body, label = "▶") {
  return presentChoice("event-panel", heading, [{ label, value: true }], { body, speaker });
}

async function runSchoolBlock(block, clock, dow, wasLate = false) {
  const timetable = state.school?.timetable?.[dow] ?? [];
  const segments = (state.school?.segments ?? []).filter((seg) => seg.endMin <= block.endMin);

  if (clock < block.startMin) {
    logLine(`${minutesToClock(clock)} 교문 앞에서 ${minutesToClock(block.startMin)}까지 기다렸다`);
    diary("학교에 너무 일찍 도착해서 교문 앞에서 기다렸다.");
    clock = block.startMin;
  }

  await maybeShowIntro("school");
  await teacherSays(
    "homeroom_teacher",
    "🏫 교실",
    wasLate
      ? "\"로이야, 오늘은 조금 늦었네? 내일은 조금만 더 일찍 오자. 자, 오늘 하루도 즐겁게 공부해 보자~\""
      : "\"로이야, 좋은 아침! 오늘 하루도 즐겁게 공부하자~\"",
    "네, 선생님!"
  );

  const learned = [];
  let ateLunch = false;
  for (const seg of segments) {
    const subject = seg.type === "period" ? state.subjectMap[timetable[seg.period - 1]] : null;
    const segLabel = subject ? `${seg.label} ${subject.icon} ${subject.label}` : seg.label;

    if (seg.endMin <= clock) {
      if (seg.type === "period") logLine(`${segLabel} — 지각해서 놓쳤다`);
      continue;
    }

    let topic = null;
    if (seg.type === "period" && subject) {
      if (subject.id === "creative_activity") {
        topic = subject.topics[state.creativeCount % subject.topics.length];
        state.creativeCount += 1;
      } else {
        topic = pickRandom(subject.topics);
      }
    }
    const scene =
      seg.type === "period"
        ? sceneForSubject(subject, topic)
        : seg.type === "lunch"
        ? { id: "cafeteria" }
        : seg.type === "reading"
        ? { id: "reading" }
        : { id: "play" };
    await waitUntil(Math.max(seg.startMin, clock), seg.endMin, topic ? `${segLabel} — ${topic}` : segLabel, SEGMENT_PHASE_MS, scene);
    clock = seg.endMin;

    if (seg.type === "period") {
      if (!subject) {
        logLine(`${seg.label} — 자습`);
        continue;
      }
      const applied = applyEffect(subject.growth);
      renderStats(state.character);
      logLine(`${segLabel} — ${topic} (${appliedText(applied)})`);
      learned.push(`${subject.label} 시간엔 ${topic}`);
    } else if (seg.type === "lunch") {
      state.character.condition.hunger = Math.min(state.character.condition.hunger, 20);
      ateLunch = true;
      renderStats(state.character);
      logLine(`${minutesToClock(seg.startMin)} 점심시간 — 급식을 먹고 배고픔을 달랬다 (배고픔 ${state.character.condition.hunger})`);
    } else if (seg.type === "reading") {
      logLine(`${minutesToClock(seg.startMin)} 자율독서시간 — 조용히 책을 읽었다`);
    }
  }

  state.character.condition.staminaNow = Math.max(0, state.character.condition.staminaNow - 10);
  addStress(SCHOOL_STRESS);
  renderStats(state.character);
  if (learned.length) diary(`학교에서 ${josa(learned.join(", "), "을/를")} 했다.`);
  if (ateLunch) diary("점심 급식을 맛있게 먹었다.");
  await teacherSays("homeroom_teacher", "🏫 교실", "\"오늘 하루도 공부하느라 고생 많았어~ 내일도 웃으면서 만나자!\"", "안녕히 계세요!");
  logLine(`${minutesToClock(block.endMin)} 정규수업 끝 (${WEEKDAY_LABELS[dow] ?? ""}요일 ${segments.filter((s) => s.type === "period").length}교시까지)`);
  return Math.max(clock, block.endMin);
}

// 방과후교육: 1차시 40분 → 10분 휴식 → 2차시 40분
async function runAfterschoolBlock(block, clock) {
  const course = afterschoolCourseById(block.courseId);
  const cfg = state.school?.afterschool ?? { periodMin: 40, breakBetweenMin: 10 };
  const p1End = block.startMin + cfg.periodMin;
  const p2Start = p1End + cfg.breakBetweenMin;
  const name = course?.name ?? "방과후";

  if (clock < block.startMin) {
    await waitUntil(clock, block.startMin, "방과후 시작 전 휴식", SEGMENT_PHASE_MS, { id: "play" });
    clock = block.startMin;
  }
  await teacherSays(
    teacherFor(block.courseId ?? name),
    `${course?.icon ?? "🎒"} 방과후 수업`,
    `"로이야, 안녕! 오늘의 방과후 수업은 ${josa(name, "이야/야")}~ 즐겁게 배워 보자!"`,
    "네, 좋아요!"
  );
  const phases = [
    { start: block.startMin, end: p1End, label: `방과후 1차시 · ${name}`, scene: sceneForCourse(block.courseId) },
    { start: p1End, end: p2Start, label: "방과후 쉬는 시간", scene: { id: "play" } },
    { start: p2Start, end: block.endMin, label: `방과후 2차시 · ${name}`, scene: sceneForCourse(block.courseId) },
  ];
  for (const phase of phases) {
    if (phase.end <= clock) continue;
    await waitUntil(Math.max(phase.start, clock), phase.end, phase.label, SEGMENT_PHASE_MS, phase.scene);
    clock = phase.end;
  }

  let applied = null;
  if (course) {
    applied = applyEffect(course.growth);
    state.character.condition.staminaNow = Math.max(0, state.character.condition.staminaNow - course.staminaCost);
  }
  state.character.condition.hunger = Math.min(100, state.character.condition.hunger + 10);
  addStress(AFTERSCHOOL_STRESS);
  renderStats(state.character);
  diary(`방과후 ${name} 수업이 재미있었다.`);
  logLine(`방과후교육 ${name} 완료${applied ? ` — ${appliedText(applied)}` : ""}`);
  return Math.max(clock, block.endMin);
}

// 늘봄학교 돌봄 (아침·오후·저녁·방학중)
async function runCareBlock(block, clock) {
  const slot = careSlotById(block.careSlot);
  const program = careProgramById(block.programId);
  const start = Math.max(clock, block.startMin);
  const label = `늘봄 ${slot.name}${program ? ` · ${program.name}` : ""}`;
  await teacherSays(
    teacherFor(block.programId ?? slot.id),
    `${slot.icon} ${slot.name}`,
    slot.id === "morning"
      ? "\"로이 일찍 왔구나, 좋은 아침! 수업 시작 전까지 책 읽으면서 기다리자~\""
      : program
      ? `"로이야, 어서 와! 오늘 ${slot.name} 시간엔 ${josa(program.name, "을/를")} 해 볼 거야~ 재미있게 해 보자!"`
      : `"로이야, 어서 와! 오늘도 ${slot.name} 시간 즐겁게 보내자~"`,
    "네!"
  );
  await waitUntil(start, block.endMin, label, WAIT_PHASE_MS, sceneForCare(slot, block.programId));
  const hours = Math.max(0, (block.endMin - start) / 60);

  const effect = applyEffect(slot.effect ? { ...slot.effect } : scaleGrowth(program?.growthPerHour, hours));
  const c = state.character.condition;
  c.staminaNow = Math.max(0, c.staminaNow - Math.round((program?.staminaPerHour ?? 2) * hours));
  c.hunger = Math.min(100, c.hunger + Math.round(5 * hours));
  if (slot.lunch) c.hunger = Math.min(c.hunger, 20);
  if (slot.snackHunger) c.hunger = Math.max(0, c.hunger - slot.snackHunger);
  addStress(Math.round((slot.stressPerHour ?? 2) * hours));
  renderStats(state.character);

  const extras = [slot.lunch ? "점심 제공" : null, slot.snackHunger ? `저녁 간식 (배고픔 -${slot.snackHunger})` : null].filter(Boolean);
  const effectNote = Object.keys(effect).length ? ` — ${appliedText(effect)}` : "";
  diary(program ? `늘봄교실 ${slot.name} 시간에 ${josa(program.name, "을/를")} 했다.` : `늘봄교실 ${slot.name}에서 시간을 보냈다.`);
  logLine(`${label} 끝${effectNote}${extras.length ? ` · ${extras.join(" · ")}` : ""}`);
  return block.endMin;
}

function lateThresholdFor(block) {
  if (block.kind === "school") return SCHOOL_LATE_MIN;
  if (block.kind === "care" && block.careSlot === "morning") return MORNING_CARE_LATE_MIN;
  return block.startMin;
}

// ── 계획을 어기고 일찍 집에 온 날 저녁, 엄마와의 대화 ──
const LOGIC_LOOKBACK_DAYS = 7;
const DILIGENCE_LOOKBACK_DAYS = 7;
const DILIGENCE_GAIN_FOR_PARTY = 1;
const INSA_LOOKBACK_DAYS = 7;
const INSA_GAIN_FOR_BUSY_EXCUSE = 1;


// 최근 7일 사이 성실성이 얼마나 올랐나 — 금/토 밤 파티 허락 여부 판정(§10-5)
function recentDiligenceGain() {
  const hist = state.diligenceHistory ?? [];
  const oldest = hist.length ? Math.min(...hist.map((h) => h.diligence)) : state.character.stats.diligence ?? 0;
  return (state.character.stats.diligence ?? 0) - oldest;
}

// 최근 7일 사이 인싸력이 얼마나 올랐나 — 친구에게 전화했을 때 거절 대사 톤 판정
function recentInsaGain() {
  const hist = state.insaHistory ?? [];
  const oldest = hist.length ? Math.min(...hist.map((h) => h.insa)) : state.character.stats.insa ?? 0;
  return (state.character.stats.insa ?? 0) - oldest;
}



// ── 일정이 다 끝난 뒤의 자유 시간 ──
const BEDTIME_MIN = 22 * 60;
const IDLE_TIME_MIN = 60;
const HOMEWORK_MIN = 60;
const HOMEWORK_PRAISE_MIN = 120;
const HOMEWORK_PRAISE_BONUS_CHANCE = 0.5;
const GAME_SESSION_MIN = 60;
const GAME_SCOLD_MIN = 120;
const HOMEWORK_SYMBOLS = {
  korean: ["가", "나", "다", "✎"],
  math: ["1", "+", "2", "=", "3"],
  right_living: ["♡", "질서", "배려"],
  wise_living: ["🌱", "?", "!"],
  joyful_living: ["♪", "✂", "★"],
  creative_activity: ["!", "★", "✎"],
};

// 확률 반올림으로 절반만 (1이면 50% 확률로 1)
function halfGrowth(growth) {
  const out = {};
  Object.entries(growth).forEach(([k, v]) => {
    const half = v / 2;
    const n = Math.floor(half) + (Math.random() < half - Math.floor(half) ? 1 : 0);
    if (n) out[k] = n;
  });
  return out;
}

// ── 아침밥 · 저녁밥 · 간식 ──
const DINNER_MIN = 19 * 60;
const MEAL_EFFECT = { hunger: -45, staminaNow: 20, stress: -15 };
const SNACK_EFFECT = { hunger: -22, staminaNow: 10, stress: -8 };
const LATE_DINNER_DILIGENCE_PENALTY = 1;

async function serveBreakfast() {
  await presentChoice("event-panel", "🍚 아침밥", [{ label: "▶", value: true }], {
    body: "\"로이야, 일어났니? 아침밥 다 차려놨어, 얼른 와서 먹자~\"",
    speaker: "mom",
  });
  const applied = applyEffect(MEAL_EFFECT);
  renderStats(state.character);
  logLine(`🍚 엄마가 차려주신 아침밥을 먹었다 (${appliedText(applied)})`);
  diary("아침에 엄마가 차려주신 밥을 든든하게 먹고 하루를 시작했다.");
  await presentChoice("event-panel", "🍚 아침밥", [{ label: "▶", value: true }], {
    body: `"잘 먹었습니다! 오늘도 힘내야지~"\n(${appliedText(applied)})`,
    speaker: "iroi",
  });
}

// 7시까지 집에 있었으면(또는 이미 와 있으면) 자동으로 저녁밥을 먹는다 — 선택 없음
async function serveDinner() {
  await presentChoice("event-panel", "🍚 저녁밥", [{ label: "▶", value: true }], {
    body: "\"로이야, 저녁 다 됐다! 어서 와서 먹어~\"",
    speaker: "mom",
  });
  const applied = applyEffect(MEAL_EFFECT);
  renderStats(state.character);
  logLine(`🍚 엄마가 차려주신 저녁밥을 먹었다 (${appliedText(applied)})`);
  diary("저녁에 엄마가 차려주신 밥을 맛있게 먹었다.");
  await presentChoice("event-panel", "🍚 저녁밥", [{ label: "▶", value: true }], {
    body: `"잘 먹었습니다! 든든하다~"\n(${appliedText(applied)})`,
    speaker: "iroi",
  });
}

// 7시가 지나서야 집에 들어온 경우 — 밥을 먹을지 말지 고를 수 있다(먹으면 성실성 소폭 하락)
async function lateDinnerTalk() {
  const eatIt = await presentChoice(
    "event-panel",
    "🏠 집",
    [
      { label: "응 엄마, 배고파요… 밥 차려주세요", value: true },
      { label: "괜찮아요 엄마!", value: false },
    ],
    { body: "\"로이야, 밥은 먹었니? 왜 이렇게 늦게 들어왔어, 배고프겠다…\"", speaker: "mom" }
  );
  if (!eatIt) {
    await presentChoice("event-panel", "🏠 집", [{ label: "▶", value: true }], {
      body: "\"괜찮아요 엄마!\"",
      speaker: "iroi",
    });
    logLine("엄마가 밥은 먹었는지 물었지만 괜찮다고 했다");
    diary("늦게 들어왔는데 엄마가 밥은 먹었냐고 물으셨다. 괜찮다고 했다.");
    return;
  }
  await presentChoice("event-panel", "🏠 집", [{ label: "▶", value: true }], {
    body: "\"응 엄마, 배고파요… 밥 차려주세요.\"",
    speaker: "iroi",
  });
  const applied = applyEffect({ ...MEAL_EFFECT, diligence: -LATE_DINNER_DILIGENCE_PENALTY });
  renderStats(state.character);
  logLine(`🍚 너무 늦게 들어와서 엄마가 그제서야 저녁밥을 차려주셨다 (${appliedText(applied)})`);
  diary("너무 늦게 들어와서 죄송했지만, 엄마가 그래도 저녁밥을 차려주셨다.");
  await presentChoice("event-panel", "🍚 저녁밥", [{ label: "▶", value: true }], {
    body: `"고마워요 엄마ㅠ"\n(${appliedText(applied)})`,
    speaker: "iroi",
  });
}

// ── 금/토 밤 9시 파티 요청(2026-11 추가) ──
const PARTY_WEEKDAYS = [5, 6]; // 금, 토
const PARTY_MIN = 21 * 60;
const PARTY_MINUTES = 60;
const PARTY_GOOD_EFFECT = { stress: -15 };
const PARTY_BAD_EFFECT = { stress: 10, delinquency: 2 };

async function askForParty(clock) {
  state.partyDone = true;
  await presentChoice("event-panel", "🎉 파티", [{ label: "▶", value: true }], {
    body: "\"엄마, 저 오늘 파티하고 싶어요!\"",
    speaker: "iroi",
  });
  const good = recentDiligenceGain() >= DILIGENCE_GAIN_FOR_PARTY;
  const isFriday = weekdayOf(state.day) === 5;
  const end = clock + PARTY_MINUTES;
  if (good) {
    await waitUntil(clock, end, isFriday ? "엄마랑 \"나 혼자 산다\" 보는 중" : "엄마랑 예능 프로그램 보는 중", WAIT_PHASE_MS, { id: "play" });
    const applied = applyEffect(PARTY_GOOD_EFFECT);
    renderStats(state.character);
    const showLine = isFriday
      ? "\"그래, 우리 로이 요즘 열심히 했으니까! 같이 \\\"나 혼자 산다\\\" 보면서 기안84 형 일상 구경하자~\""
      : "\"그래, 우리 로이 요즘 열심히 했으니까! 재밌는 예능 프로그램 보면서 같이 파티하자~\"";
    logLine(`🎉 엄마와 함께 파티를 즐겼다 (${appliedText(applied)})`);
    diary(isFriday ? "엄마랑 \"나 혼자 산다\"를 보면서 즐거운 금요일 밤 파티를 했다." : "엄마랑 재밌는 예능 프로그램을 보면서 토요일 밤 파티를 했다.");
    await presentChoice("event-panel", "🎉 파티", [{ label: "신난다!", value: true }], {
      body: `${showLine}\n(${appliedText(applied)})`,
      tone: "event",
      speaker: "mom",
    });
  } else {
    await waitUntil(clock, end, "엄마·아빠한테 혼나는 중", WAIT_PHASE_MS, { id: "rest" });
    const applied = applyEffect(PARTY_BAD_EFFECT);
    renderStats(state.character);
    logLine(`엄마·아빠한테 이 밤에 무슨 파티냐고 혼났다 (${appliedText(applied)})`);
    diary("밤늦게 파티하고 싶다고 했다가 엄마, 아빠한테 혼났다.");
    await presentChoice("event-panel", "🎉 파티", [{ label: "죄송해요…", value: true }], {
      body: `"이 밤에 무슨 파티야? 얼른 들어가서 자!"\n"아빠도 한마디 하자면 — 요즘 좀 느슨해진 것 같은데, 정신 차려야지."\n(${appliedText(applied)})`,
      tone: "danger",
      speaker: "mom",
    });
  }
  return end;
}


// 딱히 뭘 하지는 않고 그냥 1시간을 흘려보낸다 — 능력치 변화는 없지만, 숙제·독서·게임처럼
// 이 시간 중에도 엄마 심부름 같은 랜덤 이벤트가 생길 수 있다
async function spendIdleTime(clock) {
  const end = clock + IDLE_TIME_MIN;
  await waitUntil(clock, end, "🛋️ 그냥 시간을 보내는 중", WAIT_PHASE_MS, { id: "rest" });
  if (typeof hideScene === "function") hideScene();
  logLine(`${minutesToClock(end)} 딱히 할 일 없이 그냥 시간을 보냈다`);
  diary("딱히 할 일이 없어서 그냥 빈둥거리며 한 시간을 보냈다.");
  return end;
}


async function doHomework(clock) {
  const subjects = Object.values(state.subjectMap);
  const subject = pickRandom(subjects);
  const topic = pickRandom(subject.topics);
  const end = clock + HOMEWORK_MIN;
  await waitUntil(clock, end, `${subject.icon} ${subject.label} 숙제 — ${topic}`, WAIT_PHASE_MS, {
    id: "study",
    symbols: HOMEWORK_SYMBOLS[subject.id] ?? ["✎"],
  });
  const effect = { ...halfGrowth(subject.growth), diligence: 1, selfEsteem: 1 };
  const applied = applyEffect(effect);
  renderStats(state.character);
  logLine(`${minutesToClock(end)} ${subject.label} 숙제 끝 — ${topic} (${appliedText(applied)})`);
  diary(`집에서 ${subject.label} 숙제를 했다. ${josa(topic, "을/를")} 공부했다.`);
  await presentChoice("event-panel", "📚 숙제", [{ label: "▶", value: true }], {
    body: `${subject.label} 숙제 끝! 오늘은 ${josa(topic, "을/를")} 공부했어. 뿌듯하다~\n(${appliedText(applied)})`,
    speaker: "iroi",
  });
  state.homeworkMinutesToday = (state.homeworkMinutesToday ?? 0) + HOMEWORK_MIN;
  if (state.homeworkMinutesToday >= HOMEWORK_PRAISE_MIN && !state.homeworkPraiseDone) {
    state.homeworkPraiseDone = true;
    await praiseHomework(end);
  }
  return end;
}

// 집에서 독서 — 60분 동안 책을 읽고 언어·집중력·표현력이 조금 오르고 마음이 차분해진다
const HOME_READING_MIN = 60;
const HOME_READING_BOOKS = [
  "마법천자문",
  "흔한남매",
  "안녕 자두야",
  "Why? 공룡",
  "Why? 우주",
  "어린왕자",
  "샬롯의 거미줄",
  "찰리와 초콜릿 공장",
  "전천당",
  "이상한 과자 가게",
  "세계 명작 동화",
  "한국사 만화",
];
async function readAtHome(clock) {
  const book = pickRandom(HOME_READING_BOOKS);
  const end = clock + HOME_READING_MIN;
  await waitUntil(clock, end, `📖 집에서 『${book}』 읽는 중`, WAIT_PHASE_MS, { id: "reading" });
  const applied = applyEffect({ language: 1, focus: 1, expression: 1, stress: -4 });
  renderStats(state.character);
  logLine(`${minutesToClock(end)} 집에서 『${book}』${josa(book, "을/를").slice(book.length)} 읽었다 (${appliedText(applied)})`);
  diary(`집에서 『${book}』${josa(book, "을/를").slice(book.length)} 읽었다. 책 읽는 시간이 즐거웠다.`);
  await presentChoice("event-panel", "📖 독서", [{ label: "▶", value: true }], {
    body: `『${book}』 다 읽었다! 이야기가 머릿속에 계속 떠오른다~\n(${appliedText(applied)})`,
    speaker: "iroi",
  });
  state.readingCountToday = (state.readingCountToday ?? 0) + 1;
  if (state.readingCountToday >= READING_PRAISE_COUNT && !state.readingPraiseDone) {
    state.readingPraiseDone = true;
    await praiseReading(book);
  }
  return end;
}

// 하루에 집에서 독서를 2번 이상 하면 엄마가 칭찬한다(하루 1번)
const READING_PRAISE_COUNT = 2;
const READING_PRAISE_EFFECT = { selfEsteem: 2, language: 1, logic: 1, diligence: 1 };
async function praiseReading(book) {
  const applied = applyEffect(READING_PRAISE_EFFECT);
  renderStats(state.character);
  logLine(`🌟 집에서 책을 열심히 읽는 걸 보고 엄마가 칭찬해 주셨다 (${appliedText(applied)})`);
  diary("오늘 책을 여러 권 읽었더니 엄마가 책 읽는 로이가 최고라고 칭찬해 주셨다.");
  await presentChoice("event-panel", "🌟 칭찬", [{ label: "헤헤, 책 읽는 거 재밌어요!", value: true }], {
    body: `"어머, 우리 로이가 오늘 책을 벌써 몇 권째 읽는 거야? 『${book}』도 다 읽었네!\n이렇게 스스로 책 읽는 로이가 엄마는 너무 자랑스러워~"\n(${appliedText(applied)})`,
    tone: "event",
    speaker: "mom",
  });
}

// 시키지 않았는데 하루에 숙제를 2시간 넘게 하면 엄마가 기특해하며 칭찬한다(하루 1번)
async function praiseHomework(clock) {
  const bonus = Math.random() < HOMEWORK_PRAISE_BONUS_CHANCE ? pickRandom([1000, 2000, 3000, 5000]) : 0;
  const effect = bonus ? { selfEsteem: 2, stress: -8, diligence: 1, wallet: bonus } : { selfEsteem: 2, stress: -8, diligence: 1 };
  const applied = applyEffect(effect);
  renderStats(state.character);
  const bonusLine = bonus ? ` 기특한 마음에 친구들이랑 맛있는 거 사 먹으라고 용돈도 ${bonus}원 주셨다.` : "";
  logLine(`🌟 엄마가 시키지 않았는데 숙제를 열심히 한 걸 보고 칭찬해 주셨다.${bonusLine} (${appliedText(applied)})`);
  diary(`오늘 숙제를 많이 했더니 엄마가 기특하다고 칭찬해 주셨다.${bonusLine}`);
  await presentChoice("event-panel", "🌟 칭찬", [{ label: "헤헤, 고마워요 엄마!", value: true }], {
    body: `"우리 로이, 시키지도 않았는데 혼자 이렇게 열심히 공부하다니! 너무 이쁘고 잘했어~"${bonus ? `\n"기특해서 그러는데, 친구들이랑 맛있는 거 사 먹어~" (용돈 +${bonus}원)` : ""}\n(${appliedText(applied)})`,
    tone: "event",
    speaker: "mom",
  });
}

async function playGame(clock) {
  const end = clock + GAME_SESSION_MIN;
  await waitUntil(clock, end, "🎮 집에서 게임하는 중", WAIT_PHASE_MS, { id: "game" });
  state.gameMinutesToday = (state.gameMinutesToday ?? 0) + GAME_SESSION_MIN;
  const applied = applyEffect({ stress: -10 });
  renderStats(state.character);
  logLine(`${minutesToClock(end)} 게임 ${GAME_SESSION_MIN}분 (${appliedText(applied)})`);
  await presentChoice("event-panel", "🎮 게임", [{ label: "▶", value: true }], {
    body: `와, 게임 진짜 재밌다! 스트레스가 확 풀렸어~\n(${appliedText(applied)})`,
    speaker: "iroi",
  });
  if (state.gameMinutesToday >= GAME_SCOLD_MIN) {
    const parent = Math.random() < 0.5 ? "mom" : "dad";
    const line =
      parent === "mom"
        ? "로이야! 게임을 벌써 몇 시간째 하는 거야? 이제 그만하고 다른 거 하자!"
        : "게임은 한 시간만 하기로 약속했지? 약속을 안 지키면 안 돼. 당장 그만!";
    const scold = applyEffect({ delinquency: 1, stress: 5 });
    renderStats(state.character);
    logLine(`${parent === "mom" ? "엄마" : "아빠"}에게 게임을 너무 오래 한다고 꾸중을 들었다 (${appliedText(scold)})`);
    diary(`게임을 너무 오래 해서 ${parent === "mom" ? "엄마" : "아빠"}한테 혼났다. 내일은 약속을 지켜야지.`);
    await presentChoice("event-panel", "😠 꾸중", [{ label: "죄송해요…", value: true }], {
      body: `${line}\n(${appliedText(scold)})`,
      tone: "danger",
      speaker: parent,
    });
  } else {
    diary("집에서 게임을 했다. 정말 재미있었다!");
  }
  return end;
}

function isAtHome() {
  if (!state.outdoors && !state.walkModeActive) return true;
  if (state.outdoors) return !!window.is3DCharacterNearHome?.();
  return distanceMeters(state.charPos, state.positions.home) <= ARRIVAL_RADIUS_M;
}

// ── 엄마 심부름: 더 할 일정이 없는 저녁에, 집에서 숙제·독서·게임을 끝냈거나 밖에서 놀고 돌아왔을 때
// 가끔 엄마가 편의점 심부름을 시킨다. 거리 모험(3D) 화면으로 넘어가서 이마트24나 CU에 가서
// 물건을 사 오고, 제대로 사왔는지에 따라 능력치가 달라진다.
const ERRAND_CHANCE = 0.35;
const ERRAND_CATEGORIES = [
  { label: "라면", items: ["참깨라면", "진라면", "신라면", "오뚜기", "열라면", "불닭볶음면"] },
  { label: "아이스크림", items: ["바밤바", "죠스바", "스크류바", "메로나", "월드콘", "브라보콘"] },
  { label: "과자", items: ["새우깡", "알새우칩", "치토스", "조리퐁", "홈런볼", "감자칩"] },
];
const ERRAND_STORES = {
  5: { introId: "emart24_005", alba: "alba_kfc", albaName: "이마트24 알바생", storeLabel: "이마트24" },
  29: { introId: "cu", alba: "alba_lotteria", albaName: "CU 알바생", storeLabel: "CU" },
};

function shuffle(list) {
  const arr = [...list];
  for (let i = arr.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [arr[i], arr[j]] = [arr[j], arr[i]];
  }
  return arr;
}

async function maybeTriggerMomErrand(atHome) {
  if (state.errandDoneToday) return;
  if (!window.initNeighborhood3D) return; // 거리 모험 모듈이 없으면(옛 캐시 등) 건너뛴다
  if (Math.random() >= ERRAND_CHANCE) return;
  state.errandDoneToday = true;
  await runMomErrand(atHome);
}

async function runMomErrand(atHome) {
  const category = pickRandom(ERRAND_CATEGORIES);
  const correctItem = pickRandom(category.items);
  const qty = 1 + Math.floor(Math.random() * 3);
  const wrongPool = category.items.filter((i) => i !== correctItem);
  const wrongItems = [];
  while (wrongItems.length < 2 && wrongPool.length) {
    const idx = Math.floor(Math.random() * wrongPool.length);
    wrongItems.push(wrongPool.splice(idx, 1)[0]);
  }

  await presentChoice("event-panel", "엄마", [{ label: "그럼요! 엄마 얼른 다녀올게요~", value: true }], {
    body: `"로이야~ 엄마가 바빠서 그러는데 혹시 편의점에서 ${correctItem} ${qty}개 사올 수 있을까?"`,
    tone: atHome ? "event" : "phone",
    speaker: "mom",
  });

  showView("neighborhood");
  window.startErrand?.({ storeIds: [5, 29], hudText: "🧺 엄마의 심부름 : 편의점 다녀오기" });

  let storeId;
  try {
    storeId = await new Promise((resolve) => {
      window.onErrandStoreArrival = resolve;
    });
  } finally {
    window.onErrandStoreArrival = null;
  }
  const store = ERRAND_STORES[storeId];

  await maybeShowIntro(store.introId);
  await presentChoice("event-panel", store.storeLabel, [{ label: "▶", value: true }], {
    body: "두근두근, 편의점에 들어왔다.",
    speaker: "iroi",
  });

  const options = shuffle([
    { label: `${correctItem} ${qty}개`, value: correctItem },
    { label: `${wrongItems[0]} ${qty}개`, value: wrongItems[0] },
    { label: `${wrongItems[1]} ${qty}개`, value: wrongItems[1] },
  ]);
  const chosen = await presentChoice("event-panel", store.albaName, options, {
    body: `"어서오세요 ${store.storeLabel}입니다~ 어떤 물건을 찾으시나요?"`,
    speaker: store.alba,
    speakerName: store.albaName,
  });
  await presentChoice("event-panel", "이로이", [{ label: "▶", value: true }], {
    body: `"${chosen} ${qty}개 주세요~"`,
    speaker: "iroi",
  });
  await presentChoice("event-panel", store.albaName, [{ label: "감사합니다!", value: true }], {
    body: `"네 여기있습니다. 또 오세요~"`,
    speaker: store.alba,
    speakerName: store.albaName,
  });

  const boughtCorrect = chosen === correctItem;
  window.errandDialogDone?.();
  try {
    await new Promise((resolve) => {
      window.onErrandHomeReturn = resolve;
    });
  } finally {
    window.onErrandHomeReturn = null;
  }

  await screenFade("무사히 집에 들어왔다...", async () => {
    state.outdoors = false;
    showView("home");
  });

  if (boughtCorrect) {
    const applied = applyEffect({ diligence: 1, selfEsteem: 1, math: 1, delinquency: -1, wallet: 2000 });
    renderStats(state.character);
    logLine(`엄마 심부름으로 ${store.storeLabel}에서 ${correctItem}를 사다 드렸다 (${appliedText(applied)})`);
    diary(`엄마 심부름으로 ${store.storeLabel}에서 ${correctItem}를 사다 드렸다. 엄마가 정말 고마워하셨다.`);
    await presentChoice("event-panel", "엄마", [{ label: "▶", value: true }], {
      body: `"우리 로이, 심부름 도와줘서 너무 고마워! 이건 용돈이야~"\n"이따가 이거 같이 먹자!"\n(${appliedText(applied)})`,
      tone: "event",
      speaker: "mom",
    });
    await presentChoice("event-panel", "이로이", [{ label: "▶", value: true }], {
      body: `"네 엄마~ 고맙습니다! (엄마가 기뻐하시니 너무 뿌듯하고 좋아!)"`,
      speaker: "iroi",
    });
  } else {
    const applied = applyEffect({ diligence: -1, selfEsteem: -1, math: -1 });
    renderStats(state.character);
    logLine(`엄마 심부름으로 ${store.storeLabel}에 갔는데 ${chosen}를 사왔다 — 잘못 사왔다 (${appliedText(applied)})`);
    diary(`엄마 심부름으로 ${store.storeLabel}에 갔는데 다른 걸 사오고 말았다. 다음엔 더 잘 기억해야지.`);
    await presentChoice("event-panel", "엄마", [{ label: "▶", value: true }], {
      body: `"어? 로이야, 이거 엄마가 말한 거랑 다른 거 같은데? 왜 이걸 사왔어?"\n(${appliedText(applied)})`,
      tone: "event",
      speaker: "mom",
    });
    await presentChoice("event-panel", "이로이", [{ label: "▶", value: true }], {
      body: `"아.. 죄송해요 제가 헷갈려서 잘못 사온 것 같아요.."`,
      speaker: "iroi",
    });
    await presentChoice("event-panel", "엄마", [{ label: "▶", value: true }], {
      body: `"다음에는 잘 사오면 되지, 괜찮아~ 방에 들어가서 쉬어!"`,
      speaker: "mom",
    });
  }
}

// ── 버스정류장 1m 안에 들어가면(neighborhood3d.js의 updateBusStopProximity) 여기로 알려온다.
// 정류장 정보 + "기다린다/지나간다"를 묻고, 기다리면 노선 중 하나를 고르게 한 뒤 그 정류장에
// 버스가 설 때마다(원하던 버스든 다른 버스든) 탑승 여부를 물어서 탈 때까지 반복한다.
function formatBusStopBody(info) {
  const lines = [`[정류소 ID ${info.stopId}]`, ""];
  if (info.routes.length) {
    lines.push("정차 노선:");
    info.routes.forEach((r) => {
      lines.push(`· ${r.busNo}${r.type ? `(${r.type})` : ""} ${r.desc || ""}`.trimEnd());
      lines.push(`  ◀ ${r.prevStop || "-"}     ${r.nextStop || "-"} ▶`);
    });
  } else {
    lines.push("운행 노선 정보 없음");
  }
  return lines.join("\n");
}
window.onBusStopArrival = async function onBusStopArrival(stopId) {
  const info = window.getBusStopInfo?.(stopId);
  if (!info) { window.setBusPromptBusy?.(false); return; }
  const choice = await presentChoice("event-panel", info.stopName || "버스정류장", [
    { label: "기다린다", value: "wait" },
    { label: "지나간다", value: "pass" },
  ], { body: formatBusStopBody(info), tone: "event", dismissKey: "busStopArrival" });
  if (choice !== "wait") {
    window.setBusPromptBusy?.(false);
    return;
  }
  let selectedBus = null;
  if (info.routes.length) {
    // 같은 노선번호가 순환 양방향 등으로 중복 표시되지 않게 정리
    const seen = new Set();
    const uniqueRoutes = info.routes.filter((r) => !seen.has(r.busNo) && seen.add(r.busNo));
    const busOptions = uniqueRoutes.map((r) => ({
      label: `${r.busNo}${r.desc ? ` · ${r.desc}` : ""}`,
      labelHtml: `<b class="bus-num">${r.busNo}</b>${r.desc ? ` · ${r.desc}` : ""}`,
      value: r.busNo,
    }));
    busOptions.push({ label: "취소하고 걷기", value: "__cancel__" });
    selectedBus = await presentChoice("event-panel", "버스를 기다린다", busOptions, {
      body: "어떤 버스를 기다릴까?",
      tone: "bus-select",
    });
    if (selectedBus === "__cancel__") {
      window.setBusPromptBusy?.(false);
      return;
    }
  }
  window.startBusWait?.(stopId, selectedBus);
  for (;;) {
    const arrived = await new Promise((resolve) => { window.onBusArrival = resolve; });
    window.onBusArrival = null;
    if (!arrived || arrived.cancelled) break;
    const heading = selectedBus && arrived.label === selectedBus
      ? `기다리던 ${arrived.label}번 버스가 도착했다`
      : `${arrived.label}번 버스가 도착했다`;
    const board = await presentChoice("event-panel", heading, [
      { label: "탑승한다", value: "board" },
      { label: "그냥 보낸다", value: "skip" },
      { label: "그만 기다리기", value: "cancel" },
    ], { tone: "event" });
    if (board === "board") {
      window.boardBusNow?.(arrived.car);
      break;
    }
    window.finishBusBoardPrompt?.(arrived.car);
    if (board === "cancel") {
      window.cancelBusWait?.();
      break;
    }
  }
};

// "기다린다"를 미리 누르지 않았더라도 정류장에 버스가 도착하거나 서 있을 때 다가가면 바로 탑승 여부를 묻는다.
window.onBusDirectArrival = async function onBusDirectArrival(arrived) {
  try {
    const heading = arrived.alreadyStopped
      ? `정류장에 ${arrived.label}번 버스가 서 있다`
      : `${arrived.label}번 버스가 도착했다`;
    const board = await presentChoice("event-panel", heading, [
      { label: "탑승한다", value: true },
      { label: "그냥 간다", value: false },
    ], { tone: "event" });
    if (board) {
      window.boardBusNow?.(arrived.car);
    } else {
      window.finishBusBoardPrompt?.(arrived.car);
      window.setBusPromptBusy?.(false);
    }
  } catch (err) {
    window.finishBusBoardPrompt?.(arrived?.car);
    window.setBusPromptBusy?.(false);
  }
};

// BUS STOP(하차벨)을 누른 뒤 다음 정류장에 도착하면 내릴지 그냥 갈지 묻는다.
// "그냥 간다"를 고르거나 선택하지 않아 버스가 그냥 출발하면 기사님이 한소리 하고(5초 뒤 자동 닫힘) 비행화가 오른다.
window.onBusStopDisembarkChoice = async function onBusStopDisembarkChoice(stopId, busLabel, car) {
  const info = window.getBusStopInfo?.(stopId);
  const choice = await presentChoice("event-panel", `${info?.stopName || "정류장"}에 도착했다`, [
    { label: "하차한다", value: "off" },
    { label: "그냥 간다", value: "stay" },
  ], { tone: "event", dismissKey: "busAlight" });
  if (choice === "closed") return;
  if (choice === "off") {
    window.resolveBusStopRequest?.(car, true);
    return;
  }
  // "stay"(그냥 간다) 또는 "departed"(선택 없이 버스가 출발해 자동 닫힘)
  window.resolveBusStopRequest?.(car, false);
  applyEffect({ delinquency: 1 });
  renderStats(state.character);
  await presentChoice("event-panel", "버스 기사", [{ label: "▶", value: true }], {
    body: `"바쁜데 왜 장난으로 벨만 누르고 안 내리는거야?"`,
    tone: "event",
    autoCloseMs: 5000,
    autoCloseValue: true,
    instant: false,
  });
};


// ── 여행(2026-11 추가) — 한 주(또는 두 주)를 통째로 건너뛰고 날짜 단위로 진행된다 ──
const TRAVEL_FAMILY_LINES = [
  { speaker: "iroi", body: "엄마, 아빠! 여기 진짜 신기하다! 다음엔 또 어디 가?" },
  { speaker: "mom", body: "우리 로이, 오늘 진짜 즐거워 보이네~ 엄마도 너무 행복하다." },
  { speaker: "dad", body: "자, 사진 찍자! 다 같이 \"김치~\"!" },
  { speaker: "iroi", body: "아빠, 나 저거 먹어보고 싶어요! 맛있을 것 같아요!" },
  { speaker: "mom", body: "로이야, 오늘 많이 걸어서 피곤하지? 그래도 재밌었지?" },
  { speaker: "dad", body: "우리 가족 여행은 언제나 최고야. 로이 덕분에 더 재밌어." },
  { speaker: "iroi", body: "진짜 꿈만 같아! 학교 친구들한테 자랑해야지~" },
  { speaker: "mom", body: "조심히 다니고, 엄마 아빠 손 꼭 잡고 다니자~" },
];
const TRAVEL_EFFECT_NEAR = { stress: -30, social: 3, selfEsteem: 2 };
const TRAVEL_EFFECT_FAR = { stress: -40, social: 5, selfEsteem: 4, language: 2, perception: 2 };

async function runTravel(destination) {
  const startDay = state.day;
  const totalDays = destination.durationDays;
  document.getElementById("day-run").hidden = false;
  document.getElementById("day-summary").hidden = true;
  document.getElementById("day-log").innerHTML = "";
  logLine(`✈️ ${destination.name}(으)로 ${totalDays}일간 가족여행을 떠났다!`);
  recordMemory(`${destination.icon ?? "✈️"} ${destination.name}(으)로 가족여행을 다녀왔다`, "travel");
  diary(`${josa(destination.name, "을/를")} 가족과 함께 여행했다.`);

  // 날짜는 화면 전환 없이 한 번에 다 지나간다 — 중간에 월요일이 껴 있으면 등록 확정·주간 용돈만 조용히 처리
  for (let i = 1; i < totalDays; i++) {
    const travelDay = startDay + i;
    state.day = travelDay;
    if (weekdayOf(travelDay) === 1) {
      state.registrations.active = JSON.parse(JSON.stringify(state.registrations.pending));
      applyEffect({ wallet: WEEKLY_ALLOWANCE }, { modifier: false });
      renderStats(state.character);
      logLine(`💰 여행 중에도 이번 주 용돈 ${WEEKLY_ALLOWANCE}원이 들어왔다`);
    }
  }
  logLine(`${destination.icon} ${destination.name} 여행 — 마지막 날`);
  const images = await resolveTravelImageUrls(destination.id);
  if (images.length) await showTravelImageUrl(pickRandom(images));

  state.day = startDay + totalDays;
  recordStatSnapshot();

  // 여행 마지막 날, 가족 대화를 몰아서 한 번에 보여준다
  const recapCount = Math.min(3, TRAVEL_FAMILY_LINES.length);
  const recapLines = [...TRAVEL_FAMILY_LINES].sort(() => Math.random() - 0.5).slice(0, recapCount);
  for (const line of recapLines) {
    await presentChoice("event-panel", `${destination.icon} ${destination.name} 여행`, [{ label: "▶", value: true }], {
      body: `"${line.body}"`,
      tone: "event",
      speaker: line.speaker,
    });
  }

  const effect = destination.category === "far" ? TRAVEL_EFFECT_FAR : TRAVEL_EFFECT_NEAR;
  const applied = applyEffect(effect);
  state.character.condition.hunger = 0;
  state.character.condition.staminaNow = 100;
  renderStats(state.character);
  logLine(`✈️ 즐거운 여행을 마치고 집으로 돌아왔다 (${appliedText(applied)})`);
  diary(`${josa(destination.name, "을/를")} 가족과 함께 다녀왔다. 정말 즐거운 여행이었다!`);
  await presentChoice("event-panel", "✈️ 여행에서 돌아옴", [{ label: "▶", value: true }], {
    body: `"우리 가족 여행 진짜 최고였어! 다음에 또 가자!"\n(${appliedText(applied)})`,
    tone: "event",
    speaker: "iroi",
  });

  // 잠잘 때처럼 화면이 어두워지며 "집으로 무사히 돌아왔다…" 문구와 함께 내 방으로 돌아온다
  await screenFade("집으로 무사히 돌아왔다…", () => {
    hideTravelBackdrop();
    if (typeof hideScene === "function") hideScene();
    document.getElementById("event-panel").hidden = true;
    renderDayHeader();
    renderAcademies(state.academies, state.categoryMap);
    pruneWeekPlan();
    renderTimetable();
    renderStats(state.character);
    saveGame();
    state.dayRunning = false;
    document.getElementById("start-day-btn").disabled = false;
    document.getElementById("rest-day-btn")?.removeAttribute("disabled");
    document.getElementById("travel-btn").disabled = false;
    syncRoomTravelButton();
    renderShop();
    document.getElementById("day-summary").hidden = false;
    document.getElementById("day-summary").textContent = `${destination.name} 여행에서 돌아왔다 — Day ${state.day}부터 다시 일상이 시작된다.`;
    showView("home");
    window.scrollTo(0, 0);
  });
}


// 상단 "다음 일정"을 누르면: "다음 일정 목적지를 확인할까요?" → 예: 지도를 목적지로 옮김 / 아니오: 닫기
function showDestConfirm() {
  const box = document.getElementById("dest-confirm");
  if (!box || !state.nextDest) return;
  document.getElementById("dest-confirm-name").textContent = state.nextDest.name;
  box.hidden = false;
  document.getElementById("dest-yes").focus();
}
function hideDestConfirm() {
  const box = document.getElementById("dest-confirm");
  if (box) box.hidden = true;
}
function wireDestConfirm() {
  document.getElementById("next-schedule")?.addEventListener("click", showDestConfirm);
  document.getElementById("dest-yes")?.addEventListener("click", () => {
    hideDestConfirm();
    const pos = state.nextDest?.pos;
    if (!pos || !state.map) return;
    state.map.setLevel(MAP_ZOOM_LEVEL);
    state.map.setCenter(new kakao.maps.LatLng(pos.lat, pos.lng));
  });
  document.getElementById("dest-no")?.addEventListener("click", hideDestConfirm);
}


// ════════════════════════════════════════════════════════════════════════════
// ── 내 방 허브 ↔ 3D 자유 외출 루프 (1단계 코어) ──
// 매일 07:30 내 방에서 시작하며, 집안활동·휴대전화·일정·잠자기·외출하기를 자유롭게 고른다.
// 첫 외출 시 엄마 아침밥이 자동 연결되고, 3D 외출 중엔 현실 2초 = 게임 1분으로 시간이 흐르며
// worldHour·허기/기력·22:00 자동 귀가·113동 우리집 귀가가 실시간으로 연동된다.
// ════════════════════════════════════════════════════════════════════════════
function clockIconFor(min) {
  const h = (min / 60) % 24;
  if (h >= 5 && h < 9) return "🌅";
  if (h >= 9 && h < 17) return "☀️";
  if (h >= 17 && h < 20) return "🌇";
  return "🌙";
}

function ensureTodayInitialized() {
  if (!state.character) return;
  if (state.dayInitializedDay === state.day) return;
  state.dayInitializedDay = state.day;
  state.dayClock = FREE_DAY_START_MIN;
  state.statsAtStart = { ...state.character.stats };
  refreshDream({ silent: true }); // 능력치가 자라면서 꿈이 생기거나 바뀐다(하루에 한 번만 본다)
  state.breakfastDone = false;
  state.lunchDone = false;
  state.dinnerDone = false;
  state.partyDone = false;
  state.outdoors = false;
  state.completedBlockIds = [];
  state.walkDrainMin = 0;
  state.runDrainMin = 0;
  state.eventsToday = 0;
  state.recentStranger = null;
  state.lastEventClock = -Infinity;
  state.calledToday = new Set();
  state.companyVisitedToday = false;
  state.momEarlyHomeToday = false;
  state.momDateDone = false;
  state.libraryHoursToday = 0;
  state.libraryPraiseChecked = false;
  state.unclePartyPending = false;
  state.friendMeetup = null;
  state.gameMinutesToday = 0;
  state.homeworkMinutesToday = 0;
  state.homeworkPraiseDone = false;
  state.readingCountToday = 0;
  state.readingPraiseDone = false;
  state.errandDoneToday = false;
  state.diaryEntries = [];
  state.logicHistory = [...(state.logicHistory ?? []).filter((h) => h.day >= state.day - LOGIC_LOOKBACK_DAYS), { day: state.day, logic: state.character.stats.logic ?? 0 }];
  state.diligenceHistory = [...(state.diligenceHistory ?? []).filter((h) => h.day >= state.day - DILIGENCE_LOOKBACK_DAYS), { day: state.day, diligence: state.character.stats.diligence ?? 0 }];
  state.insaHistory = [...(state.insaHistory ?? []).filter((h) => h.day >= state.day - INSA_LOOKBACK_DAYS), { day: state.day, insa: state.character.stats.insa ?? 0 }];
  state.placeEvents.forEach((pe) => {
    pe.doneToday = false;
    pe.dwell = 0;
    pe.callsToday = new Set();
  });
}

// 오늘 남은 일정 중 가장 빠른 1건을 3D 목적지 정보와 함께 돌려준다
function nextScheduledGoal3D() {
  if (!state.character) return null;
  const doneSet = new Set(state.completedBlockIds ?? []);
  const blocks = planFor(state.day);
  const block = blocks.find((b) => !doneSet.has(b.id) && b.endMin > (state.dayClock ?? FREE_DAY_START_MIN) - 30);
  if (!block) return null;
  const disp = blockDisplay(block);
  const triggers = state.world3dTriggers;
  const local = triggers?.localTriggers ?? [];
  const gateId = triggers?.remoteGate?.gatePlace3dIds?.[0] ?? 200;
  let place3dId = null;
  let entryPos = null;
  let isRemote = false;
  if (block.kind === "school" || block.kind === "afterschool" || block.kind === "care") {
    const t = local.find((x) => x.kind === "school");
    place3dId = t?.place3dId ?? 66;
    entryPos = t?.entryPos ?? null;
  } else if (block.kind === "academy") {
    const t = local.find((x) => x.kind === "academy" && x.id === block.academyId);
    if (t) {
      place3dId = t.place3dId;
      entryPos = t.entryPos ?? null;
    } else {
      place3dId = gateId;
      isRemote = true;
    }
  } else if (block.kind === "activity") {
    const act = state.activities.find((a) => a.id === block.activityId);
    if (act?.location === "home") {
      place3dId = 0;
    } else {
      place3dId = gateId;
      isRemote = true;
    }
  }
  return {
    blockId: block.id,
    kind: block.kind,
    startMin: block.startMin,
    endMin: block.endMin,
    timeText: minutesToClock(block.startMin),
    label: disp.label,
    place3dId,
    entryPos,
    isRemote,
  };
}

function renderHomeHub() {
  if (!state.character) return;
  const clockEl = document.getElementById("home-clock");
  const nextEl = document.getElementById("home-next-schedule");
  const clock = state.dayClock ?? FREE_DAY_START_MIN;
  if (clockEl) clockEl.textContent = `${clockIconFor(clock)} ${minutesToClock(clock)}`;
  if (nextEl) {
    const goal = nextScheduledGoal3D();
    const hungry = (state.character.condition.hunger ?? 0) >= HIGH_HUNGER;
    if (goal) {
      nextEl.textContent = `다음 일정: ${goal.timeText} ${goal.label}${hungry ? " · 🍚 배고픔" : ""}`;
    } else {
      nextEl.textContent = hungry ? "🍚 배가 고파요 (뛰기 불가)" : "오늘 남은 일정 없음 · 자유시간";
    }
  }
  const busy = !!state.worldBusy || !!state.dayRunning;
  document.querySelectorAll("#home-hub-menu button").forEach((b) => {
    b.disabled = busy;
  });
  syncRoomTravelButton();
}

async function checkHomePendingEvents({ forceBeforeSleep = false, skipDinner = false } = {}) {
  if ((state.libraryHoursToday ?? 0) > 0 && !state.libraryPraiseChecked && !state.outdoors) {
    state.libraryPraiseChecked = true;
    if (Math.random() < LIBRARY_PRAISE_CHANCE) await libraryPraise();
  }
  if (!skipDinner && !state.dinnerDone && (forceBeforeSleep || state.dayClock >= DINNER_MIN)) {
    state.dinnerDone = true;
    await serveDinner();
  }
  if (state.momEarlyHomeToday && !state.momDateDone && (forceBeforeSleep || state.dayClock >= MOM_DATE_CLOCK)) {
    state.momDateDone = true;
    state.dayClock = await momDateEvent(state.dayClock);
  }
  if (state.unclePartyPending && (forceBeforeSleep || state.dayClock >= UNCLE_PARTY_CLOCK)) {
    state.unclePartyPending = false;
    state.dayClock = await unclePartyEvent(state.dayClock);
  }
}

const HOME_CHORE_TASKS = [
  {
    name: "부엌 설거지",
    doing: "엄마의 부엌 설거지를 돕는 중",
    done: "엄마의 부엌 설거지를 도와드렸어! 그릇들이 반짝반짝해졌어~",
    diary: "엄마의 부엌 설거지를 도와드렸다.",
  },
  {
    name: "바닥 청소",
    doing: "집안 바닥 청소를 돕는 중",
    done: "바닥 청소를 도와드렸어! 먼지 하나 없이 깨끗해졌어~",
    diary: "집안 바닥 청소를 도와드렸다.",
  },
  {
    name: "침실 침구 정리",
    doing: "침실 침구 정리를 돕는 중",
    done: "침실 침구 정리를 도와드렸어! 이불이 반듯하게 펴져서 기분 좋아~",
    diary: "침실 침구 정리를 도와드렸다.",
  },
  {
    name: "빨래 개기",
    doing: "빨래 개는 것을 돕는 중",
    done: "빨래 개는 것을 도와드렸어! 차곡차곡 예쁘게 접었지~",
    diary: "빨래 개는 것을 도와드렸다.",
  },
  {
    name: "로이 방 청소",
    doing: "로이 방 청소를 하는 중",
    done: "내 방 청소를 깔끔하게 끝냈어! 책상도 정리돼서 속이 시원해~",
    diary: "내 방 청소를 깨끗하게 했다.",
  },
];

const HOME_CHORE_EFFECT = { diligence: 1, wallet: 500, staminaNow: -4, hunger: 5, stress: -2 };

async function runHomeChore() {
  const task = pickRandom(HOME_CHORE_TASKS);
  const start = state.dayClock;
  const end = Math.min(BEDTIME_MIN, start + 30);
  await waitUntil(start, end, `🧹 ${task.doing}`, WAIT_PHASE_MS, { id: "chores" });
  const applied = applyEffect(HOME_CHORE_EFFECT);
  renderStats(state.character);
  logLine(`🧹 집안일 돕기(${task.name}) 완료 — ${appliedText(applied)}`);
  diary(task.diary);
  await presentChoice("event-panel", `🧹 집안일 돕기 · ${task.name}`, [{ label: "▶", value: true }], {
    body: `"${task.done}"\n(${appliedText(applied)})`,
    speaker: "iroi",
  });
  return end;
}

async function finishFreeDayAndSleep({ gotSick = false, skipDinner = false } = {}) {
  ensureTodayInitialized();
  if (!gotSick) {
    if (!skipDinner) {
      await checkHomePendingEvents({ forceBeforeSleep: true });
    }
    logLine(`${minutesToClock(state.dayClock)} 잠자리에 들었다`);
  }
  const stressRecovery = planFor(state.day).length === 0 ? NO_SCHEDULE_STRESS_RECOVERY : DAILY_STRESS_RECOVERY;
  applyEndOfDay(stressRecovery);
  const delta = statDelta(state.statsAtStart ?? state.character.stats, state.character.stats);
  state.lastDay = { day: state.day, delta };
  saveGame();
  if (typeof hideScene === "function") hideScene();
  showDiary({ delta, gotSick });
}

const FRIDGE_SNACKS = [
  { icon: "🍪", name: "스타벅스 과자" },
  { icon: "🥤", name: "미숫가루" },
  { icon: "🥛", name: "검은콩두유" },
  { icon: "🥛", name: "뚜레주르 우유" },
  { icon: "🍠", name: "투썸플레이스 고구마" },
  { icon: "🌰", name: "투썸플레이스 알밤" },
];

function homeMealSlotFor(day, clockMin) {
  const dow = weekdayOf(day);
  const isWeekend = dow === 0 || dow === 6;
  if (!isWeekend) {
    if (clockMin < 8 * 60) return { type: "mom", meal: "breakfast", label: "아침밥" };
    if (clockMin >= 18 * 60) return { type: "mom", meal: "dinner", label: "저녁밥" };
    return { type: "snack", label: "간식" };
  }
  if (clockMin < 10 * 60) return { type: "mom", meal: "breakfast", label: "아침밥" };
  if (clockMin >= 11 * 60 && clockMin < 14 * 60) return { type: "mom", meal: "lunch", label: "점심밥" };
  if (clockMin >= 17 * 60 && clockMin < 20 * 60) return { type: "mom", meal: "dinner", label: "저녁밥" };
  return { type: "snack", label: "간식" };
}

async function doHomeMeal() {
  if (state.worldBusy || state.dayRunning) return;
  ensureTodayInitialized();
  state.worldBusy = true;
  renderHomeHub();
  try {
    const slot = homeMealSlotFor(state.day, state.dayClock);
    if (slot.type === "mom") {
      const doneKey = slot.meal === "breakfast" ? "breakfastDone" : slot.meal === "lunch" ? "lunchDone" : "dinnerDone";
      if (state[doneKey]) {
        await presentChoice("event-panel", `🍚 ${slot.label}`, [{ label: "▶", value: true }], {
          body: `"방금 ${slot.label}을 먹어서 아직 배가 불러!"`,
          speaker: "iroi",
        });
        return;
      }
      await presentChoice("event-panel", `🍚 ${slot.label}`, [{ label: "▶", value: true }], {
        body: `"엄마 배고파요 밥주세요~"`,
        speaker: "iroi",
      });
      await presentChoice("event-panel", `🍚 ${slot.label}`, [{ label: "▶", value: true }], {
        body: `"그래 로이야 배고프지? 밥먹자~"`,
        speaker: "mom",
      });
      const applied = applyEffect(MEAL_EFFECT, { modifier: false });
      state[doneKey] = true;
      state.dayClock = Math.min(BEDTIME_MIN, state.dayClock + 15);
      renderStats(state.character);
      logLine(`🍚 엄마가 차려주신 ${slot.label}을 먹었다 (${appliedText(applied)})`);
      diary(`집에서 엄마가 차려주신 ${slot.label}을 맛있게 먹었다.`);
      await presentChoice("event-panel", `🍚 ${slot.label}`, [{ label: "▶", value: true }], {
        body: `"와 진짜 맛있어! 완전배불러~ 고마워요 엄마!"\n(${appliedText(applied)})`,
        speaker: "iroi",
      });
      saveGame();
    } else {
      const options = [
        { label: "🎲 냉장고에서 랜덤 간식 꺼내기", value: "random" },
        ...FRIDGE_SNACKS.map((s, idx) => ({ label: `${s.icon} ${s.name}`, value: idx })),
        { label: "↩️ 다음에 먹을래", value: "cancel" },
      ];
      const pick = await presentChoice("event-panel", "🧊 냉장고 간식", options, {
        body: "지금은 엄마가 안 계셔서 혼자 냉장고에서 간식을 꺼내 먹어야 해! 뭘 먹을까?",
        speaker: "iroi",
        instant: true,
      });
      if (pick === null || pick === "cancel") return;
      const snack = pick === "random" ? pickRandom(FRIDGE_SNACKS) : FRIDGE_SNACKS[pick];
      const applied = applyEffect(SNACK_EFFECT, { modifier: false });
      state.dayClock = Math.min(BEDTIME_MIN, state.dayClock + 10);
      renderStats(state.character);
      logLine(`${snack.icon} 냉장고에서 ${snack.name}을(를) 혼자 먹었다 (${appliedText(applied)})`);
      diary(`냉장고에서 ${josa(snack.name, "을/를")} 꺼내서 혼자 맛있게 먹었다.`);
      await presentChoice("event-panel", `${snack.icon} ${snack.name}`, [{ label: "▶", value: true }], {
        body: `"와, ${snack.name} 진짜 맛있다! 혼자 챙겨 먹으니까 든든하네~"\n(${appliedText(applied)})`,
        speaker: "iroi",
      });
      saveGame();
    }
  } finally {
    if (typeof hideScene === "function") hideScene();
    state.worldBusy = false;
    renderHomeHub();
  }
}

async function openHomeActivities() {
  if (state.worldBusy || state.dayRunning) return;
  ensureTodayInitialized();
  if (state.dayClock >= BEDTIME_MIN) {
    await triggerHomeBedtime();
    return;
  }
  state.worldBusy = true;
  renderHomeHub();
  try {
    const canParty = PARTY_WEEKDAYS.includes(weekdayOf(state.day)) && state.dayClock >= PARTY_MIN && !state.partyDone;
    const options = [
      { label: "📚 숙제 하기 (60분)", value: "homework" },
      { label: "📖 독서 하기 (60분)", value: "reading" },
      { label: "🎮 게임 하기 (60분)", value: "game" },
      { label: "🧹 집안일 돕기 (30분)", value: "chore" },
      { label: "🛋️ 그냥 1시간 쉬기", value: "idle" },
    ];
    if (canParty) options.push({ label: "🎉 엄마한테 파티하자고 말하기", value: "party" });
    options.push({ label: "↩️ 돌아가기", value: "cancel" });

    const pick = await presentChoice("event-panel", "🏠 집안활동", options, {
      body: `${minutesToClock(state.dayClock)} · 집에서 무엇을 할까?`,
      speaker: "iroi",
      instant: true,
    });
    if (!pick || pick === "cancel") return;

    let triggerErrandCandidate = false;
    if (pick === "homework") {
      state.dayClock = await doHomework(state.dayClock);
      triggerErrandCandidate = true;
    } else if (pick === "reading") {
      state.dayClock = await readAtHome(state.dayClock);
      triggerErrandCandidate = true;
    } else if (pick === "game") {
      state.dayClock = await playGame(state.dayClock);
      triggerErrandCandidate = true;
    } else if (pick === "idle") {
      state.dayClock = await spendIdleTime(state.dayClock);
      triggerErrandCandidate = true;
    } else if (pick === "party") {
      state.dayClock = await askForParty(state.dayClock);
    } else if (pick === "chore") {
      state.dayClock = await runHomeChore();
    }

    if (state.character.condition.stress >= STRESS_ILLNESS_THRESHOLD) {
      triggerIllness();
      await presentChoice("event-panel", "🏠 집", [{ label: "😴 잠자러 가기", value: true }], {
        body: "몸이 너무 안 좋아… 오늘은 일찍 자야겠다.",
        speaker: "iroi",
      });
      await finishFreeDayAndSleep({ gotSick: true });
      return;
    }

    await checkHomePendingEvents();
    if (triggerErrandCandidate && state.dayClock >= 16 * 60 && state.dayClock < BEDTIME_MIN) {
      await maybeTriggerMomErrand(true);
    }
    saveGame();
    if (state.dayClock >= BEDTIME_MIN) {
      await presentChoice("event-panel", "🌙 밤", [{ label: "😴 잠자러 가기", value: true }], {
        body: `벌써 ${minutesToClock(state.dayClock)}이야! 이제 자야겠다.`,
        speaker: "iroi",
      });
      await finishFreeDayAndSleep();
    }
  } finally {
    if (typeof hideScene === "function") hideScene();
    state.worldBusy = false;
    renderHomeHub();
  }
}

async function openHomePhone() {
  if (state.worldBusy || state.dayRunning) return;
  ensureTodayInitialized();
  state.worldBusy = true;
  renderHomeHub();
  try {
    const mins = await openPhone(state.dayClock);
    state.dayClock = Math.min(BEDTIME_MIN, state.dayClock + (mins || 0));
    await checkHomePendingEvents();
    saveGame();
  } finally {
    if (typeof hideScene === "function") hideScene();
    state.worldBusy = false;
    renderHomeHub();
  }
}

async function triggerHomeBedtime() {
  if (state.worldBusy || state.dayRunning) return;
  ensureTodayInitialized();
  state.worldBusy = true;
  renderHomeHub();
  try {
    const pick = await presentChoice("event-panel", "😴 잠자기", [
      { label: "😪 한 시간만 낮잠을 잔다", value: "nap" },
      { label: "🌙 저녁까지 쭉 잔다 (오늘 하루 종료)", value: "sleep" },
      { label: "↩️ 아직 안 잘래", value: "cancel" },
    ], {
      body: `${minutesToClock(state.dayClock)} · 어떻게 잘까?`,
      speaker: "iroi",
      instant: true,
    });
    if (!pick || pick === "cancel") return;
    if (pick === "nap") {
      state.dayClock = Math.min(BEDTIME_MIN, state.dayClock + 60);
      renderHomeHub();
      saveGame();
      await presentChoice("event-panel", "😪 낮잠", [{ label: "▶", value: true }], {
        body: `음냐… 한 시간 자고 일어났더니 ${minutesToClock(state.dayClock)}이야!`,
        speaker: "iroi",
      });
      if (state.dayClock >= BEDTIME_MIN) {
        await finishFreeDayAndSleep({ skipDinner: true });
      }
      return;
    }
    await finishFreeDayAndSleep({ skipDinner: true });
  } finally {
    if (typeof hideScene === "function") hideScene();
    state.worldBusy = false;
    renderHomeHub();
  }
}

async function goOutTo3D() {
  if (state.worldBusy || state.dayRunning) return;
  ensureTodayInitialized();
  if (state.dayClock >= BEDTIME_MIN) {
    state.worldBusy = true;
    renderHomeHub();
    try {
      await presentChoice("event-panel", "🌙 밤", [{ label: "😴 잠자러 가기", value: true }], {
        body: `벌써 ${minutesToClock(state.dayClock)}이라 너무 늦었어! 내일 나가자.`,
        speaker: "iroi",
      });
      await finishFreeDayAndSleep();
    } finally {
      if (typeof hideScene === "function") hideScene();
      state.worldBusy = false;
      renderHomeHub();
    }
    return;
  }
  state.worldBusy = true;
  renderHomeHub();
  try {
    // 하루 첫 외출 시 아침밥을 아직 안 먹었다면 엄마가 아침밥을 차려 주신다 (집에서 이미 먹었으면 겹치지 않음)
    if (!state.breakfastDone) {
      await serveBreakfast();
      state.breakfastDone = true;
      state.dayClock = Math.min(BEDTIME_MIN, state.dayClock + 15);
      saveGame();
    }
    await maybeShowIntro("goout");
    await quickFade("밖으로 나간다…", () => {
      state.outdoors = true;
      showView("neighborhood");
      window.enter3DFreeRoam?.(state.dayClock);
    });
  } finally {
    if (typeof hideScene === "function") hideScene();
    state.worldBusy = false;
    renderHomeHub();
  }
}

// 학원 하원버스(3D): 학원 앞에서 타고 우리집 앞까지 — 버스를 못 띄우면(길이 없음 등) 바로 넘어간다
async function rideAcademyShuttle3D() {
  if (typeof window.startAcademyShuttleRide !== "function") return;
  const name = state.lastAcademyName || "학원";
  try {
    await window.startAcademyShuttleRide({ academyName: name });
  } catch (err) {
    console.warn("하원버스를 띄우지 못했다", err);
  }
}

async function returnHomeFrom3D({ forcedBedtime = false, gotSick = false } = {}) {
  if (state.worldBusy) return;
  state.worldBusy = true;
  renderHomeHub();
  try {
    window.exitNeighborhoodFullscreen?.();
    const fadeMsg = gotSick
      ? "몸이 너무 안 좋아 집으로 돌아왔다…"
      : forcedBedtime
      ? "밤이 늦어 집으로 돌아왔다…"
      : "집에 들어왔다…";
    await quickFade(fadeMsg, () => {
      state.outdoors = false;
      if (state.positions?.home) {
        state.charPos = { ...state.positions.home };
        if (state.charOverlay && typeof kakao !== "undefined" && kakao.maps) {
          state.charOverlay.setPosition(new kakao.maps.LatLng(state.charPos.lat, state.charPos.lng));
        }
      }
      state.sprite?.el?.classList.remove("live-3d-pos");
      showView("home");
    });

    if (gotSick) {
      triggerIllness();
      await presentChoice("event-panel", "🏠 집", [{ label: "😴 잠자러 가기", value: true }], {
        body: "몸이 너무 안 좋아… 오늘은 일찍 자야겠다.",
        speaker: "iroi",
      });
      await finishFreeDayAndSleep({ gotSick: true });
      return;
    }

    if (forcedBedtime) {
      if (!state.dinnerDone) {
        state.dinnerDone = true;
        await lateDinnerTalk();
      }
      await presentChoice("event-panel", "🌙 밤", [{ label: "😴 잠자러 가기", value: true }], {
        body: `벌써 ${minutesToClock(state.dayClock)}이야! 이제 자야겠다.`,
        speaker: "iroi",
      });
      await finishFreeDayAndSleep();
      return;
    }

    // 19시 초과 귀가 시 늦은 저녁밥 분기, 19시 이하 귀가는 자동 체크 (이미 저녁을 먹었으면 겹치지 않음)
    if (state.dayClock > DINNER_MIN && !state.dinnerDone) {
      state.dinnerDone = true;
      await lateDinnerTalk();
    } else {
      await checkHomePendingEvents();
    }
    if (state.dayClock >= 16 * 60 && state.dayClock < BEDTIME_MIN && !state.errandDoneToday) {
      await maybeTriggerMomErrand(false);
    }
    saveGame();
    if (state.dayClock >= BEDTIME_MIN) {
      await presentChoice("event-panel", "🌙 밤", [{ label: "😴 잠자러 가기", value: true }], {
        body: `벌써 ${minutesToClock(state.dayClock)}이야! 이제 자야겠다.`,
        speaker: "iroi",
      });
      await finishFreeDayAndSleep();
    }
  } finally {
    if (typeof hideScene === "function") hideScene();
    state.worldBusy = false;
    renderHomeHub();
  }
}

function wireHomeHub() {
  document.getElementById("home-goout-btn")?.addEventListener("click", goOutTo3D);
  document.getElementById("home-meal-btn")?.addEventListener("click", doHomeMeal);
  document.getElementById("home-activity-btn")?.addEventListener("click", openHomeActivities);
  document.getElementById("home-phone-btn")?.addEventListener("click", openHomePhone);
  document.getElementById("home-sleep-btn")?.addEventListener("click", triggerHomeBedtime);
}

// ── 3D ↔ 본편 공용 브리지 ──
window.getWorld3DTriggers = () => state.world3dTriggers;
window.setFreeRoamClock = function setFreeRoamClock(clockMin) {
  if (!Number.isFinite(clockMin)) return;
  ensureTodayInitialized();
  state.dayClock = Math.max(0, Math.min(23 * 60 + 59, Math.round(clockMin)));
  renderHomeHub();
};

// 대화창·인트로·장면창·일기·모달이 떠 있는 동안엔 3D 이동과 자동 시계를 일시 정지한다
// (단, 정류장 10m 이탈로 닫히는 busStopArrival 선택창과, 엄마 심부름 도보 이동 중에는 자유롭게 이동할 수 있어야 한다)
// 3D 동네에서 로이가 한마디 하게 한다 — 문화재 앞 감탄사처럼 선택지 없는 대사 한 줄.
// 보통 대화창(아래쪽 이로이 얼굴 + 대사 + ▶)을 그대로 쓴다. ▶를 누르면 약속이 끝난다.
window.showRoyLine3D = function showRoyLine3D(heading, body) {
  if (!state.character) return Promise.resolve();
  return presentChoice("event-panel", heading, [{ label: "▶", value: true }], {
    body, speaker: "iroi",
  });
};

window.isWorld3DPaused = function isWorld3DPaused() {
  const evPanel = document.getElementById("event-panel");
  if (evPanel && !evPanel.hidden && evPanel.dataset.dismissKey !== "busStopArrival") return true;
  for (const id of ["intro-panel", "scene-panel", "diary-overlay", "help-modal", "slot-modal", "store-modal", "sleep-fade"]) {
    const el = document.getElementById(id);
    if (el && !el.hidden) return true;
  }
  if (window.isErrandActive?.()) return false;
  if (state.worldBusy) return true;
  return false;
};

// 3D 자유 외출 중 현실 2초마다 게임 1분 경과 + 이동 배고픔/기력 변화 + 22:00 자동 귀가·몸살 체크
window.advanceFreeRoamMinute = function advanceFreeRoamMinute({ moving = false, running = false } = {}) {
  if (!state.character || state.worldBusy || window.isErrandActive?.()) return null;
  ensureTodayInitialized();
  state.dayClock = Math.min(BEDTIME_MIN, (state.dayClock ?? FREE_DAY_START_MIN) + 1);
  let condChanged = false;
  if (running) {
    state.runDrainMin = (state.runDrainMin ?? 0) + 1;
    if (state.runDrainMin >= 10) {
      state.runDrainMin -= 10;
      state.character.condition.hunger = Math.min(100, state.character.condition.hunger + 2);
      state.character.condition.staminaNow = Math.max(0, state.character.condition.staminaNow - 1);
      condChanged = true;
    }
  } else if (moving) {
    state.walkDrainMin = (state.walkDrainMin ?? 0) + 1;
    if (state.walkDrainMin >= 10) {
      state.walkDrainMin -= 10;
      state.character.condition.hunger = Math.min(100, state.character.condition.hunger + 1);
      condChanged = true;
    }
  }
  if (condChanged) renderStats(state.character);
  if (state.character.condition.stress >= STRESS_ILLNESS_THRESHOLD) {
    setTimeout(() => returnHomeFrom3D({ gotSick: true }), 0);
  } else if (state.dayClock >= BEDTIME_MIN) {
    setTimeout(() => returnHomeFrom3D({ forcedBedtime: true }), 0);
  }
  return {
    clockMin: state.dayClock,
    hunger: state.character.condition.hunger,
    staminaNow: state.character.condition.staminaNow,
  };
};

// 3D 화면 위 📱 휴대전화 버튼 클릭 시 호출
window.open3DPhone = async function open3DPhone() {
  if (!state.character || state.worldBusy || window.isErrandActive?.()) return;
  ensureTodayInitialized();
  state.worldBusy = true;
  try {
    const mins = await openPhone(state.dayClock);
    state.dayClock = Math.min(BEDTIME_MIN, state.dayClock + (mins || 0));
    window.syncNeighborhoodClock?.(state.dayClock);
    renderStats(state.character);
    saveGame();
  } finally {
    state.worldBusy = false;
    renderHomeHub();
  }
  if (state.dayClock >= BEDTIME_MIN) {
    returnHomeFrom3D({ forcedBedtime: true });
  }
};

// 3D에서 113동 우리집 앞 반경으로 돌아왔을 때 귀가 여부 확인
window.on3DHomeApproach = async function on3DHomeApproach() {
  if (!state.character || state.worldBusy || !state.outdoors || window.isErrandActive?.()) return;
  state.worldBusy = true;
  let enterHome = false;
  try {
    enterHome = await presentChoice("event-panel", "🏠 우리집 앞", [
      { label: "🏠 집에 들어간다", value: true },
      { label: "🚶 조금 더 돌아다닌다", value: false },
    ], {
      body: `${minutesToClock(state.dayClock)} · 우리집(113동) 앞에 도착했다. 집에 들어갈까?`,
      speaker: "iroi",
      instant: true,
    });
  } finally {
    state.worldBusy = false;
    renderHomeHub();
  }
  if (enterHome) await returnHomeFrom3D({ forcedBedtime: false });
};

// ════════════════════════════════════════════════════════════════════════════
// ── 🛒 상점 시스템 (data/shops.json + data/items.json + item.csv 확장형 구조) ──
// 새 상점(신세계백화점·현대백화점·이마트 청계천점·동네 문구점 등)은 data/shops.json에
// 항목 하나만 추가하면 자동으로 3D 트리거와 구매 UI가 연결된다.
// ════════════════════════════════════════════════════════════════════════════
const STORE_FILTER_LABELS = {
  all: "전체",
  snack: "🍙 간식·회복",
  study: "✏️ 학습·문구",
  buff: "✨ 버프·특수",
  clothing: "👕 옷·코디",
};

function initShopsFromData(shopData) {
  state.shopData = shopData && typeof shopData === "object" ? shopData : { categories: {}, shops: [], plannedShops: [] };
  const cats = state.shopData.categories || {};
  const rawList = [
    ...(Array.isArray(state.shopData.shops) ? state.shopData.shops : []),
    ...(Array.isArray(state.shopData.plannedShops) ? state.shopData.plannedShops.filter((s) => s && s.enabled === true) : []),
  ];
  state.shops = rawList
    .filter((s) => s && s.enabled !== false && (s.place3dId != null || (Array.isArray(s.entryPos) && s.entryPos.length >= 2)))
    .map((s) => {
      const cat = cats[s.category] || {};
      return {
        ...s,
        categoryLabel: s.categoryLabel || cat.label || "상점",
        icon: s.icon || cat.icon || "🏪",
        speaker: s.speaker || cat.defaultSpeaker || "alba_kfc",
        greeting: s.greeting || cat.defaultGreeting || "어서오세요! 필요한 물건을 둘러보세요~",
        minutes: Number.isFinite(s.minutes) ? s.minutes : (cat.defaultMinutes ?? 5),
      };
    });
  state.shopMap = Object.fromEntries(state.shops.map((s) => [s.id, s]));
}

function mergeShopsIntoTriggers() {
  if (!state.world3dTriggers) state.world3dTriggers = { defaultRadiusRaw: 18, localTriggers: [] };
  if (!Array.isArray(state.world3dTriggers.localTriggers)) state.world3dTriggers.localTriggers = [];
  const existingShopIds = new Set(
    state.world3dTriggers.localTriggers.filter((t) => t.kind === "shop").map((t) => t.id)
  );
  state.shops.forEach((shop) => {
    if (existingShopIds.has(shop.id)) return;
    state.world3dTriggers.localTriggers.push({
      kind: "shop",
      id: shop.id,
      shopId: shop.id,
      name: shop.name,
      icon: shop.icon,
      place3dId: shop.place3dId ?? null,
      entryPos: shop.entryPos ?? null,
      radiusRaw: shop.radiusRaw ?? 18,
    });
  });
}

function resolveShopCatalog(shop) {
  const cat = state.shopData?.categories?.[shop.category] || {};
  const itemIds = [
    ...(Array.isArray(shop.itemIds) ? shop.itemIds : (Array.isArray(cat.defaultItemIds) ? cat.defaultItemIds : [])),
    ...(Array.isArray(shop.extraItemIds) ? shop.extraItemIds : []),
  ];
  const seenItem = new Set();
  const entries = [];
  itemIds.forEach((id) => {
    if (seenItem.has(id)) return;
    seenItem.add(id);
    const def = state.items.find((x) => x.id === id);
    if (!def) return;
    entries.push({
      entryKind: "item",
      id: def.id,
      name: def.name,
      icon: def.icon ?? "🎁",
      category: def.category || (def.buff ? "buff" : "study"),
      price: Math.max(0, Math.round((def.price ?? 0) * (1 - (shop.discount ?? 0)))),
      description: def.description ?? "",
      effectSummary: itemEffectSummary(def),
      isBuff: def.useType === "buff" || !!def.buff,
      buffDays: def.buff ? Math.max(1, Number(def.buff.durationDays ?? 1)) : 0,
      eatNow: !!def.eatNow,
      def,
    });
  });

  const clothIds = [
    ...(Array.isArray(shop.clothingIds) ? shop.clothingIds : (Array.isArray(cat.defaultClothingIds) ? cat.defaultClothingIds : [])),
    ...(Array.isArray(shop.extraClothingIds) ? shop.extraClothingIds : []),
  ];
  const seenCloth = new Set();
  clothIds.forEach((id) => {
    if (seenCloth.has(id)) return;
    seenCloth.add(id);
    const c = (state.clothing ?? []).find((x) => x.id === id);
    if (!c || !(c.price > 0)) return;
    const slotIcon = (typeof WARDROBE_SLOTS !== "undefined"
      ? WARDROBE_SLOTS.find((s) => s.id === c.slot)?.label.split(" ")[0]
      : null) ?? "👕";
    entries.push({
      entryKind: "clothing",
      id: c.id,
      name: c.name,
      icon: slotIcon,
      category: "clothing",
      price: Math.max(0, Math.round((c.price ?? 0) * (1 - (shop.discount ?? 0)))),
      description: c.description ?? "",
      effectSummary: Object.keys(c.effect ?? {}).length ? `착용 시 매일 ${signedEffectText(c.effect)}` : "멋진 코디 의상",
      isBuff: false,
      buffDays: 0,
      eatNow: false,
      def: c,
    });
  });

  return entries;
}

function openStoreModal(shop) {
  const modal = document.getElementById("store-modal");
  const titleEl = document.getElementById("store-title");
  const catBadgeEl = document.getElementById("store-cat-badge");
  const greetEl = document.getElementById("store-greeting");
  const walletEl = document.getElementById("store-wallet");
  const regularEl = document.getElementById("store-regular");
  const tabsEl = document.getElementById("store-tabs");
  const fbEl = document.getElementById("store-feedback");
  const gridEl = document.getElementById("store-grid");
  const closeBtn = document.getElementById("store-close");
  const closeX = document.getElementById("store-close-x");
  if (!modal || !gridEl) return Promise.resolve(0);

  const catalog = resolveShopCatalog(shop);
  const availCats = ["all", ...new Set(catalog.map((e) => e.category))];
  let activeCat = "all";
  let boughtCount = 0;

  if (titleEl) titleEl.textContent = `${shop.icon ?? "🏪"} ${shop.name}`;
  if (catBadgeEl) catBadgeEl.textContent = shop.categoryLabel || "상점";
  if (greetEl) greetEl.textContent = `"${shop.greeting}"`;
  if (fbEl) { fbEl.hidden = true; fbEl.textContent = ""; }

  const showFeedback = (msg) => {
    if (!fbEl) return;
    fbEl.hidden = false;
    fbEl.textContent = msg;
  };

  const countOwnedItem = (id) => (state.ownedItems || []).filter((x) => x === id).length;
  const isClothingBought = (id) => (state.wardrobe?.owned || []).includes(id);

  const updateHeaderMeta = () => {
    if (walletEl) walletEl.textContent = `💰 ${(state.character?.wallet ?? 0).toLocaleString()}원`;
    const visits = state.collection?.shops?.[shop.name] ?? 0;
    if (regularEl) {
      if (visits > 0) {
        regularEl.hidden = false;
        regularEl.textContent = `🤝 단골 ${visits}회`;
      } else {
        regularEl.hidden = true;
      }
    }
  };

  const handlePurchase = (entry, { eatImmediate = false } = {}) => {
    if (!state.character) return;
    if (state.character.wallet < entry.price) {
      showFeedback(`용돈이 부족해요! (${entry.price.toLocaleString()}원 필요)`);
      return;
    }
    if (entry.entryKind === "clothing") {
      const wardrobe = ensureWardrobeState();
      if (wardrobe.owned.includes(entry.id)) {
        showFeedback("이미 가지고 있는 옷이에요!");
        return;
      }
      state.character.wallet = Math.max(0, state.character.wallet - entry.price);
      wardrobe.owned.push(entry.id);
      boughtCount += 1;
      const bonus = window.onShopPurchase?.(shop.name) || "";
      renderStats(state.character);
      renderShop();
      saveGame();
      logLine(`${shop.name}에서 ${entry.name} 구매 (-${entry.price.toLocaleString()}원)`);
      diary(`${shop.name}에서 ${josa(entry.name, "을/를")} 샀다!`);
      showFeedback(`${entry.icon} ${entry.name}을(를) 구매했어요! 옷장과 '아이템 보기'에서 바로 입을 수 있어요.${bonus ? ` · 🤝 ${bonus}` : ""}`);
      renderGrid();
      return;
    }

    state.character.wallet = Math.max(0, state.character.wallet - entry.price);
    boughtCount += 1;
    const bonus = window.onShopPurchase?.(shop.name) || "";
    if (eatImmediate) {
      const res = useInventoryItem(entry.def, { fromBag: false });
      logLine(`${shop.name}에서 ${entry.name} 바로 사용 (-${entry.price.toLocaleString()}원)`);
      showFeedback(
        `${entry.icon} ${entry.def.reaction || `${entry.name}을(를) 바로 먹었어요!`}${res?.summaryText ? ` (${res.summaryText})` : ""}${bonus ? ` · 🤝 ${bonus}` : ""}`
      );
    } else {
      state.ownedItems.push(entry.id);
      renderStats(state.character);
      renderShop();
      saveGame();
      logLine(`${shop.name}에서 ${entry.name} 구매 (-${entry.price.toLocaleString()}원)`);
      diary(`${shop.name}에 들러서 ${josa(entry.name, "을/를")} 샀다.`);
      showFeedback(
        `${entry.icon} ${entry.name}을(를) 가방에 담았어요! (-${entry.price.toLocaleString()}원 · 보유 ${countOwnedItem(entry.id)}개)${bonus ? ` · 🤝 ${bonus}` : ""}`
      );
    }
    renderGrid();
  };

  const renderTabs = () => {
    if (!tabsEl) return;
    if (availCats.length <= 2) {
      tabsEl.hidden = true;
      tabsEl.innerHTML = "";
      return;
    }
    tabsEl.hidden = false;
    tabsEl.innerHTML = "";
    availCats.forEach((catKey) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `store-tab-btn${activeCat === catKey ? " active" : ""}`;
      btn.textContent = STORE_FILTER_LABELS[catKey] || catKey;
      btn.addEventListener("click", () => {
        activeCat = catKey;
        renderTabs();
        renderGrid();
      });
      tabsEl.appendChild(btn);
    });
  };

  const renderGrid = () => {
    updateHeaderMeta();
    gridEl.innerHTML = "";
    const filtered = activeCat === "all" ? catalog : catalog.filter((e) => e.category === activeCat);
    if (!filtered.length) {
      gridEl.innerHTML = `<p class="muted">진열된 상품이 없어요.</p>`;
      return;
    }
    const wallet = state.character?.wallet ?? 0;
    filtered.forEach((entry) => {
      const card = document.createElement("div");
      card.className = `store-item-card${entry.isBuff ? " is-buff" : ""}`;
      const isCloth = entry.entryKind === "clothing";
      const ownedCnt = isCloth ? (isClothingBought(entry.id) ? 1 : 0) : countOwnedItem(entry.id);
      const typeTag = isCloth
        ? `<span class="store-tag clothing">옷·착용</span>`
        : entry.isBuff
        ? `<span class="store-tag buff">버프 ${entry.buffDays}일</span>`
        : `<span class="store-tag instant">즉시</span>`;
      const ownedTag = ownedCnt > 0
        ? `<span class="store-tag owned">${isCloth ? "보유 중" : `보유 ${ownedCnt}`}</span>`
        : "";

      card.innerHTML = `
        <div class="store-item-top">
          <span class="store-item-icon">${entry.icon}</span>
          <div class="store-item-info">
            <div class="store-item-title-row">
              <span class="store-item-name"></span>
              ${typeTag}
              ${ownedTag}
            </div>
            <div class="store-item-desc"></div>
            <div class="store-item-effect"></div>
          </div>
        </div>
        <div class="store-item-bottom">
          <span class="store-item-price">${entry.price.toLocaleString()}원</span>
          <div class="store-item-actions"></div>
        </div>
      `;
      card.querySelector(".store-item-name").textContent = entry.name;
      card.querySelector(".store-item-desc").textContent = entry.description;
      card.querySelector(".store-item-effect").textContent = entry.effectSummary;

      const actions = card.querySelector(".store-item-actions");
      const canAfford = wallet >= entry.price;

      if (entry.eatNow) {
        const eatBtn = document.createElement("button");
        eatBtn.type = "button";
        eatBtn.className = "store-btn eat";
        eatBtn.textContent = "바로 먹기";
        eatBtn.disabled = !canAfford;
        eatBtn.addEventListener("click", () => handlePurchase(entry, { eatImmediate: true }));
        actions.appendChild(eatBtn);
      }

      const buyBtn = document.createElement("button");
      buyBtn.type = "button";
      buyBtn.className = "store-btn";
      if (isCloth && ownedCnt > 0) {
        buyBtn.textContent = "보유 중";
        buyBtn.disabled = true;
      } else {
        buyBtn.textContent = entry.eatNow ? "가방에 담기" : "구매";
        buyBtn.disabled = !canAfford;
        buyBtn.addEventListener("click", () => handlePurchase(entry, { eatImmediate: false }));
      }
      actions.appendChild(buyBtn);
      gridEl.appendChild(card);
    });
  };

  renderTabs();
  renderGrid();
  ensureInFullscreenHost(modal);
  modal.hidden = false;

  return new Promise((resolve) => {
    const finish = () => {
      modal.hidden = true;
      closeBtn?.removeEventListener("click", finish);
      closeX?.removeEventListener("click", finish);
      modal.removeEventListener("click", onBackdrop);
      window.removeEventListener("keydown", onKey);
      resolve(boughtCount > 0 ? (shop.minutes || 5) : 0);
    };
    const onBackdrop = (ev) => {
      if (ev.target === modal) finish();
    };
    const onKey = (ev) => {
      if (ev.key === "Escape") finish();
    };
    closeBtn?.addEventListener("click", finish);
    closeX?.addEventListener("click", finish);
    modal.addEventListener("click", onBackdrop);
    window.addEventListener("keydown", onKey);
  });
}

async function visitShop3D(shop, clock, { skipConfirm = false } = {}) {
  if (!shop) return 0;
  if (!skipConfirm) {
    const enter = await presentChoice(
      "event-panel",
      `${shop.icon ?? "🏪"} ${shop.name}`,
      [
        { label: `${shop.icon ?? "🛒"} 들어가서 쇼핑하기`, value: true },
        { label: "🚶 그냥 지나가기", value: false },
      ],
      {
        body: `${minutesToClock(clock)} · ${shop.name} (${shop.categoryLabel}) 앞이다. 들어가 볼까?\n(보유 용돈 ${(state.character?.wallet ?? 0).toLocaleString()}원)`,
        speaker: "iroi",
        instant: true,
      }
    );
    if (!enter) return 0;
  }
  if (shop.introId) await maybeShowIntro(shop.introId);
  return openStoreModal(shop);
}
window.openShopById = (shopId) => {
  const shop = state.shopMap?.[shopId];
  return shop ? openStoreModal(shop) : Promise.resolve(0);
};

// ════════════════════════════════════════════════════════════════════════════
// ── 2단계: 3D 근거리 장소 트리거 ↔ 기존 이벤트(학교·학원·도서관·핫플레이스·편의점·공원·극동미라주) ──
// ════════════════════════════════════════════════════════════════════════════
const CONVENIENCE_MENU_3D = [
  { icon: "🍙", name: "삼각김밥", price: 1200, minutes: 5, effect: { hunger: -25 }, reaction: "든든하다! 이제 다시 힘내서 뛰어다닐 수 있겠어~" },
  { icon: "🍜", name: "컵라면", price: 1500, minutes: 10, effect: { hunger: -35, stress: -4 }, reaction: "뜨끈한 국물 최고! 배가 꽉 찼어~" },
  { icon: "🧃", name: "시원한 음료수", price: 1000, minutes: 5, effect: { staminaNow: 15, hunger: -10 }, reaction: "시원하다! 기운이 펄펄 나네~" },
  { icon: "🍦", name: "아이스크림", price: 1000, minutes: 5, effect: { stress: -8, hunger: -10 }, reaction: "달콤해~ 기분이 확 좋아졌어!" },
];

async function visitConvenience3D(trig, clock) {
  const storeName = trig.name || "편의점";
  const albaSpeaker = trig.id === "cu" ? "alba_lotteria" : "alba_kfc";
  const albaName = `${storeName} 알바생`;
  await maybeShowIntro(trig.introId || trig.id);
  const options = [{ label: "그냥 지나가기", value: null }];
  CONVENIENCE_MENU_3D.forEach((item) => {
    options.push({
      label: `${item.icon} ${item.name} · ${item.price}원 · ${item.minutes}분`,
      value: item,
      disabled: state.character.wallet < item.price,
      hint: signedEffectText(item.effect),
    });
  });
  const item = await presentChoice("event-panel", `🏪 ${storeName}`, options, {
    body: `"어서오세요 ${storeName}입니다~ 간식이나 음료수 필요하신가요?"\n(지금 ${minutesToClock(clock)} · 용돈 ${state.character.wallet}원)`,
    tone: "hot",
    speaker: albaSpeaker,
    speakerName: albaName,
  });
  if (!item) return 0;
  state.character.wallet = Math.max(0, state.character.wallet - item.price);
  const applied = applyEffect(item.effect);
  renderStats(state.character);
  logLine(`${storeName}에서 ${item.name} (${item.price}원) — ${appliedText(applied)}`);
  diary(`${storeName}에 들러서 ${josa(item.name, "을/를")} 사 먹었다.`);
  const regularBonus = window.onShopPurchase?.(storeName) || ""; // 단골이 되면 덤을 준다
  await presentChoice("event-panel", `${item.icon} ${item.name}`, [{ label: "▶ 계속 걷기", value: true }], {
    body: `${item.reaction}\n(${appliedText(applied)})${regularBonus ? `\n🤝 ${regularBonus}` : ""}`,
    tone: "hot",
    speaker: "iroi",
  });
  return item.minutes;
}

// 학원 1회 수업/자율학습 실행 (2단계 근거리 학원 + 3단계 원거리 학원 공용)
async function runAcademySession(academy, { block = null, clock = state.dayClock, allowShuttle = true } = {}) {
  const dow = weekdayOf(state.day);
  const cat = state.categoryMap[academy.categoryId];
  const startMin = block ? Math.max(clock, block.startMin) : clock;
  const endMin = block ? Math.max(startMin + 30, block.endMin) : Math.min(BEDTIME_MIN, startMin + ACADEMY_LESSON_MIN);
  const registered = academyClassOpen(academy, dow, startMin, endMin);

  await maybeShowIntro(cat?.introId);
  if (cat?.id === "martial_arts" && !state.taekwondoDobokGiven) {
    state.taekwondoDobokGiven = true;
    const wardrobe = ensureWardrobeState();
    if (!wardrobe.owned.includes("set_15")) wardrobe.owned.push("set_15");
    await teacherSays(
      cat?.teacher ?? "taekwondo_master",
      `${cat?.icon ?? "🥋"} ${academy.name}`,
      `"로이는 태권도 학원에 처음 오는구나? 자 이 태권도 도복을 받으렴! 앞으로 도장에 올 때는 이 도복을 입고 와야 해!"`,
      "네!"
    );
    logLine(`${minutesToClock(startMin)} 태권도 사범님께 태권도복을 선물 받았다`);
    diary("태권도 학원에 처음 가서 사범님께 태권도복을 선물로 받았다!");
  }
  if (registered) {
    await teacherSays(
      cat?.teacher ?? "teacher",
      `${cat?.icon ?? "🏫"} ${academy.name}`,
      `"${cat?.greeting ?? "로이야, 어서 와! 오늘도 열심히 해 보자~"}"`,
      "네!"
    );
  } else {
    const hours = academy.hours;
    await teacherSays(
      cat?.teacher ?? "teacher",
      `${cat?.icon ?? "🏫"} ${academy.name}`,
      `"어? 로이야, 지금은 수업 시간이 아니야${hours ? `(수업은 ${hours.open}~${hours.close})` : ""}. 오늘은 자율학습 하고 가렴~"`,
      "네!"
    );
  }
  const waitLabel = registered ? `${academy.name} 수업` : `${academy.name} 자율학습`;
  await waitUntil(startMin, endMin, waitLabel, WAIT_PHASE_MS, sceneForAcademy(academy.categoryId, registered));
  if (registered) applyAcademyEffects(academy);
  else applyAutonomousStudy(academy);

  const doneSet = new Set(state.completedBlockIds ?? []);
  if (block) doneSet.add(block.id);
  else {
    // 예정된 학원 블록이 오늘 시간표에 있으면 함께 완료 처리
    const matched = planFor(state.day).find((b) => b.kind === "academy" && b.academyId === academy.id && !doneSet.has(b.id));
    if (matched) doneSet.add(matched.id);
  }
  state.completedBlockIds = [...doneSet];

  let nextClock = endMin;
  let takeShuttleHome = false;
  state.lastAcademyName = academy.name;
  if (allowShuttle && state.character.condition.stress < STRESS_ILLNESS_THRESHOLD && nextClock < BEDTIME_MIN) {
    const how = await presentChoice(
      "event-panel",
      `${academy.name} 끝`,
      [
        { label: "🚌 하원버스 타고 집으로", value: "shuttle" },
        { label: "🚶 하원버스 안 타고 개별 이동", value: "walk" },
      ],
      { body: "\"오늘 수업 끝! 수고했어. 로이는 하원버스 타고 갈 거니?\"", speaker: cat?.teacher ?? "teacher" }
    );
    if (how === "shuttle") {
      nextClock = Math.min(BEDTIME_MIN, nextClock + 10);
      logLine(`${minutesToClock(nextClock)} 하원버스에 탔다`);
      diary("수업이 끝나고 하원버스를 타고 집에 왔다.");
      takeShuttleHome = true;
    } else {
      logLine(`${minutesToClock(nextClock)} 하원버스를 타지 않고 개별적으로 이동한다`);
    }
  }
  return { endClock: nextClock, takeShuttleHome };
}

// 금북초등학교(66) 진입 시 오늘 남은 학교·방과후·돌봄 일정을 순서대로 실행한다
async function runSchoolAt3D() {
  const dow = weekdayOf(state.day);
  const doneSet = new Set(state.completedBlockIds ?? []);
  const schoolKinds = new Set(["school", "afterschool", "care"]);
  const pending = planFor(state.day)
    .filter((b) => schoolKinds.has(b.kind) && !doneSet.has(b.id))
    .sort((a, b) => a.startMin - b.startMin);

  if (!pending.length) {
    window.show3DToast?.("🏫 오늘은 남은 학교 일정이 없어요", 2200);
    return;
  }
  const first = pending.find((b) => state.dayClock < b.endMin);
  if (!first) {
    window.show3DToast?.("🏫 오늘 학교 수업 시간이 이미 지났어요", 2400);
    return;
  }
  const firstDisp = blockDisplay(first);
  const enter = await presentChoice("event-panel", "🏫 금북초등학교", [
    { label: `🏫 학교에 들어간다 (${firstDisp.label})`, value: true },
    { label: "🚶 나중에 올게요", value: false },
  ], {
    body: `${minutesToClock(state.dayClock)} · 금북초등학교 교문 앞이다. 지금 들어갈까?`,
    speaker: "iroi",
    instant: true,
  });
  if (!enter) return;

  let curBlock = first;
  let stayedAtSchool = false;
  while (curBlock) {
    const late = !stayedAtSchool && state.dayClock > lateThresholdFor(curBlock);
    logLine(`${minutesToClock(state.dayClock)} 금북초등학교 ${blockDisplay(curBlock).label}${late ? " — 지각" : ""}`);
    if (late && curBlock.kind === "school") {
      applyEffect({ diligence: -LATE_DILIGENCE_PENALTY });
      renderStats(state.character);
      logLine(`지각해서 선생님께 주의를 받았다 (성실성 -${LATE_DILIGENCE_PENALTY})`);
      diary("학교에 늦어서 선생님께 주의를 받았다. 내일은 일찍 일어나야지.");
    } else if (curBlock.kind === "school" && state.dayClock >= SCHOOL_START_MIN && !stayedAtSchool) {
      diary("학교에 늦지 않게 도착했다.");
    }

    if (curBlock.kind === "school") {
      state.dayClock = await runSchoolBlock(curBlock, state.dayClock, dow, late);
    } else if (curBlock.kind === "afterschool") {
      state.dayClock = await runAfterschoolBlock(curBlock, state.dayClock);
    } else if (curBlock.kind === "care") {
      state.dayClock = await runCareBlock(curBlock, state.dayClock);
    }
    doneSet.add(curBlock.id);
    state.completedBlockIds = [...doneSet];
    stayedAtSchool = true;

    if (state.character.condition.stress >= STRESS_ILLNESS_THRESHOLD || state.dayClock >= BEDTIME_MIN) break;

    // 바로 이어지는 학교 내 다음 일정(정규수업 → 방과후 / 돌봄)이 있으면 자연스럽게 연계
    const nextInSchool = pending.find((b) => !doneSet.has(b.id) && b.startMin <= state.dayClock + 30 && state.dayClock < b.endMin);
    if (!nextInSchool) break;
    curBlock = nextInSchool;
  }
  // 하굣길에 친한 친구가 "같이 가자!" 할 때가 있다(collection.js)
  if (stayedAtSchool && state.character.condition.stress < STRESS_ILLNESS_THRESHOLD && state.dayClock < BEDTIME_MIN) await window.afterSchoolFriendWalk?.();
}

function triggerOptionLabel(trig) {
  if (trig.kind === "school") return "🏫 금북초등학교";
  if (trig.kind === "library") return "📚 성동구립금호도서관";
  if (trig.kind === "shop") {
    const shop = state.shopMap?.[trig.shopId || trig.id];
    return `${shop?.icon ?? trig.icon ?? "🏪"} ${shop?.name ?? trig.name ?? trig.id}`;
  }
  if (trig.kind === "convenience") return `🏪 ${trig.name || "편의점"}`;
  if (trig.kind === "park") return `🌳 ${trig.name || "공원"}`;
  if (trig.kind === "academy") {
    const ac = state.academies.find((a) => a.id === trig.id);
    const cat = ac ? state.categoryMap[ac.categoryId] : null;
    return `${cat?.icon ?? "🏫"} ${ac?.name ?? trig.id}`;
  }
  if (trig.kind === "hotplace") {
    const hp = (state.hotplaces?.length ? state.hotplaces : state.hotplaceDefs ?? []).find((h) => h.id === trig.id);
    return `${hp?.icon ?? "🍽️"} ${hp?.name ?? trig.id}`;
  }
  return trig.name || trig.id;
}

// 3D 근거리 장소 트리거 진입 시 neighborhood3d.js가 호출한다
window.on3DPlaceTrigger = async function on3DPlaceTrigger(triggers) {
  if (!state.character || state.worldBusy || state.dayRunning || window.isErrandActive?.()) return;
  if (!Array.isArray(triggers) || !triggers.length) return;
  ensureTodayInitialized();

  // 하루 1회 추억장소 등 이미 완료된 트리거는 조용히 걸러낸다
  const applicable = triggers.filter((t) => {
    if (t.kind === "placeEvent") {
      const pe = state.placeEvents.find((p) => p.id === t.id);
      return !!pe && !pe.doneToday;
    }
    return true;
  });
  if (!applicable.length) return;

  state.worldBusy = true;
  let takeShuttleHome = false;
  try {
    let trig = applicable[0];
    const pickedFromMenu = applicable.length > 1;
    // 롯데마트(쇼핑+하이파이브미술+롯데리아), 아담리즈·CU 등 복합 건물은 선택지로 분기
    if (pickedFromMenu) {
      const pick = await presentChoice(
        "event-panel",
        "🏢 어디로 들어갈까?",
        [
          ...applicable.map((t) => ({ label: triggerOptionLabel(t), value: t })),
          { label: "🚶 그냥 지나가기", value: null },
        ],
        { body: `${minutesToClock(state.dayClock)} · 건물 앞에 도착했다. 어디로 들어갈까?`, speaker: "iroi", instant: true }
      );
      if (!pick) return;
      trig = pick;
    }

    const goal = nextScheduledGoal3D();
    state.walkPurpose = goal ? `${goal.label}에 가야` : "동네 구경을 해야";

    if (trig.kind === "school") {
      await runSchoolAt3D();
    } else if (trig.kind === "shop") {
      const shop = state.shopMap?.[trig.shopId || trig.id];
      if (shop) {
        const mins = await visitShop3D(shop, state.dayClock, { skipConfirm: pickedFromMenu });
        state.dayClock = Math.min(BEDTIME_MIN, state.dayClock + (mins || 0));
      }
    } else if (trig.kind === "academy") {
      const academy = state.academies.find((a) => a.id === trig.id);
      if (!academy) return;
      const doneSet = new Set(state.completedBlockIds ?? []);
      const scheduledBlock = planFor(state.day).find(
        (b) => b.kind === "academy" && b.academyId === academy.id && !doneSet.has(b.id)
      ) ?? null;
      const cat = state.categoryMap[academy.categoryId];
      const subText = scheduledBlock
        ? `오늘 예정 시간 ${minutesToClock(scheduledBlock.startMin)}~${minutesToClock(scheduledBlock.endMin)}`
        : academy.hours
        ? `운영 ${academy.hours.open}~${academy.hours.close} (1시간 수업/자율학습)`
        : "1시간 수업/자율학습";
      const enter = await presentChoice(
        "event-panel",
        `${cat?.icon ?? "🏫"} ${academy.name}`,
        [
          { label: "🏫 들어가서 수업/공부하기", value: true },
          { label: "🚶 그냥 지나가기", value: false },
        ],
        { body: `${minutesToClock(state.dayClock)} · ${academy.name} 앞이다.\n(${subText})`, speaker: "iroi", instant: true }
      );
      if (enter) {
        const res = await runAcademySession(academy, { block: scheduledBlock, clock: state.dayClock });
        state.dayClock = res.endClock;
        takeShuttleHome = res.takeShuttleHome;
      }
    } else if (trig.kind === "library") {
      const lib = state.libraries?.[0] ?? { id: "geumho_library", name: "성동구립금호도서관", icon: "📚" };
      const mins = await visitLibrary(lib, state.dayClock);
      state.dayClock = Math.min(BEDTIME_MIN, state.dayClock + (mins || 0));
    } else if (trig.kind === "hotplace") {
      const hp =
        state.hotplaces?.find((h) => h.id === trig.id) ??
        state.hotplaceDefs?.find((h) => h.id === trig.id);
      if (hp) {
        const mins = await visitHotplace(hp, state.dayClock);
        state.dayClock = Math.min(BEDTIME_MIN, state.dayClock + (mins || 0));
      }
    } else if (trig.kind === "convenience") {
      const mins = await visitConvenience3D(trig, state.dayClock);
      state.dayClock = Math.min(BEDTIME_MIN, state.dayClock + (mins || 0));
    } else if (trig.kind === "park") {
      const park = { id: trig.id, name: trig.name || "공원", icon: "🌳" };
      const meetupMatch =
        state.friendMeetup &&
        (state.friendMeetup.parkId === park.id || state.friendMeetup.parkName === park.name);
      const mins = meetupMatch
        ? await meetFriendAtPark(park, state.friendMeetup, state.dayClock)
        : await visitPark(park, state.dayClock);
      state.dayClock = Math.min(BEDTIME_MIN, state.dayClock + (mins || 0));
    } else if (trig.kind === "placeEvent") {
      const pe = state.placeEvents.find((p) => p.id === trig.id);
      if (pe && !pe.doneToday) {
        pe.doneToday = true;
        const mins = await runPlaceMemory(pe, state.dayClock);
        state.dayClock = Math.min(BEDTIME_MIN, state.dayClock + (mins || 0));
      }
    }

    window.syncNeighborhoodClock?.(state.dayClock);
    renderStats(state.character);
    saveGame();
  } finally {
    if (typeof hideScene === "function") hideScene();
    state.worldBusy = false;
    renderHomeHub();
  }

  if (takeShuttleHome) {
    // 바로 집으로 옮기지 않고 3D에서 학원 하원버스를 타고 집 앞까지 간 다음 집에 들어간다
    await rideAcademyShuttle3D();
    await returnHomeFrom3D({ forcedBedtime: false });
  } else if (state.character.condition.stress >= STRESS_ILLNESS_THRESHOLD) {
    await returnHomeFrom3D({ gotSick: true });
  } else if (state.dayClock >= BEDTIME_MIN) {
    await returnHomeFrom3D({ forcedBedtime: true });
  }
};

// ════════════════════════════════════════════════════════════════════════════
// 3D 자유 외출 3단계: 신금호역 원거리 지하철 이동 게이트 & 3D NPC 조우 → events.json 직결
// ════════════════════════════════════════════════════════════════════════════
async function runRemoteActivity3D(activity, { block = null, clock = state.dayClock } = {}) {
  if (!activity) return clock;
  const openMin = activity.hours ? clockToMinutes(activity.hours.open) : 0;
  const closeMin = activity.hours ? clockToMinutes(activity.hours.close) : 24 * 60;
  if (activity.hours && (clock < openMin || clock >= closeMin)) {
    await presentChoice("event-panel", `${activity.icon} ${activity.name}`, [{ label: "▶ 신금호역으로 돌아가기", value: true }], {
      body: `${activity.place ?? activity.name} 문이 닫혀 있다… (운영 ${activity.hours.open}~${activity.hours.close})`,
      speaker: "iroi",
    });
    return clock;
  }

  const startMin = block ? Math.max(clock, block.startMin) : clock;
  const durationMin = block ? Math.max(30, block.endMin - startMin) : (activity.durationMin ?? 60);
  const endMin = Math.min(BEDTIME_MIN, startMin + durationMin);
  await waitUntil(startMin, endMin, `${activity.name} 중`, WAIT_PHASE_MS, sceneForActivity(activity.id));
  applyActivityEffects(activity);

  const doneSet = new Set(state.completedBlockIds ?? []);
  if (block) doneSet.add(block.id);
  else {
    const matched = planFor(state.day).find((b) => b.kind === "activity" && b.activityId === activity.id && !doneSet.has(b.id));
    if (matched) doneSet.add(matched.id);
  }
  state.completedBlockIds = [...doneSet];

  await presentChoice("event-panel", `${activity.icon} ${activity.name}`, [{ label: "▶ 신금호역으로 돌아가기", value: true }], {
    body: `${minutesToClock(endMin)} · ${activity.name}을(를) 마쳤다!`,
    speaker: "iroi",
  });
  return endMin;
}

async function runCompanyVisit3D(clock) {
  const visit = state.phone?.companyVisit;
  if (!visit) return clock;
  if (!isWeekday(state.day) || clock >= PARENTS_HOME_MIN) {
    await presentChoice("event-panel", `🏢 ${visit.placeName} 앞`, [{ label: "▶ 신금호역으로 돌아가기", value: true }], {
      body: !isWeekday(state.day)
        ? `오늘은 주말이라 ${visit.placeName}에 엄마·아빠가 안 계신다!`
        : `${minutesToClock(clock)} · 이미 퇴근 시간이라 엄마·아빠가 회사에 안 계신다!`,
      speaker: "iroi",
    });
    return clock;
  }
  if (state.companyVisitedToday) {
    await presentChoice("event-panel", `🏢 ${visit.placeName} 앞`, [{ label: "▶ 신금호역으로 돌아가기", value: true }], {
      body: "오늘은 이미 회사 앞에서 엄마·아빠를 만났다!",
      speaker: "iroi",
    });
    return clock;
  }
  const momContact = state.phone?.contacts?.find((c) => c.id === "mom");
  const dadContact = state.phone?.contacts?.find((c) => c.id === "dad");
  const options = [];
  if (momContact) options.push({ label: "👩 엄마에게 전화하기", value: momContact });
  if (dadContact) options.push({ label: "👨 아빠에게 전화하기", value: dadContact });
  options.push({ label: "🚶 그냥 돌아가기", value: null });
  const target = await presentChoice("event-panel", `🏢 ${visit.placeName} 앞`, options, {
    body: `${minutesToClock(clock)} · ${visit.placeName} 앞에 도착했다! 누구에게 전화할까?`,
    tone: "phone",
    speaker: "iroi",
    instant: true,
  });
  if (!target) return clock;
  const mins =
    visit.persuade && target.id === visit.persuade.contactId
      ? await offerMomCompanyOptions(target, visit, clock)
      : await visitParentsCompany(target, visit);
  return Math.min(BEDTIME_MIN, clock + (mins || 0));
}

// 신금호역(200, 211) 진입 시 원거리 목적지(압구정·대치·강동·노원·왕십리 등) 지하철 이동 게이트
window.on3DRemoteGate = async function on3DRemoteGate(placeId = null, { legacy = false } = {}) {
  if (!state.character || state.worldBusy || state.dayRunning || window.isErrandActive?.()) return;
  // 🚇 지하철 노선도(subway.js)를 먼저 띄운다 — 거기서 "학원·나들이 목록"을 고르면 아래 예전 목록으로 이어진다
  if (!legacy && window.openSubwayGate) {
    const r = await window.openSubwayGate(placeId);
    if (r !== "legacy") return;
    if (state.worldBusy) return;
  }
  const gate = state.world3dTriggers?.remoteGate;
  if (!gate || !Array.isArray(gate.destinations) || !gate.destinations.length) return;
  ensureTodayInitialized();

  state.worldBusy = true;
  let takeShuttleHome = false;
  try {
    const fare = gate.fare ?? SUBWAY_FARE;
    const doneSet = new Set(state.completedBlockIds ?? []);
    const pendingBlocks = planFor(state.day).filter((b) => !doneSet.has(b.id));
    const scheduledMatchFor = (dest) =>
      pendingBlocks.find(
        (b) =>
          (dest.kind === "academy" && b.kind === "academy" && b.academyId === dest.id) ||
          (dest.kind === "activity" && b.kind === "activity" && b.activityId === dest.id)
      ) ?? null;

    const groupTitle = {
      academy: "🏫 원거리 학원",
      activity: "🧺 원거리 심부름 · 나들이",
      company: "🏢 부모님 회사",
      hotplace: "🍔 원거리 핫플레이스",
    };

    const options = [{ label: "🚶 나중에 탈게요", value: null }];
    // 서울 명소·문화유산 나들이(collection.js) — 원래 행선지 뒤에 붙인다
    for (const dest of [...gate.destinations, ...(window.getLandmarkGateDestinations?.() ?? [])]) {
      const matched = scheduledMatchFor(dest);
      const canAfford = state.character.wallet >= fare;
      const hintParts = [];
      if (matched) hintParts.push(`⭐ 오늘 예정 ${minutesToClock(matched.startMin)}`);
      hintParts.push(`편도 ${dest.travelMin}분 · ${fare}원`);
      if (!canAfford) hintParts.push("용돈 부족");
      options.push({
        label: dest.label,
        value: dest,
        disabled: !canAfford,
        hint: hintParts.join(" · "),
        group: matched ? "⭐ 오늘 예정된 원거리 일정" : dest.groupTitle ?? groupTitle[dest.kind] ?? "🚇 원거리 이동",
      });
    }

    // 오늘 예정된 원거리 일정이 있으면 "나중에 탈게요" 바로 뒤에 우선 배치
    const firstOpt = options[0];
    const scheduledOpts = options.slice(1).filter((o) => o.group === "⭐ 오늘 예정된 원거리 일정");
    const otherOpts = options.slice(1).filter((o) => o.group !== "⭐ 오늘 예정된 원거리 일정");
    const orderedOptions = [firstOpt, ...scheduledOpts, ...otherOpts];

    const dest = await presentChoice("event-panel", "🚇 신금호역 — 어디로 갈까?", orderedOptions, {
      body: `${minutesToClock(state.dayClock)} · 지하철 요금 편도 ${fare}원 (용돈 ${state.character.wallet}원)`,
      tone: "event",
      speaker: "iroi",
      instant: true,
    });
    if (!dest) return;

    // 가는 길 요금 차감 + 이동 페이드
    state.character.wallet = Math.max(0, state.character.wallet - fare);
    state.dayClock = Math.min(BEDTIME_MIN, state.dayClock + (dest.travelMin ?? 15));
    renderStats(state.character);
    logLine(`${minutesToClock(state.dayClock)} 🚇 신금호역에서 지하철로 ${dest.label} 도착 (요금 ${fare}원)`);
    await quickFade(`🚇 ${dest.label} 이동 중…`, () => {
      window.syncNeighborhoodClock?.(state.dayClock);
    });

    const goal = nextScheduledGoal3D();
    state.walkPurpose = goal ? `${goal.label}에 가야` : "동네 구경을 해야";

    if (dest.kind === "academy") {
      const academy = state.academies.find((a) => a.id === dest.id);
      if (academy) {
        const res = await runAcademySession(academy, {
          block: scheduledMatchFor(dest),
          clock: state.dayClock,
          allowShuttle: true,
        });
        state.dayClock = res.endClock;
        takeShuttleHome = res.takeShuttleHome;
      }
    } else if (dest.kind === "activity") {
      const activity = state.activities.find((a) => a.id === dest.id);
      if (activity) {
        state.dayClock = await runRemoteActivity3D(activity, {
          block: scheduledMatchFor(dest),
          clock: state.dayClock,
        });
      }
    } else if (dest.kind === "landmark") {
      state.dayClock = await window.runLandmarkTrip(dest.id, state.dayClock);
    } else if (dest.kind === "company") {
      state.dayClock = await runCompanyVisit3D(state.dayClock);
    } else if (dest.kind === "hotplace") {
      const hp =
        state.hotplaces?.find((h) => h.id === dest.id) ??
        state.hotplaceDefs?.find((h) => h.id === dest.id);
      if (hp) {
        const mins = await visitHotplace(hp, state.dayClock);
        state.dayClock = Math.min(BEDTIME_MIN, state.dayClock + (mins || 0));
      }
    }

    // 하원버스·몸살·취침 시간이 아니면 지하철로 신금호역 복귀 (돌아올 요금이 부족해도 비상 복귀 허용)
    if (!takeShuttleHome && state.character.condition.stress < STRESS_ILLNESS_THRESHOLD && state.dayClock < BEDTIME_MIN) {
      const returnPaid = Math.min(state.character.wallet, fare);
      state.character.wallet = Math.max(0, state.character.wallet - returnPaid);
      state.dayClock = Math.min(BEDTIME_MIN, state.dayClock + (dest.travelMin ?? 15));
      renderStats(state.character);
      logLine(
        returnPaid < fare
          ? `${minutesToClock(state.dayClock)} 🚇 역무원 아저씨 도움으로 신금호역에 무사히 돌아왔다`
          : `${minutesToClock(state.dayClock)} 🚇 지하철을 타고 신금호역으로 돌아왔다 (요금 ${returnPaid}원)`
      );
      await quickFade("🚇 신금호역으로 돌아왔다…", () => {
        window.syncNeighborhoodClock?.(state.dayClock);
      });
    } else {
      window.syncNeighborhoodClock?.(state.dayClock);
    }

    renderStats(state.character);
    saveGame();
  } finally {
    if (typeof hideScene === "function") hideScene();
    state.worldBusy = false;
    renderHomeHub();
  }

  if (takeShuttleHome) {
    // 바로 집으로 옮기지 않고 3D에서 학원 하원버스를 타고 집 앞까지 간 다음 집에 들어간다
    await rideAcademyShuttle3D();
    await returnHomeFrom3D({ forcedBedtime: false });
  } else if (state.character.condition.stress >= STRESS_ILLNESS_THRESHOLD) {
    await returnHomeFrom3D({ gotSick: true });
  } else if (state.dayClock >= BEDTIME_MIN) {
    await returnHomeFrom3D({ forcedBedtime: true });
  }
};

// 3D 동네 NPC(불량배·수상한 행인·친구)와 조우 시 본편 events.json 대화창 직결
window.on3DNpcEncounter = async function on3DNpcEncounter(npcKind, { eventId = null } = {}) {
  if (!state.character || state.worldBusy || state.dayRunning || window.isErrandActive?.()) return;
  ensureTodayInitialized();

  const resolvedId =
    eventId ??
    (npcKind === "bully"
      ? "bully"
      : npcKind === "stranger"
      ? "stranger"
      : npcKind === "friend"
      ? Math.random() < 0.72
        ? "friend_meet"
        : "poor_friend"
      : null);
  if (!resolvedId) return;

  state.worldBusy = true;
  try {
    const mins = await runEventById(resolvedId, state.dayClock);
    state.dayClock = Math.min(BEDTIME_MIN, state.dayClock + (mins || 0));
    window.syncNeighborhoodClock?.(state.dayClock);
    renderStats(state.character);
    saveGame();
  } finally {
    if (typeof hideScene === "function") hideScene();
    state.worldBusy = false;
    renderHomeHub();
  }

  if (state.character.condition.stress >= STRESS_ILLNESS_THRESHOLD) {
    await returnHomeFrom3D({ gotSick: true });
  } else if (state.dayClock >= BEDTIME_MIN) {
    await returnHomeFrom3D({ forcedBedtime: true });
  }
};

function syncMapPosFrom3D() {
  const liveEl = document.getElementById("map-live-loc");
  const backBtn = document.getElementById("map-return-3d-btn");
  const pos3d = state.outdoors ? window.get3DCharacterLatLng?.() : null;
  if (pos3d && Number.isFinite(pos3d.lat) && Number.isFinite(pos3d.lng)) {
    state.charPos = { lat: pos3d.lat, lng: pos3d.lng };
    if (state.charOverlay && typeof kakao !== "undefined" && kakao.maps) {
      state.charOverlay.setPosition(new kakao.maps.LatLng(pos3d.lat, pos3d.lng));
    }
    state.sprite?.el?.classList.add("live-3d-pos");
    if (state.sprite?.bubble && !state.dayRunning) {
      if (pos3d.flying) {
        state.sprite.bubble.textContent = "🪽";
        state.sprite.bubble.hidden = false;
      } else if (pos3d.ridingBus) {
        state.sprite.bubble.textContent = "🚌";
        state.sprite.bubble.hidden = false;
      } else {
        state.sprite.bubble.hidden = true;
      }
    }
    if (liveEl) {
      const modeTag = pos3d.flying
        ? `🪽 비행 상공 ${pos3d.altM}m`
        : pos3d.ridingBus
        ? "🚌 버스 이동 중"
        : "🚶 도보 이동 중";
      liveEl.textContent = `📍 현재 위치 · ${modeTag} · ${pos3d.lat.toFixed(5)}, ${pos3d.lng.toFixed(5)}`;
      liveEl.hidden = false;
    }
    if (backBtn) backBtn.hidden = false;
    return pos3d;
  }
  state.sprite?.el?.classList.remove("live-3d-pos");
  if (state.sprite?.bubble && !state.dayRunning) state.sprite.bubble.hidden = true;
  if (liveEl) liveEl.hidden = true;
  if (backBtn) backBtn.hidden = true;
  return null;
}

function showView(name) {
  // 캐시된 옛 index.html에는 "내 방" 화면이 없으니 그때는 주간 일정으로 대신 연다
  if (!document.getElementById(`view-${name}`)) name = "schedule";
  document.querySelectorAll(".view").forEach((el) => {
    el.hidden = el.id !== `view-${name}`;
  });
  document.querySelectorAll(".nav-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.view === name);
  });
  document.getElementById("main-view").dataset.view = name;

  if (name === "home") {
    state.outdoors = false;
    randomizeRoomCharacter();
    renderHomeHub();
    window.renderRoomDecor?.(); // 방 꾸미기·성장 트로피·대표 칭호
    setTimeout(() => window.collectionHomeTick?.(), 700); // 통지표·엔딩·생일 초대 등 쌓인 일
  }
  if (name === "badges") window.renderCollectionView?.();

  if (name === "exam" && typeof renderExamView === "function") renderExamView();
  if (name === "album") renderAlbumView();

  if (name === "neighborhood" && typeof window.initNeighborhood3D === "function") {
    ensureTodayInitialized();
    state.outdoors = true;
    window.initNeighborhood3D();
    window.syncNeighborhoodClock?.(state.dayClock);
  } else if (typeof window.pauseNeighborhood3D === "function") {
    window.pauseNeighborhood3D();
  }

  if (name === "map") {
    syncMapPosFrom3D();
    if (state.map) {
      const recenter = () => {
        state.map.relayout();
        if (state.charPos && typeof kakao !== "undefined" && kakao.maps) {
          state.map.setCenter(new kakao.maps.LatLng(state.charPos.lat, state.charPos.lng));
        }
      };
      recenter();
      requestAnimationFrame(recenter);
    }
  }

  syncMainBgm();
}

// 메인 화면(내 방) — 들어올 때마다 안경 쓴/안 쓴 이로이 중 하나를 무작위로 보여준다
const ROOM_CHAR_IMAGES = ["img/characters/roy_n_9_stand.webp", "img/characters/roy_g_9_stand.webp"];
function randomizeRoomCharacter() {
  // 옷장(wardrobe.js)이 있으면 나이별 사진 + 입은 옷까지 그린다
  if (typeof refreshRoomAvatar === "function") {
    refreshRoomAvatar(true);
    if (typeof renderWardrobe === "function") renderWardrobe(); // 상점에서 산 옷이 바로 보이게
    return;
  }
  const img = document.getElementById("room-char");
  if (!img) return;
  img.src = ROOM_CHAR_IMAGES[Math.floor(Math.random() * ROOM_CHAR_IMAGES.length)];
}

// 설치한 앱(PWA)을 아직 예전 설정(standalone)으로 열었을 때만, 첫 터치에 전체화면으로 바꾼다.
// manifest가 fullscreen으로 적용되면 이미 전체화면이라 아무것도 하지 않는다.
function wireAppFullscreen() {
  const isInstalledWindow = window.matchMedia?.("(display-mode: standalone)").matches;
  const el = document.documentElement;
  if (!isInstalledWindow || !el.requestFullscreen) return;
  const goFullscreen = () => {
    if (document.fullscreenElement) return;
    el.requestFullscreen({ navigationUI: "hide" }).catch(() => {});
  };
  document.addEventListener("pointerdown", goFullscreen, { once: true });
  // 다른 앱에 갔다 오면 전체화면이 풀리므로, 돌아와서 다시 터치하면 또 전체화면으로
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible" && !document.fullscreenElement) {
      document.addEventListener("pointerdown", goFullscreen, { once: true });
    }
  });
}

// 지도의 이로이 얼굴 버튼 — 누르면 기본 축척으로 돌아가고 이로이를 지도 정중앙에 둔다
function wireMapRecenter() {
  const btn = document.getElementById("map-recenter-btn");
  if (btn) {
    btn.addEventListener("click", () => {
      syncMapPosFrom3D();
      if (!state.map) return;
      const pos = state.charPos ?? state.positions.home;
      if (!pos) return;
      state.map.setLevel(MAP_ZOOM_LEVEL);
      state.map.setCenter(new kakao.maps.LatLng(pos.lat, pos.lng));
    });
  }
  document.getElementById("map-return-3d-btn")?.addEventListener("click", () => {
    if (state.worldBusy) return;
    showView("neighborhood");
  });
}

// ── 최근 능력치 변화: 하루가 넘어갈 때마다 능력치를 기록(최근 8일)해서 7일 전과 비교 ──
const STAT_HISTORY_DAYS = 8;
function recordStatSnapshot() {
  if (!state.character?.stats) return;
  const hist = (state.statHistory ?? []).filter((h) => h.day > state.day - STAT_HISTORY_DAYS && h.day !== state.day);
  hist.push({ day: state.day, stats: { ...state.character.stats } });
  state.statHistory = hist;
}
function recentStatGain(key, lookbackDays = 7) {
  const past = (state.statHistory ?? []).filter((h) => h.day >= state.day - lookbackDays && h.day < state.day).sort((a, b) => a.day - b.day)[0];
  if (!past) return 0;
  return (state.character.stats[key] ?? 0) - (past.stats[key] ?? 0);
}

// ── 방에서 이로이를 누르면 말풍선 ──
const ROOM_TALK_GENERAL = [
  "오늘은 뭐 하고 놀까?",
  "엄마, 오늘 저녁 메뉴 뭐예요?",
  "포켓몬카드 더 모으고 싶다~",
  "로블록스 레벨 올려야 하는데…",
  "이 옷 어때? 멋지지?",
  "숙제는… 이따가 할게요!",
  "친구들 보고 싶다~",
  "나중에 커서 뭐가 될까?",
  "어디로 여행 가고 싶다!",
  "용돈 모아서 레고 살 거야!",
  "헤헤, 간지러워요!",
  "오늘 학교에서 재밌는 일 있었어!",
];
const ROOM_TALK_STAT_GAIN = {
  diligence: "성실한 어린이가 될 거예요!",
  stamina: "요즘 체력이 엄청 좋아졌어! 하나도 안 힘들어!",
  power: "힘이 세졌어! 팔씨름하면 다 이길 것 같아!",
  agility: "나 엄청 빨라졌어! 술래잡기 자신 있어!",
  dexterity: "손재주가 늘었어! 뭐든 만들 수 있을 것 같아!",
  language: "책 읽는 게 점점 재밌어져요!",
  math: "수학 문제가 술술 풀려요!",
  perception: "주변을 잘 살피게 됐어요. 작은 것도 다 보여!",
  logic: "차근차근 생각하니까 문제가 쉬워져요!",
  focus: "한 번 집중하면 시간 가는 줄 몰라요!",
  expression: "그림 그리고 노래하는 게 너무 재밌어!",
  social: "친구들이랑 노는 게 더 즐거워졌어!",
  insa: "요즘 친구들이 나를 엄청 좋아해!",
  selfEsteem: "나는 뭐든 할 수 있어!",
  digital: "컴퓨터 다루는 거 이제 자신 있어!",
};
const ROOM_TALK_GAIN_MIN = 5;
const ROOM_TALK_SHOW_MS = 3800;

function roomTalkLines() {
  const c = state.character.condition;
  const st = state.character.stats;
  const lines = [];
  if (c.hunger >= 50) lines.push("엄마 배고파..");
  if (c.hunger <= 5) lines.push("어휴... 배가 너무 부른데?");
  if ((st.delinquency ?? 0) >= 20) lines.push("공부하기 싫다. 맨날 놀고 싶다.");
  else if ((st.delinquency ?? 0) >= 10) lines.push("쳇.. 재미없어.");
  if (c.stress >= 50) lines.push("너무 머리 아파요.. 힘들어요 엄마..");
  if (c.staminaNow <= 20) lines.push("너무 피곤해… 좀 쉬고 싶어.");
  if (state.character.wallet < 1000) lines.push("용돈이 다 떨어졌어… 엄마 용돈 주세요~");
  else if (state.character.wallet >= 30000) lines.push("용돈이 엄청 많아졌다! 뭐 살까?");
  // 꿈이 생겼으면 그 얘기를 자주 한다 — 아이가 스스로 정한 거라 자랑하고 싶다
  const dream = currentDream();
  if (dream && dream.id !== "unknown") lines.push(dream.line, dream.line);
  // 단짝이 생겼으면 그 친구 얘기
  const bfId = bestFriendId();
  const bf = bfId ? friendById(bfId) : null;
  if (bf) lines.push(`${bf.name}(이)랑 또 놀고 싶다!`);
  Object.entries(ROOM_TALK_STAT_GAIN).forEach(([key, line]) => {
    if (recentStatGain(key) >= ROOM_TALK_GAIN_MIN) lines.push(line);
  });
  return lines;
}

let roomBubbleTimer = null;
let lastRoomLine = null;
function sayRoomLine() {
  const bubble = document.getElementById("room-bubble");
  if (!bubble || !state.character) return;
  const special = roomTalkLines();
  // 상태에 맞는 말이 있으면 대부분은 그걸, 가끔은 평소 수다를 한다(같은 말 연속은 피함)
  let pool = special.length && Math.random() < 0.75 ? special : ROOM_TALK_GENERAL;
  if (pool.length > 1) pool = pool.filter((l) => l !== lastRoomLine);
  const line = pickRandom(pool);
  lastRoomLine = line;
  bubble.textContent = line;
  bubble.hidden = false;
  bubble.classList.remove("pop");
  void bubble.offsetWidth;
  bubble.classList.add("pop");
  clearTimeout(roomBubbleTimer);
  roomBubbleTimer = setTimeout(() => (bubble.hidden = true), ROOM_TALK_SHOW_MS);
}

// 내 방 화면의 여행 버튼 — 주간 일정 화면의 여행 버튼(월요일에만 보임)과 같은 상태를 따라간다
function syncRoomTravelButton() {
  const roomBtn = document.getElementById("room-travel-btn");
  const travelBtn = document.getElementById("travel-btn");
  if (!roomBtn || !travelBtn) return;
  const monday = !travelBtn.hidden;
  roomBtn.disabled = !monday || travelBtn.disabled || state.dayRunning;
  roomBtn.textContent = monday ? "✈️ 여행 가기" : "✈️ 여행은 월요일에만";
  roomBtn.title = monday ? "이번 주 여행을 떠난다" : "여행은 월요일에만 떠날 수 있어요";
}

function wireRoomTravel() {
  const roomBtn = document.getElementById("room-travel-btn");
  const travelBtn = document.getElementById("travel-btn");
  if (!roomBtn || !travelBtn) return;
  roomBtn.addEventListener("click", () => {
    if (!roomBtn.disabled) travelBtn.click();
  });
}

// ── 월말 시험 — playground/ 에 그대로 넣은 이로이놀이터를 iframe으로 띄우고,
// 같은 출처라 바로 읽히는 그 앱의 localStorage(gameHistory)로 이번 시험 성적을 매긴다 ──
const EXAM_SUBJECTS = [
  { id: "hanja", label: "한자공부", icon: "🈶", gameIds: ["hanjaQuiz"], stat: "language" },
  {
    id: "coding",
    label: "코딩 사고 놀이",
    icon: "💻",
    gameIds: [
      "hamburgerMaker",
      "codeTrace",
      "blockCoding",
      "conditionalRobot",
      "logicGate",
      "cleanbot",
      "variableScore",
      "functionFinder",
      "efficiencyGuess",
    ],
    stat: "digital",
  },
];
// 라운드가 높을수록 구간별로 보상이 커진다(목록의 첫 번째로 맞는 구간을 쓴다)
const EXAM_TIERS = [
  { min: 7, label: "최우수", stat: 15, wallet: 6000 },
  { min: 4, label: "우수", stat: 8, wallet: 3000 },
  { min: 1, label: "참여", stat: 3, wallet: 1000 },
];
function examTierFor(round) {
  return EXAM_TIERS.find((t) => round >= t.min) ?? null;
}
function currentGameMonthKey() {
  const d = gameDateForDay(state.day ?? 1);
  return `${d.getUTCFullYear()}-${d.getUTCMonth()}`;
}
function readPlaygroundHistory() {
  try {
    return JSON.parse(localStorage.getItem("gameHistory") || "[]");
  } catch (err) {
    return [];
  }
}
// 과목별로, 지난 시험 이후(sinceTs) 이로이놀이터에서 쌓인 기록 중 최고 라운드를 찾는다
function computeExamResults(sinceTs) {
  const history = readPlaygroundHistory();
  return EXAM_SUBJECTS.map((subject) => {
    const rounds = history
      .filter((rec) => subject.gameIds.includes(rec.gameId) && new Date(rec.date).getTime() > sinceTs)
      .map((rec) => Number(rec.round) || 0);
    const best = rounds.length ? Math.max(...rounds) : 0;
    return { subject, best, tier: best > 0 ? examTierFor(best) : null };
  });
}

function renderExamView() {
  const note = document.getElementById("exam-note");
  const playArea = document.getElementById("exam-play-area");
  const result = document.getElementById("exam-result");
  if (!note || !playArea || !result) return;
  const taken = state.examMonthKey === currentGameMonthKey();
  result.hidden = true;
  if (taken) {
    note.textContent = "이번 달 시험은 이미 봤어요. 다음 달에 다시 볼 수 있어요.";
    playArea.hidden = true;
  } else {
    note.textContent = '아래 이로이놀이터에서 한자공부 · 코딩 사고 놀이 게임을 해 보자! 끝나면 "시험 끝내기"를 눌러.';
    playArea.hidden = false;
  }
}

function finishExam() {
  if (state.examMonthKey === currentGameMonthKey()) return;
  const results = computeExamResults(state.examLastFinishedAt ?? 0);
  const lines = results.map(({ subject, best, tier }) => {
    if (!tier) return `${subject.icon} ${subject.label} — 이번엔 안 한 것 같아요.`;
    const applied = applyEffect({ [subject.stat]: tier.stat, wallet: tier.wallet }, { modifier: false });
    return `${subject.icon} ${subject.label} — 최고 ${best}라운드 (${tier.label}) · ${appliedText(applied)}`;
  });
  renderStats(state.character);
  state.examLastFinishedAt = Date.now();
  const monthKey = currentGameMonthKey();
  state.examMonthKey = monthKey;
  // 달이 넘어가는 이 시점에 꿈을 다시 재고, 그달의 모습을 앨범 한 장으로 묶는다
  refreshDream({ silent: true });
  closeAlbumPage(monthKey);
  saveGame();

  const result = document.getElementById("exam-result");
  result.innerHTML = lines.map((l) => `<p>${l}</p>`).join("");
  result.hidden = false;
  document.getElementById("exam-play-area").hidden = true;
  document.getElementById("exam-note").textContent = "수고했어! 다음 달에 또 시험을 볼 수 있어요.";
  logLine("📝 월말 시험을 봤다");
}

function wireExam() {
  document.getElementById("exam-finish-btn")?.addEventListener("click", finishExam);
}

// 거리 모험(neighborhood3d.js, ES 모듈)은 main.js의 전역 변수(state)를 직접 못 읽어서,
// 동전·불량배 보상을 줄 때 이 다리 함수를 통해서 용돈/능력치에 반영한다
function grantAdventureReward(amount) {
  const applied = applyEffect({ wallet: amount }, { modifier: false });
  renderStats(state.character);
  saveGame();
  return applied;
}
window.grantAdventureReward = grantAdventureReward;

// 거리 모험이 능력치에 따라 동네 모습을 다르게 보여주려고(인싸력 높으면 친구 등장, 스트레스·
// 비행화 높으면 불량배가 늘어나는 식) 읽어가는 값들
function getAdventureStatContext() {
  const c = state.character;
  const season = seasonForDay(state.day ?? 1);
  if (!c) return { day: state.day ?? 1, season, insa: 0, social: 0, stress: 0, delinquency: 0, hunger: 20, staminaNow: 100, wallet: 0, clockMin: FREE_DAY_START_MIN, outdoors: false, nextGoal: null, highHunger: HIGH_HUNGER, lowStaminaRunLock: LOW_STAMINA_RUN_LOCK };
  return {
    day: state.day ?? 1,
    season,
    insa: c.stats.insa ?? 0,
    social: c.stats.social ?? 0,
    stress: c.condition.stress ?? 0,
    delinquency: c.stats.delinquency ?? 0,
    hunger: c.condition.hunger ?? 20,
    staminaNow: c.condition.staminaNow ?? 100,
    wallet: c.wallet ?? 0,
    clockMin: state.dayClock ?? FREE_DAY_START_MIN,
    outdoors: !!state.outdoors,
    nextGoal: nextScheduledGoal3D(),
    highHunger: HIGH_HUNGER,
    lowStaminaRunLock: LOW_STAMINA_RUN_LOCK,
  };
}
window.getAdventureStatContext = getAdventureStatContext;

// 집에서 고른 옷(코디)이 밖에서 입고 다니는 3D 모델을 정한다 — 거리 모험(neighborhood3d.js)이 읽는다.
// 코디를 안 입었거나 그 코디의 3D 모델이 아직 없으면 기본(RISE 유니폼)으로 나간다.
window.getEquippedOutfit = function getEquippedOutfit() {
  return state.wardrobe?.equipped?.set ?? null;
};

// 거리 모험에서 친구를 만나 놀았을 때 반영 — 스트레스가 풀리고 사회성·인싸력이 조금 오른다.
// 사회성·인싸력은 다른 활동과 똑같이 기본 성장 배율(배고픔·기력에 따라 깎이는)을 그대로 적용한다.
function grantFriendHangout() {
  const applied = applyEffect({ stress: -15, social: 2, insa: 1 });
  renderStats(state.character);
  saveGame();
  return applied;
}
window.grantFriendHangout = grantFriendHangout;

// ════════════════════════════════════════════════════════════════════════════
// ── 길 잃은 아이(재이) 데려다주기 — 명세서 §13-5 ──
// 3D(neighborhood3d.js)가 재이를 세우고 따라오게 하고, 대사·선택·보상은 여기서 띄운다.
// ════════════════════════════════════════════════════════════════════════════
const JAEI_COOLDOWN_DAYS = 5; // 집에 데려다주면 이만큼 날이 지나야 다시 나온다(두고 가면 다음 날 다시 나올 수 있다)
// 데려다줬을 때(재이 엄마가 로이 엄마에게 전화한 뒤): 사회성·자존감·체력↑, 비행화↓.
// 하루 한 번뿐인 큰 선행이라 성장 배율을 적용하지 않는다(modifier: false) — 배고프거나 지쳤다고 깎이지 않게.
const JAEI_REWARD = { social: 4, selfEsteem: 4, stamina: 2, delinquency: -4 };
const JAEI_TRUST = 10; // 신뢰(능력치 16종 밖 — character.trust에 따로 쌓는다, 아직 화면에는 안 나온다)
const JAEI_SNACK = { hunger: -20 }; // 재이 엄마가 주는 간식
// TODO(사장님 설정): 재이 엄마가 주는 선물 — 정해지면 여기 효과(능력치·아이템)를 넣는다. 지금은 대사만 나온다.
const JAEI_GIFT = { name: "선물 상자", effect: null };
const JAEI_TAXI_MONEY = 20000; // "혼자 갈 수 있어요" — 택시 타고 가라며 주는 돈

window.canMeetJaei3D = function canMeetJaei3D() {
  if (!state.character || !state.outdoors || state.dayRunning) return false;
  return (state.day ?? 1) >= (state.jaeiNextDay ?? 0);
};

// 대사를 차례로 띄운다 — { who, text, reply?, tone?, heading? }
async function sayLines3D(lines, heading) {
  for (const line of lines) {
    await presentChoice("event-panel", line.heading ?? heading, [{ label: line.reply ?? "▶", value: true }], {
      body: line.text,
      tone: line.tone ?? null,
      speaker: line.who,
      speakerName: line.name ?? undefined,
    });
  }
}

// 재이와 마주쳤을 때 — "escort"(집에 데려다준다) | "leave"(그냥 두고 간다) | "busy"(지금은 대화 못 함)
window.runJaeiMeet3D = async function runJaeiMeet3D({ apt, dong, homeName }) {
  if (!state.character || state.worldBusy || window.isErrandActive?.()) return "busy";
  ensureTodayInitialized();
  state.worldBusy = true;
  const heading = "🧒 울고 있는 아이";
  try {
    await sayLines3D([
      { who: "iroi", text: "응? 왜 울고있어??" },
      { who: "jaei", text: "흐어엉… 엄마랑 같이 있었는데… 길을 잃어버렸어요… 흑흑" },
      { who: "iroi", text: "울지 마~ 너희 집이 어딘데? 집 주소 알아?" },
      { who: "jaei", text: `우리 집은… ${apt} ${dong}이에요… 으아앙~` },
    ], heading);
    const choice = await presentChoice("event-panel", heading, [
      { label: "🏠 집에 데려다준다", value: "escort", hint: `${homeName}까지 같이 간다` },
      { label: "🚶 그냥 두고 간다", value: "leave" },
    ], { body: `${apt} ${dong}… 어떻게 하지?`, speaker: "iroi" });
    if (choice === "escort") {
      await sayLines3D([
        { who: "iroi", text: `${apt} ${dong}? 내가 데려다줄게! 나만 잘 따라와~` },
        { who: "jaei", text: "(훌쩍) 네… 고마워요…" },
      ], heading);
      logLine(`🧒 ${minutesToClock(state.dayClock)} 길 잃은 아이 재이를 ${homeName}까지 데려다주기로 했다`);
      return "escort";
    }
    await sayLines3D([{ who: "iroi", text: "미안해 지금 어딜가야해서.." }], heading);
    logLine(`🧒 ${minutesToClock(state.dayClock)} 울고 있는 아이를 두고 그냥 지나갔다`);
    return "leave";
  } finally {
    state.worldBusy = false;
    renderHomeHub();
  }
};

// 재이 집에 도착 — 재이 엄마 감사·간식·선물 → 로이 엄마에게 전화(능력치) → 집에 태워다 줄까?
window.runJaeiArrival3D = async function runJaeiArrival3D({ apt, dong, homeName }) {
  if (!state.character) return;
  ensureTodayInitialized();
  state.worldBusy = true;
  const heading = `🏠 ${apt} ${dong}`;
  try {
    const snack = applyEffect(JAEI_SNACK, { modifier: false });
    renderStats(state.character);
    await sayLines3D([
      { who: "jaei", text: "엄마아~!! 흐엉…" },
      { who: "jaei_mom", text: "재이야! 어디 갔었어, 엄마가 얼마나 찾았는데… 다친 데는 없지?" },
      { who: "jaei_mom", text: "네가 우리 재이를 여기까지 데려다준 거니? 정말… 정말 너무 고마워!" },
      { who: "jaei_mom", text: `이거 간식이야, 먹으면서 가렴. 그리고 이건 고마워서 주는 선물이야~\n(🍪 간식 ${appliedText(snack) || ""} · 🎁 ${JAEI_GIFT.name})`, reply: "감사합니다!" },
    ], heading);
    if (JAEI_GIFT.effect) applyEffect(JAEI_GIFT.effect, { modifier: false });

    const applied = applyEffect(JAEI_REWARD, { modifier: false });
    state.character.trust = Math.min(100, (state.character.trust ?? 0) + JAEI_TRUST);
    renderStats(state.character);
    const rewardText = `${appliedText(applied)}${appliedText(applied) ? " · " : ""}신뢰 +${JAEI_TRUST}`;
    await sayLines3D([
      { who: "jaei_mom", tone: "phone", heading: "📞 재이 엄마 → 로이 엄마", text: "여보세요, 로이 어머니시죠? 오늘 로이가 길 잃은 우리 재이를 집까지 데려다줬어요. 이런 착한 일을 하다니, 정말 너무 고마워요!" },
      { who: "mom", tone: "phone", heading: "📞 재이 엄마 → 로이 엄마", text: `어머, 우리 로이가요? 아유, 별말씀을요… 로이가 정말 기특하네요!\n(${rewardText})` },
    ], heading);

    const ride = await presentChoice("event-panel", heading, [
      { label: "🙅 아니에요 혼자갈수있어요!", value: false },
      { label: "🚗 네 감사합니다", value: true },
    ], { body: "로이야, 집이 어디니? 아줌마가 로이 집에 데려다줄까??", speaker: "jaei_mom" });

    state.jaeiNextDay = (state.day ?? 1) + JAEI_COOLDOWN_DAYS;
    recordMemory("🧒 길 잃은 재이를 집까지 데려다줬다", "event");
    window.addGoodDeed?.("길 잃은 아이 돕기");
    diary(`길에서 울고 있던 재이를 ${apt} ${dong}까지 데려다줬다. 재이 엄마가 엄마한테 전화해서 고맙다고 하셨다. 뿌듯했다!`);
    logLine(`🧒 재이를 ${homeName}까지 데려다줬다 — ${rewardText}`);
    state.dayClock = Math.min(BEDTIME_MIN, state.dayClock + 10);
    window.syncNeighborhoodClock?.(state.dayClock);

    if (!ride) {
      const money = applyEffect({ wallet: JAEI_TAXI_MONEY }, { modifier: false });
      renderStats(state.character);
      await sayLines3D([
        { who: "iroi", text: "아니에요 혼자갈수있어요!" },
        { who: "jaei_mom", text: `그래도 걱정되는데… 그러면 집에 갈 때 꼭 택시 타고 가렴!\n(💵 ${appliedText(money) || `용돈 +${JAEI_TAXI_MONEY}`})`, reply: "감사합니다!" },
      ], heading);
      logLine(`💵 재이 엄마가 택시비로 ${JAEI_TAXI_MONEY.toLocaleString()}원을 주셨다`);
      saveGame();
      return;
    }

    await sayLines3D([{ who: "jaei_mom", text: "그래, 차 가지고 올게. 잠깐만 기다리렴~", reply: "네!" }], heading);
    window.endJaeiScene3D?.();
    const arrived = await window.startParentPickupRide?.({ parent: "재이 엄마", car: "jaeiMom" });
    if (!arrived) {
      await sayLines3D([{ who: "jaei_mom", text: "어머, 여기는 차가 들어오기 어렵네… 큰길까지 조심해서 걸어가렴!" }], heading);
      saveGame();
      return;
    }
    state.dayClock = Math.min(BEDTIME_MIN, state.dayClock + 15);
    window.syncNeighborhoodClock?.(state.dayClock);
    logLine("🚗 재이 엄마 차를 타고 우리집 앞까지 왔다");
    await sayLines3D([{ who: "jaei_mom", text: "다 왔다~ 오늘 정말 고마웠어, 로이야! 다음에 재이랑 놀러 오렴~", reply: "안녕히 가세요!" }], "🚗 재이 엄마 차");
    saveGame();
  } finally {
    window.endJaeiScene3D?.();
    if (typeof hideScene === "function") hideScene();
    state.worldBusy = false;
    renderHomeHub();
  }
  if (state.dayClock >= BEDTIME_MIN) await returnHomeFrom3D({ forcedBedtime: true });
};

// ════════════════════════════════════════════════════════════════════════════
// ── 길에서 친구 만나기 — 명세서 §13-7 ──
// 걸어다니는 어린이 행인(gf=여자 친구, bf=남자 친구)과 같은 자리에서 마주치면 3D가 무작위로 부른다.
// ════════════════════════════════════════════════════════════════════════════
const STREET_FRIEND_PER_DAY = 2; // 하루에 이만큼까지만
const STREET_FRIEND_PLAY_MIN = 60; // 같이 놀면 이만큼(게임 분) 흐른다
const STREET_FRIEND_PLAY_MS = WAIT_PHASE_MS * 3; // 그 1시간이 흐르는 동안 3D에서 둘이 춤추는 시간(현실 ms)
const STREET_FRIEND_LATE_WARN_MIN = 90; // 이 안에 일정이 있으면 "늦을 수 있어요"를 보여 준다
const STREET_FRIEND_PLAY_EFFECT = { insa: 3, social: 3, staminaNow: -15 }; // 체력 감소는 기력(staminaNow)으로 뺀다
const STREET_FRIEND_IGNORE_EFFECT = { social: -2, insa: -2 };

function nameWithI(name) {
  const ch = (name || "").charCodeAt((name || "").length - 1);
  const hasFinal = ch >= 0xac00 && ch <= 0xd7a3 && (ch - 0xac00) % 28 !== 0;
  return hasFinal ? `${name}이` : name; // 이준 → 이준이, 서아 → 서아
}

window.canMeetStreetFriend3D = function canMeetStreetFriend3D() {
  if (!state.character || !state.outdoors || state.worldBusy || state.dayRunning || window.isErrandActive?.()) return false;
  if (!(state.friendDefs || []).length) return false;
  const rec = state.streetFriendToday;
  return !(rec && rec.day === state.day && rec.n >= STREET_FRIEND_PER_DAY);
};

// 거리의 낯선 사람(3D)과 마주칠 수 있나 — 하루 5번까지
const STRANGER_3D_PER_DAY = 5;
window.canMeetStranger3D = function canMeetStranger3D() {
  if (!state.character || !state.outdoors || state.worldBusy || state.dayRunning || window.isErrandActive?.()) return false;
  const rec = state.stranger3DToday;
  return !(rec && rec.day === state.day && rec.n >= STRANGER_3D_PER_DAY);
};
window.noteStranger3DMet = function noteStranger3DMet() {
  const rec = state.stranger3DToday?.day === state.day ? state.stranger3DToday : { day: state.day, n: 0 };
  rec.n += 1;
  state.stranger3DToday = rec;
};

// 거리에서 선생님(남/여)과 마주쳤을 때 대화
window.on3DTeacherEncounter = async function on3DTeacherEncounter(gender = "female") {
  if (!state.character || state.worldBusy || window.isErrandActive?.()) return;
  ensureTodayInitialized();
  const speaker = gender === "male" ? "teacher_man" : "teacher_woman";
  const heading = "👩‍🏫 선생님";
  const goal = nextScheduledGoal3D();
  const iroiReply = goal
    ? `네 선생님~ 저 지금 ${goal.label} 하러 가고 있어요!`
    : "네 선생님~ 그냥 돌아다니고 있어요 선생님~";
  state.worldBusy = true;
  try {
    await sayLines3D([
      { who: speaker, text: "어 로이야, 어디 가니??" },
      { who: "iroi", text: iroiReply },
      { who: speaker, text: "그래 로이야~ 너무 늦지 않게 들어가고 학교에서 보자~~" },
    ], heading);
    logLine("🏫 동네에서 선생님을 만나 반갑게 인사했다");
    diary("동네에서 학교 선생님을 만나서 반갑게 인사를 드렸다.");
  } finally {
    state.worldBusy = false;
    renderHomeHub();
  }
};

// 마주쳤을 때 — { choice: "play" | "later" | "ignore", friendId, name } (대화를 못 띄우면 null)
// ── 넘어져 누워 있는 친구 돕기 (3D 거리 모험, neighborhood3d.js updateFallenFriend) ──
// 길에 gf/bf 친구가 누워 있고(SideLying_Reach_Help · Prone_Reach_Help), 다가가면 시작된다.
// 부축해서 집까지 데려다주면 친구 엄마가 고마워하며 용돈을 주고, 로이 엄마에게 전화한다.
const FALLEN_FRIEND_REWARD = { social: 5, diligence: 5, power: 3, selfEsteem: 5, delinquency: -5, wallet: 10000 };
const FALLEN_FRIEND_TRUST = 10;

// 길에서 우연히 만나는 아이들 이름(사장님이 정해 준 목록) — data/friends.json의 등록 친구
// 7명(이준·시우 등, 성격·전화번호부가 붙어 있다)과 달리 그때그때 무작위로 고른다.
const RANDOM_KID_NAMES = {
  m: ["도윤", "이준", "시우", "하준", "이안", "서준", "수호", "태오", "도현", "우주", "종현"],
  f: ["서아", "이서", "지안", "하린", "서윤", "아린", "지유", "하윤", "시아", "아윤", "지아"],
};
function randomKidName(gender) {
  const pool = RANDOM_KID_NAMES[gender] || [...RANDOM_KID_NAMES.m, ...RANDOM_KID_NAMES.f];
  return pickRandom(pool);
}

// 넘어져 누워 있는 친구 — 지나가던 아이라 이름은 위 목록에서 무작위로 고른다.
// (초상화·말투는 등록 친구 정의를 빌려 쓰고 이름만 바꾼다.)
function pickFallenFriend(gender) {
  const all = state.friendDefs || [];
  const same = all.filter((f) => f.gender === gender);
  const base = pickRandom(same.length ? same : all);
  if (!base) return null;
  return { ...base, name: randomKidName(gender || base.gender) };
}

// 다가갔을 때 — "도와줄까?" 묻고 부축할지 그냥 갈지 고른다
window.runFallenFriendMeet3D = async function runFallenFriendMeet3D({ gender, homeName }) {
  if (!state.character || state.worldBusy || window.isErrandActive?.()) return null;
  ensureTodayInitialized();
  const friend = pickFallenFriend(gender);
  if (!friend) return null;
  const heading = `${friend.icon ?? "🧒"} ${friend.name}`;
  state.worldBusy = true;
  try {
    await sayLines3D([
      { who: "iroi", text: "응? 누가 누워있네?" },
      { who: "iroi", text: "무슨일이야? 도와줄까??" },
      { who: "crying_friend", text: "응…. 배가 너무 아파서… 못일어나겠어…" },
    ], heading);
    const choice = await presentChoice("event-panel", heading, [
      { label: "🤝 부축해준다", value: "help", hint: `${homeName}까지 천천히 데려다주기 · 신뢰·성실·근력·사회성·자존감↑` },
      { label: "🚶 그냥 간다", value: "leave" },
    ], { body: `${friend.name}가 배가 아파서 못 일어나고 있어.`, speaker: "iroi" });

    if (choice !== "help") {
      await sayLines3D([
        { who: "iroi", text: "…. 그냥 가야겟다…" },
        { who: "crying_friend", text: "…." },
      ], heading);
      logLine(`🧒 길에 누워 있던 ${friend.name}를 그냥 지나쳤다`);
      return { choice: "leave", name: friend.name, friendId: friend.id };
    }
    await sayLines3D([
      { who: "iroi", text: "집이 어디야? 내가 데려다줄게!" },
      { who: "crying_friend", text: `우리 집… ${homeName}이야… 고마워…`, reply: "자, 천천히 가자!" },
    ], heading);
    logLine(`🧒 ${minutesToClock(state.dayClock)} 길에 누워 있던 ${friend.name}를 부축해 ${homeName}로 가기로 했다`);
    return { choice: "help", name: friend.name, friendId: friend.id };
  } finally {
    state.worldBusy = false;
  }
};

// 부축하는 중에 로이가 5초 넘게 멈춰 있으면 — 둘이 바닥에 앉아 쉬면서 계속할지 고른다
window.runFallenFriendRest3D = async function runFallenFriendRest3D({ name }) {
  if (!state.character || state.worldBusy) return "continue";
  const heading = `🧒 ${name || "친구"}`;
  state.worldBusy = true;
  try {
    const choice = await presentChoice("event-panel", heading, [
      { label: "🤝 그래도 친구를 도와준다", value: "continue" },
      { label: "🏃 그냥 혼자 간다", value: "leave" },
    ], { body: "아.. 너무 힘들어... 할일도 있는데.. 그냥 혼자 갈까?", speaker: "iroi" });
    if (choice === "leave") {
      await sayLines3D([
        { who: "iroi", text: "친구야 미안해.. 나 해야할일이 있어서 먼저 갈게." },
        { who: "crying_friend", text: "…. 그래.. 그래도 도와줘서 고마워…" },
      ], heading);
      logLine(`🧒 ${name || "친구"}를 부축하다가 중간에 혼자 갔다`);
      return "leave";
    }
    return "continue";
  } finally {
    state.worldBusy = false;
  }
};

// 집에 도착 — 친구 엄마가 고마워하며 용돈을 주고 로이 엄마에게 전화한다
window.runFallenFriendArrive3D = async function runFallenFriendArrive3D({ name, homeName }) {
  if (!state.character) return "";
  const heading = `🧒 ${name || "친구"}`;
  state.worldBusy = true;
  try {
    await sayLines3D([
      { who: "jaei_mom", text: `어머! ${nameWithI(name || "얘")}! 무슨일이야??` },
      { who: "crying_friend", text: "응.. 배가아파서 누워있었는데 이친구가 도와줬어요.." },
      { who: "jaei_mom", text: "그래?? 정말 고맙구나... 친구는 이름이 뭐니??" },
      { who: "iroi", text: "저는 이로이에요! 친구가 힘든것같아서 도와줬어요!" },
    ], heading);

    const applied = applyEffect(FALLEN_FRIEND_REWARD, { modifier: false });
    state.character.trust = Math.min(100, (state.character.trust ?? 0) + FALLEN_FRIEND_TRUST);
    renderStats(state.character);
    const rewardText = `${appliedText(applied)}${appliedText(applied) ? " · " : ""}신뢰 +${FALLEN_FRIEND_TRUST}`;
    await sayLines3D([
      { who: "jaei_mom", text: `정말 고맙네.. 아줌마가 너무 고마워서 용돈을 줄게!\n(${rewardText})`, reply: "감사합니다!" },
      { who: "jaei_mom", text: "로이 엄마한테 전화로 감사하다고 말씀드려야겠어!" },
      { who: "jaei_mom", tone: "phone", heading: "📞 친구 엄마 → 로이 엄마", text: `여보세요, 로이 어머니시죠? 오늘 로이가 배 아파서 길에 누워 있던 우리 ${name || "아이"}를 집까지 부축해서 데려다줬어요. 정말 고마워요!` },
      { who: "mom", tone: "phone", heading: "📞 친구 엄마 → 로이 엄마", text: "어머, 우리 로이가요? 아유, 별말씀을요… 로이가 정말 기특하네요!" },
    ], heading);

    recordMemory(`🧒 배 아픈 ${name || "친구"}를 집까지 부축해 줬다`, "event");
    window.addGoodDeed?.("아픈 친구 돕기");
    diary(`길에 배가 아파 누워 있던 ${name || "친구"}를 ${homeName}까지 부축해서 데려다줬다. 친구 엄마가 엄마한테 전화해서 고맙다고 하셨다.`);
    logLine(`🧒 ${name || "친구"}를 ${homeName}까지 부축해 줬다 — ${rewardText}`);
    state.dayClock = Math.min(BEDTIME_MIN, state.dayClock + 10);
    window.syncNeighborhoodClock?.(state.dayClock);
    saveGame();
    return rewardText;
  } finally {
    state.worldBusy = false;
  }
};

window.runStreetFriendMeet3D = async function runStreetFriendMeet3D({ gender, parkName }) {
  if (!state.character || state.worldBusy || window.isErrandActive?.()) return null;
  ensureTodayInitialized();
  const all = state.friendDefs || [];
  const same = all.filter((f) => f.gender === gender);
  const friend = pickRandom(same.length ? same : all);
  if (!friend) return null;
  const rec = state.streetFriendToday?.day === state.day ? state.streetFriendToday : { day: state.day, n: 0 };
  rec.n += 1;
  state.streetFriendToday = rec;
  const who = `friend_${friend.id}`;
  const heading = `${friend.icon ?? "🧒"} ${friend.name}`;
  state.worldBusy = true;
  window.set3DBgmMode?.("funny");
  try {
    await sayLines3D([
      { who: "iroi", text: `어?? ${nameWithI(friend.name)}잖아? 안녕 어디가고있어??` },
      { who, text: `응 로이야~ 나 지금 ${parkName}에 놀러가고있어! 같이갈래??` },
    ], heading);
    const goal = nextScheduledGoal3D();
    const soon = goal && goal.startMin - state.dayClock <= STREET_FRIEND_LATE_WARN_MIN && goal.endMin > state.dayClock;
    const choice = await presentChoice("event-panel", heading, [
      {
        label: "😆 응 그래 같이가자!",
        value: "play",
        hint: `1시간 놀기 · 인싸력·사회성↑ 기력↓${soon ? ` · ⚠️ ${goal.timeText} ${goal.label}에 늦을 수 있어요` : ""}`,
      },
      { label: "🙏 아니야 오늘은 해야할일이있어~ 다음에놀자", value: "later" },
      { label: "😶 그냥 무시하고 간다", value: "ignore" },
    ], { body: `${parkName}에 같이 갈까?`, speaker: "iroi" });

    if (choice === "play") {
      await sayLines3D([{ who, text: `좋아! 그럼 ${parkName}까지 누가 먼저 가나 뛰어가자~` }], heading);
      logLine(`${friend.icon ?? "🧒"} ${minutesToClock(state.dayClock)} 길에서 ${friend.name}를 만나 ${parkName}에 같이 놀러 가기로 했다`);
      return { choice, friendId: friend.id, name: friend.name };
    }
    if (choice === "later") {
      await sayLines3D([
        { who: "iroi", text: "아니야 오늘은 해야할일이있어~ 다음에 놀자!" },
        { who, text: "그래~ 다음에 또 만나~" },
      ], heading);
      logLine(`${friend.icon ?? "🧒"} 길에서 ${friend.name}를 만났지만 다음에 놀기로 했다`);
      return { choice, friendId: friend.id, name: friend.name };
    }
    const applied = applyEffect(STREET_FRIEND_IGNORE_EFFECT, { modifier: false });
    addFriendAffinity(friend.id, -3);
    renderStats(state.character);
    await sayLines3D([
      { who: "iroi", text: "...." },
      { who, text: `쳇.. 아무말도 안하고 그냥 가네..\n(${appliedText(applied)})` },
    ], heading);
    logLine(`${friend.icon ?? "🧒"} 길에서 만난 ${friend.name}를 못 본 척 지나갔다 — ${appliedText(applied)}`);
    saveGame();
    return { choice: "ignore", friendId: friend.id, name: friend.name };
  } finally {
    window.set3DBgmMode?.("ost");
    state.worldBusy = false;
    renderHomeHub();
  }
};

// 공원에 도착 — 둘이 춤추며 1시간이 흐른다(시계가 그만큼 빨리 돈다) → 능력치 → 일정에 늦었으면 알려 준다
window.runStreetFriendHangout3D = async function runStreetFriendHangout3D({ friendId, name, parkName }) {
  if (!state.character) return;
  ensureTodayInitialized();
  const friend = friendById(friendId);
  const who = friend ? `friend_${friend.id}` : "iroi";
  const heading = `🌳 ${parkName}`;
  state.worldBusy = true;
  window.set3DBgmMode?.("funny");
  try {
    await sayLines3D([{ who, text: `${parkName} 도착! 우리 신나게 놀자~`, reply: "놀자!" }], heading);
    await window.startHangoutDance3D?.();
    const start = state.dayClock;
    const end = Math.min(BEDTIME_MIN, start + STREET_FRIEND_PLAY_MIN);
    const label = `${parkName}에서 ${name}랑 노는 중`;
    await animate(STREET_FRIEND_PLAY_MS, (t) => {
      const now = Math.round(start + (end - start) * t);
      if (now !== state.dayClock) {
        state.dayClock = now;
        window.syncNeighborhoodClock?.(now);
      }
      setStatus(`${minutesToClock(now)} · ${label}`);
    });
    state.dayClock = end;
    window.syncNeighborhoodClock?.(end);
    window.stopHangoutDance3D?.();

    const applied = applyEffect(STREET_FRIEND_PLAY_EFFECT, { modifier: false });
    if (friend) addFriendAffinity(friend.id, 5);
    renderStats(state.character);
    logLine(`${heading}에서 ${name}랑 ${STREET_FRIEND_PLAY_MIN}분 동안 놀았다 — ${appliedText(applied)}`);
    diary(`길에서 ${name}를 만나서 ${parkName}에 같이 가서 신나게 놀았다.`);
    recordMemory(`🌳 ${parkName}에서 ${name}랑 신나게 놀았다`, "friend");
    await sayLines3D([{ who, text: `진짜 재밌었다! 다음에 또 놀자~\n(${appliedText(applied)})`, reply: "안녕~" }], heading);

    // 노느라 일정 시간이 지나 버렸으면 알려 준다(늦은 처리는 원래 일정 규칙대로 된다)
    const goal = nextScheduledGoal3D();
    if (goal && goal.startMin < state.dayClock && state.dayClock - start >= 1) {
      await sayLines3D([{ who: "iroi", text: `앗! 노느라 ${goal.timeText} ${goal.label} 시간이 지나 버렸어… 빨리 가야 해!` }], "⏰ 일정");
    }
    saveGame();
  } finally {
    window.set3DBgmMode?.("ost");
    window.stopHangoutDance3D?.();
    if (typeof hideScene === "function") hideScene();
    state.worldBusy = false;
    renderHomeHub();
  }
  if (state.character.condition.stress >= STRESS_ILLNESS_THRESHOLD) {
    await returnHomeFrom3D({ gotSick: true });
  } else if (state.dayClock >= BEDTIME_MIN) {
    await returnHomeFrom3D({ forcedBedtime: true });
  }
};

const HELP_VIEW_META = {
  home: { tpl: "help-home", title: "🏠 내 방" },
  schedule: { tpl: "help-schedule", title: "📅 이번 주 일정 짜기" },
  status: { tpl: "help-status", title: "📊 능력치" },
  shop: { tpl: "help-shop", title: "🎒 아이템 보기" },
  map: { tpl: "help-map", title: "🗺️ 지도 보기" },
  academy: { tpl: "help-academy", title: "🏫 학원 정보" },
  activity: { tpl: "help-activity", title: "🧹 활동 정보" },
  exam: { tpl: "help-exam", title: "📝 월말 시험" },
  badges: { tpl: "help-badges", title: "🏅 배지·도감" },
  album: { tpl: "help-album", title: "📖 앨범" },
  neighborhood: { tpl: "help-neighborhood3d", title: "⚔️ 거리 모험" },
};

// 화면 설명 팝업 — 최상단 "설명보기" 버튼이 현재 열려 있는 모듈의 설명을 띄운다
function wireHelp() {
  const modal = document.getElementById("help-modal");
  if (!modal) return;
  const close = () => {
    modal.hidden = true;
  };
  const openFor = (tplId, title) => {
    const tpl = document.getElementById(tplId);
    document.getElementById("help-title").textContent = title ?? "설명";
    document.getElementById("help-body").innerHTML = tpl ? tpl.innerHTML : "<p>이 화면에 대한 설명이 아직 준비 중이에요.</p>";
    modal.hidden = false;
    document.getElementById("help-close").focus();
  };
  document.getElementById("top-help-btn")?.addEventListener("click", () => {
    const currentView = document.getElementById("main-view")?.dataset.view || "home";
    const meta = HELP_VIEW_META[currentView] ?? HELP_VIEW_META.home;
    openFor(meta.tpl, meta.title);
  });
  document.querySelectorAll(".help-btn[data-help]").forEach((btn) => {
    btn.addEventListener("click", () => {
      openFor(`help-${btn.dataset.help}`, btn.dataset.title ?? "설명");
    });
  });
  document.getElementById("help-close").addEventListener("click", close);
  modal.addEventListener("click", (ev) => {
    if (ev.target === modal) close();
  });
  window.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape" && !modal.hidden) close();
  });
}

// ── 설정 모달 (메뉴 배치 · 음량 등) ──
const MENU_VISIBILITY_KEY = "roymaker-hidden-menus-v1";
const AUDIO_VOLUMES_KEY = "roymaker-audio-volumes-v1";
const DEFAULT_HIDDEN_MENUS = ["exam", "activity"];
const DEFAULT_AUDIO_VOLUMES = { master: 100, bgm: 60, sfx: 80 };
const MENU_CONFIG_ITEMS = [
  { view: "home", label: "내 방" },
  { view: "schedule", label: "주간 일정" },
  { view: "shop", label: "아이템 보기" },
  { view: "map", label: "지도 보기" },
  { view: "academy", label: "학원 정보" },
  { view: "activity", label: "활동 정보" },
  { view: "exam", label: "월말시험" },
  { view: "badges", label: "배지 · 도감" },
  { view: "album", label: "앨범" },
  { view: "neighborhood", label: "거리 모험" },
];

function loadHiddenMenus() {
  try {
    const raw = localStorage.getItem(MENU_VISIBILITY_KEY);
    if (!raw) return new Set(DEFAULT_HIDDEN_MENUS);
    const parsed = JSON.parse(raw);
    if (Array.isArray(parsed)) return new Set(parsed);
  } catch (err) {
    // ignore storage errors
  }
  return new Set(DEFAULT_HIDDEN_MENUS);
}

function saveHiddenMenus(set) {
  try {
    localStorage.setItem(MENU_VISIBILITY_KEY, JSON.stringify([...set]));
  } catch (err) {
    // ignore storage errors
  }
}

function loadAudioVolumes() {
  try {
    const raw = localStorage.getItem(AUDIO_VOLUMES_KEY);
    if (!raw) return { ...DEFAULT_AUDIO_VOLUMES };
    const p = JSON.parse(raw);
    return {
      master: typeof p.master === "number" ? Math.max(0, Math.min(100, p.master)) : DEFAULT_AUDIO_VOLUMES.master,
      bgm: typeof p.bgm === "number" ? Math.max(0, Math.min(100, p.bgm)) : DEFAULT_AUDIO_VOLUMES.bgm,
      sfx: typeof p.sfx === "number" ? Math.max(0, Math.min(100, p.sfx)) : DEFAULT_AUDIO_VOLUMES.sfx,
    };
  } catch (err) {
    return { ...DEFAULT_AUDIO_VOLUMES };
  }
}

function saveAudioVolumes(vols) {
  try {
    localStorage.setItem(AUDIO_VOLUMES_KEY, JSON.stringify(vols));
  } catch (err) {
    // ignore storage errors
  }
}

const VIEW_DISTANCE_KEY = "roymaker-view-distance-m-v1";
const VIEW_DISTANCE_OPTIONS = [
  { value: 100, label: "100m" },
  { value: 150, label: "150m" },
  { value: 300, label: "300m" },
  { value: 500, label: "500m" },
  { value: 1000, label: "1km" },
];
const DEFAULT_VIEW_DISTANCE_M = 300;

const LABEL_DISTANCE_KEY = "roymaker-label-distance-m-v1";
const LABEL_DISTANCE_OPTIONS = [
  { value: 0, label: "끄기" },
  { value: 100, label: "100m" },
  { value: 150, label: "150m" },
  { value: 300, label: "300m" },
  { value: 500, label: "500m" },
  { value: 1000, label: "1km" },
];
const DEFAULT_LABEL_DISTANCE_M = 300;

const PED_COUNT_KEY = "roymaker-ped-count-v1";
const PED_COUNT_OPTIONS = [15, 20, 30, 40];
const DEFAULT_PED_COUNT = 30;

function loadViewDistanceM() {
  try {
    const v = Number(localStorage.getItem(VIEW_DISTANCE_KEY));
    if (VIEW_DISTANCE_OPTIONS.some((o) => o.value === v)) return v;
  } catch (err) {
    // ignore storage errors
  }
  return DEFAULT_VIEW_DISTANCE_M;
}

function saveViewDistanceM(meters) {
  try {
    localStorage.setItem(VIEW_DISTANCE_KEY, String(meters));
  } catch (err) {
    // ignore storage errors
  }
}

function formatViewDistanceLabel(meters) {
  return VIEW_DISTANCE_OPTIONS.find((o) => o.value === meters)?.label ?? `${meters}m`;
}

function loadLabelDistanceM() {
  try {
    const raw = localStorage.getItem(LABEL_DISTANCE_KEY);
    if (raw !== null && raw !== "") {
      const v = Number(raw);
      if (LABEL_DISTANCE_OPTIONS.some((o) => o.value === v)) return v;
    }
  } catch (err) {
    // ignore storage errors
  }
  return DEFAULT_LABEL_DISTANCE_M;
}

function saveLabelDistanceM(meters) {
  try {
    localStorage.setItem(LABEL_DISTANCE_KEY, String(meters));
  } catch (err) {
    // ignore storage errors
  }
}

function formatLabelDistanceLabel(meters) {
  return LABEL_DISTANCE_OPTIONS.find((o) => o.value === meters)?.label ?? `${meters}m`;
}

function loadPedCount() {
  try {
    const v = Number(localStorage.getItem(PED_COUNT_KEY));
    if (PED_COUNT_OPTIONS.includes(v)) return v;
  } catch (err) {
    // ignore storage errors
  }
  return DEFAULT_PED_COUNT;
}

function savePedCount(count) {
  try {
    localStorage.setItem(PED_COUNT_KEY, String(count));
  } catch (err) {
    // ignore storage errors
  }
}

function applyMenuVisibility(hiddenSet) {
  document.querySelectorAll(".nav-buttons .nav-btn[data-view]").forEach((btn) => {
    const shouldHide = hiddenSet.has(btn.dataset.view);
    btn.hidden = shouldHide;
    btn.style.display = shouldHide ? "none" : "";
  });
}

const MAIN_BGM_FILES = {
  main: "sound/ost_main.m4a",
  picnic: "sound/ost_picnic.m4a",
};
let mainBgmAudio = null;
let mainBgmSrc = "";
let mainBgmWired = false;

function isAppSoundEnabled() {
  try {
    return localStorage.getItem("roymaker-nb-sound") !== "0";
  } catch (err) {
    return true;
  }
}

function applyMainBgmVolume(vols) {
  if (!mainBgmAudio) return;
  const v = vols || loadAudioVolumes();
  const m = (v.master ?? 100) / 100;
  const b = ((v.bgm ?? 60) / 100) * 0.5;
  mainBgmAudio.volume = Math.max(0, Math.min(1, m * b));
}

function pauseMainBgm() {
  if (mainBgmAudio && !mainBgmAudio.paused) {
    try {
      mainBgmAudio.pause();
    } catch (err) {
      // ignore pause errors
    }
  }
}

function syncMainBgm() {
  if (document.hidden || !isAppSoundEnabled()) {
    pauseMainBgm();
    return;
  }
  const inTravel = document.body.classList.contains("travel-fullscreen");
  const view = document.getElementById("main-view")?.dataset.view || "home";
  if (!inTravel && view === "neighborhood") {
    pauseMainBgm();
    return;
  }
  const src = inTravel ? MAIN_BGM_FILES.picnic : MAIN_BGM_FILES.main;
  if (!mainBgmAudio) {
    mainBgmAudio = new Audio();
    mainBgmAudio.loop = true;
  }
  applyMainBgmVolume();
  if (mainBgmSrc !== src) {
    mainBgmSrc = src;
    mainBgmAudio.src = src;
    mainBgmAudio.currentTime = 0;
  }
  if (mainBgmAudio.paused) {
    mainBgmAudio.play().catch(() => {});
  }
}
window.syncMainBgm = syncMainBgm;

function wireMainBgm() {
  if (mainBgmWired) return;
  mainBgmWired = true;
  const wake = () => syncMainBgm();
  window.addEventListener("pointerdown", wake, { passive: true });
  window.addEventListener("keydown", wake, { passive: true });
  document.addEventListener("visibilitychange", syncMainBgm);
  syncMainBgm();
}

function wireSettings() {
  const modal = document.getElementById("settings-modal");
  const titleEl = document.getElementById("settings-title");
  const bodyEl = document.getElementById("settings-body");
  const backBtn = document.getElementById("settings-back-btn");
  let hiddenMenus = loadHiddenMenus();
  let audioVols = loadAudioVolumes();
  let viewDistanceM = loadViewDistanceM();
  let labelDistanceM = loadLabelDistanceM();
  let pedCount = loadPedCount();
  applyMenuVisibility(hiddenMenus);
  window.set3DAudioVolumes?.(audioVols);
  applyMainBgmVolume(audioVols);
  window.set3DViewDistance?.(viewDistanceM);
  window.set3DLabelDistance?.(labelDistanceM);
  window.set3DPedMaxCount?.(pedCount);
  if (!modal || !bodyEl) return;

  const close = () => {
    modal.hidden = true;
  };

  const renderMenuLayout = (draftSet) => {
    const draft = draftSet ?? new Set(hiddenMenus);
    if (titleEl) titleEl.textContent = "📋 메뉴 배치";
    if (backBtn) backBtn.hidden = false;
    bodyEl.innerHTML = "";
    const desc = document.createElement("p");
    desc.className = "settings-desc";
    desc.textContent = "메뉴를 눌러 숨김(-) / 표시를 고른 뒤 아래 저장 버튼을 누르세요.";
    bodyEl.appendChild(desc);

    const list = document.createElement("div");
    list.className = "settings-list";
    MENU_CONFIG_ITEMS.forEach((item) => {
      const isHidden = draft.has(item.view);
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `settings-menu-item${isHidden ? " is-hidden" : ""}`;
      btn.innerHTML = `<span>${item.label}${isHidden ? " -" : ""}</span><span class="settings-menu-state">${isHidden ? "숨김" : "표시"}</span>`;
      btn.addEventListener("click", () => {
        if (draft.has(item.view)) draft.delete(item.view);
        else draft.add(item.view);
        renderMenuLayout(draft);
      });
      list.appendChild(btn);
    });
    bodyEl.appendChild(list);

    const saveBtn = document.createElement("button");
    saveBtn.type = "button";
    saveBtn.className = "settings-save-btn";
    saveBtn.textContent = "💾 저장";
    saveBtn.addEventListener("click", () => {
      hiddenMenus = new Set(draft);
      saveHiddenMenus(hiddenMenus);
      applyMenuVisibility(hiddenMenus);
      close();
    });
    bodyEl.appendChild(saveBtn);
  };

  const renderVolumeSettings = () => {
    if (titleEl) titleEl.textContent = "🔊 음량";
    if (backBtn) backBtn.hidden = false;
    bodyEl.innerHTML = "";
    const desc = document.createElement("p");
    desc.className = "settings-desc";
    desc.textContent = "슬라이더를 움직여 일괄·배경음악·효과음 크기를 조절할 수 있어요.";
    bodyEl.appendChild(desc);

    const rows = [
      { key: "master", label: "🔈 일괄 음량" },
      { key: "bgm", label: "🎵 배경음악 (BGM)" },
      { key: "sfx", label: "🔔 효과음 (SFX)" },
    ];
    rows.forEach(({ key, label }) => {
      const row = document.createElement("div");
      row.className = "settings-volume-row";
      const head = document.createElement("div");
      head.className = "settings-volume-head";
      const valSpan = document.createElement("span");
      valSpan.className = "settings-volume-val";
      valSpan.textContent = `${audioVols[key]}%`;
      head.innerHTML = `<span>${label}</span>`;
      head.appendChild(valSpan);

      const input = document.createElement("input");
      input.type = "range";
      input.min = "0";
      input.max = "100";
      input.step = "5";
      input.value = String(audioVols[key]);
      input.className = "settings-slider";
      input.setAttribute("aria-label", label);
      input.addEventListener("input", () => {
        audioVols[key] = Number(input.value);
        valSpan.textContent = `${audioVols[key]}%`;
        saveAudioVolumes(audioVols);
        window.set3DAudioVolumes?.(audioVols);
        applyMainBgmVolume(audioVols);
      });

      row.append(head, input);
      bodyEl.appendChild(row);
    });
  };

  const renderViewDistanceSettings = () => {
    if (titleEl) titleEl.textContent = "👁️ 시야";
    if (backBtn) backBtn.hidden = false;
    bodyEl.innerHTML = "";
    const desc = document.createElement("p");
    desc.className = "settings-desc";
    desc.textContent = "선택한 거리 안의 건물이 표시돼요. 장소 라벨은 '라벨 보기'에서 따로 정할 수 있어요. (기본값: 300m)";
    bodyEl.appendChild(desc);

    const grid = document.createElement("div");
    grid.className = "settings-choice-grid";
    VIEW_DISTANCE_OPTIONS.forEach(({ value, label }) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `settings-choice-btn${viewDistanceM === value ? " active" : ""}`;
      btn.textContent = label;
      btn.setAttribute("aria-pressed", viewDistanceM === value ? "true" : "false");
      btn.addEventListener("click", () => {
        viewDistanceM = value;
        saveViewDistanceM(viewDistanceM);
        window.set3DViewDistance?.(viewDistanceM);
        renderViewDistanceSettings();
      });
      grid.appendChild(btn);
    });
    bodyEl.appendChild(grid);
  };

  const renderLabelDistanceSettings = () => {
    if (titleEl) titleEl.textContent = "🏷️ 라벨 보기";
    if (backBtn) backBtn.hidden = false;
    bodyEl.innerHTML = "";
    const desc = document.createElement("p");
    desc.className = "settings-desc";
    desc.textContent = "선택한 거리 안의 장소 라벨만 표시돼요. '끄기'로 해도 목적지 라벨은 항상 강조되어 표시돼요. (기본값: 300m)";
    bodyEl.appendChild(desc);

    const grid = document.createElement("div");
    grid.className = "settings-choice-grid";
    LABEL_DISTANCE_OPTIONS.forEach(({ value, label }) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `settings-choice-btn${labelDistanceM === value ? " active" : ""}`;
      btn.textContent = label;
      btn.setAttribute("aria-pressed", labelDistanceM === value ? "true" : "false");
      btn.addEventListener("click", () => {
        labelDistanceM = value;
        saveLabelDistanceM(labelDistanceM);
        window.set3DLabelDistance?.(labelDistanceM);
        renderLabelDistanceSettings();
      });
      grid.appendChild(btn);
    });
    bodyEl.appendChild(grid);
  };

  const renderPedCountSettings = () => {
    if (titleEl) titleEl.textContent = "🚶 등장인물 수";
    if (backBtn) backBtn.hidden = false;
    bodyEl.innerHTML = "";
    const desc = document.createElement("p");
    desc.className = "settings-desc";
    desc.textContent = "한 화면에 최대로 등장하는 동네 인물 수를 정할 수 있어요. (기본값: 30명)";
    bodyEl.appendChild(desc);

    const grid = document.createElement("div");
    grid.className = "settings-choice-grid";
    PED_COUNT_OPTIONS.forEach((count) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `settings-choice-btn${pedCount === count ? " active" : ""}`;
      btn.textContent = `${count}명`;
      btn.setAttribute("aria-pressed", pedCount === count ? "true" : "false");
      btn.addEventListener("click", () => {
        pedCount = count;
        savePedCount(pedCount);
        window.set3DPedMaxCount?.(pedCount);
        renderPedCountSettings();
      });
      grid.appendChild(btn);
    });
    bodyEl.appendChild(grid);
  };

  // PC·휴대폰에서 한 번 받은 3D 모델(GLB) 캐시가 임의로 삭제되지 않도록 영구 저장소 권한 요청
  try { navigator.storage?.persist?.().catch(() => {}); } catch (_) {}

  const GLB_CACHE_NAME = "roymaker-glb-v1";
  const formatBytesMB = (bytes) => {
    if (!Number.isFinite(bytes) || bytes <= 0) return "0 MB";
    if (bytes < 1024 * 1024) return `${Math.round(bytes / 1024)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };
  const readGlbCacheStats = async () => {
    let count = 0;
    let totalBytes = 0;
    let missingLen = 0;
    let persisted = false;
    let estUsage = null;
    const swUrl = navigator.serviceWorker?.controller?.scriptURL || "";
    const swVer = window.__glbCacheInfo?.swVer || "";
    const swActive = !!(swVer && swUrl.includes(`v=${swVer}`));
    const directActive = !!window.__glbCacheInfo?.clientFallback;
    try {
      if (navigator.storage?.persisted) persisted = await navigator.storage.persisted();
      if (navigator.storage?.estimate) {
        const est = await navigator.storage.estimate();
        if (Number.isFinite(est?.usage)) estUsage = est.usage;
      }
      if ("caches" in window) {
        const cache = await caches.open(GLB_CACHE_NAME);
        const keys = await cache.keys();
        count = keys.length;
        // Content-Length 헤더로 빠르게 합산(블롭을 메모리에 올리지 않아 700MB여도 즉시 계산)
        for (const req of keys) {
          const res = await cache.match(req, { ignoreVary: true });
          const cl = Number(res?.headers?.get("content-length") || 0);
          if (cl > 0) totalBytes += cl;
          else missingLen++;
        }
      }
    } catch (_) {}
    return { count, totalBytes, missingLen, persisted, estUsage, swActive, directActive, supported: "caches" in window };
  };

  const renderGlbCacheSettings = async (notice = "") => {
    if (titleEl) titleEl.textContent = "📦 3D 모델 캐시";
    if (backBtn) backBtn.hidden = false;
    bodyEl.innerHTML = `<p class="settings-desc">한 번 내려받은 건물·열차·캐릭터 3D 모델(.glb)은 기기에 저장되어 다음 방문부터 다운로드 없이 바로 열려요.</p><p class="settings-desc">저장 상태를 확인하는 중…</p>`;
    const st = await readGlbCacheStats();
    bodyEl.innerHTML = "";
    const desc = document.createElement("p");
    desc.className = "settings-desc";
    desc.textContent = "한 번 내려받은 건물·열차·캐릭터 3D 모델(.glb)을 기기 전용 캐시에 보관해 다음 접속·재방문 시 다시 다운로드하지 않아요. (데이터·코드 파일은 항상 최신으로 불러와요)";
    bodyEl.appendChild(desc);

    const box = document.createElement("div");
    box.className = "settings-volume-row";
    const sizeTxt = st.totalBytes > 0
      ? formatBytesMB(st.totalBytes) + (st.missingLen > 0 ? "+" : "")
      : (st.estUsage != null && st.count > 0 ? `약 ${formatBytesMB(st.estUsage)}` : "0 MB");
    const persistTxt = st.persisted
      ? "🔒 영구 보관 켜짐 (브라우저가 임의로 지우지 않음)"
      : "📦 자동 보관 중 (아이폰은 '홈 화면에 추가' 시 오래 유지)";
    const engineTxt = st.swActive
      ? "⚡ 서비스워커 + 직접 캐시 활성"
      : (st.directActive ? "⚡ 직접 캐시 동작 중 (다음 접속부터 서비스워커 자동 전환)" : "ℹ️ 브라우저 캐시 대기 중");
    box.innerHTML = st.supported
      ? `<div class="settings-volume-head"><span>저장된 3D 모델</span><span class="settings-volume-val">${st.count}개 · ${sizeTxt}</span></div><p class="settings-desc" style="margin:6px 0 0">${persistTxt}<br>${engineTxt}</p>`
      : `<p class="settings-desc" style="margin:0">이 환경에서는 전용 캐시 저장소를 쓸 수 없어요. (HTTPS 주소나 일반 브라우저 탭에서 열면 자동 저장돼요)</p>`;
    bodyEl.appendChild(box);

    if (notice) {
      const note = document.createElement("p");
      note.className = "settings-desc";
      note.style.color = "#ffe08a";
      note.textContent = notice;
      bodyEl.appendChild(note);
    }

    if (st.supported) {
      if (!st.persisted && navigator.storage?.persist) {
        const persistBtn = document.createElement("button");
        persistBtn.type = "button";
        persistBtn.className = "settings-item";
        persistBtn.style.marginTop = "8px";
        persistBtn.innerHTML = `<span>🔒 영구 보관 권한 다시 요청</span><span class="settings-menu-state">요청</span>`;
        persistBtn.addEventListener("click", async () => {
          let ok = false;
          try { ok = await navigator.storage.persist(); } catch (_) {}
          renderGlbCacheSettings(ok ? "✅ 영구 보관 권한이 활성화되었어요!" : "ℹ️ 브라우저 정책상 자동 관리 모드예요. (PWA로 홈 화면에 추가하면 오래 유지돼요)");
        });
        bodyEl.appendChild(persistBtn);
      }

      const clearBtn = document.createElement("button");
      clearBtn.type = "button";
      clearBtn.className = "settings-save-btn";
      clearBtn.style.marginTop = "10px";
      clearBtn.style.background = "#9b3b3b";
      clearBtn.disabled = st.count === 0;
      clearBtn.textContent = st.count > 0 ? `🗑️ 저장된 GLB 캐시 비우기 (${st.count}개)` : "🗑️ 비울 캐시가 없어요";
      clearBtn.addEventListener("click", async () => {
        try {
          await caches.delete(GLB_CACHE_NAME);
          window.__resetGlbCacheHandle?.();
        } catch (_) {}
        renderGlbCacheSettings("✅ 저장된 3D 모델 캐시를 모두 비웠어요. 필요할 때 다시 내려받습니다.");
      });
      bodyEl.appendChild(clearBtn);
    }
  };

  const renderMainMenu = () => {
    if (titleEl) titleEl.textContent = "⚙️ 설정";
    if (backBtn) backBtn.hidden = true;
    bodyEl.innerHTML = "";
    const list = document.createElement("div");
    list.className = "settings-list";

    const menuLayoutBtn = document.createElement("button");
    menuLayoutBtn.type = "button";
    menuLayoutBtn.className = "settings-item";
    menuLayoutBtn.innerHTML = `<span>📋 메뉴 배치</span><span class="settings-menu-state">›</span>`;
    menuLayoutBtn.addEventListener("click", () => renderMenuLayout(new Set(hiddenMenus)));
    list.appendChild(menuLayoutBtn);

    const volumeBtn = document.createElement("button");
    volumeBtn.type = "button";
    volumeBtn.className = "settings-item";
    volumeBtn.innerHTML = `<span>🔊 음량</span><span class="settings-menu-state">›</span>`;
    volumeBtn.addEventListener("click", renderVolumeSettings);
    list.appendChild(volumeBtn);

    const viewBtn = document.createElement("button");
    viewBtn.type = "button";
    viewBtn.className = "settings-item";
    viewBtn.innerHTML = `<span>👁️ 시야</span><span class="settings-menu-state">${formatViewDistanceLabel(viewDistanceM)} ›</span>`;
    viewBtn.addEventListener("click", renderViewDistanceSettings);
    list.appendChild(viewBtn);

    const labelBtn = document.createElement("button");
    labelBtn.type = "button";
    labelBtn.className = "settings-item";
    labelBtn.innerHTML = `<span>🏷️ 라벨 보기</span><span class="settings-menu-state">${formatLabelDistanceLabel(labelDistanceM)} ›</span>`;
    labelBtn.addEventListener("click", renderLabelDistanceSettings);
    list.appendChild(labelBtn);

    const pedBtn = document.createElement("button");
    pedBtn.type = "button";
    pedBtn.className = "settings-item";
    pedBtn.innerHTML = `<span>🚶 등장인물 수</span><span class="settings-menu-state">${pedCount}명 ›</span>`;
    pedBtn.addEventListener("click", renderPedCountSettings);
    list.appendChild(pedBtn);

    const cacheBtn = document.createElement("button");
    cacheBtn.type = "button";
    cacheBtn.className = "settings-item";
    cacheBtn.innerHTML = `<span>📦 3D 모델 캐시</span><span class="settings-menu-state">영구 보관 ›</span>`;
    cacheBtn.addEventListener("click", () => renderGlbCacheSettings());
    list.appendChild(cacheBtn);

    bodyEl.appendChild(list);
  };

  document.getElementById("settings-btn")?.addEventListener("click", () => {
    renderMainMenu();
    ensureInFullscreenHost(modal);
    modal.hidden = false;
    document.getElementById("settings-close")?.focus();
  });
  backBtn?.addEventListener("click", renderMainMenu);
  document.getElementById("settings-close")?.addEventListener("click", close);
  modal.addEventListener("click", (ev) => {
    if (ev.target === modal) close();
  });
  window.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape" && !modal.hidden) close();
  });
}

function wireNav() {
  document.querySelectorAll(".nav-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      // 대화·이벤트·엄마 심부름 중엔 다른 화면으로 이탈하지 못하게 한다
      if (state.worldBusy) return;
      if (btn.dataset.view !== "neighborhood" && window.isErrandActive?.()) return;
      if (btn.dataset.view === "home") state.outdoors = false;
      showView(btn.dataset.view);
    });
  });
  showView("home");
}

function wireScheduleEditor() {
  document.getElementById("start-day-btn").addEventListener("click", () => {
    if (state.dayRunning || state.worldBusy) return;
    goOutTo3D();
  });
  document.querySelectorAll("#schedule-filter-bar .schedule-filter-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const next = btn.dataset.filter;
      state.ui.paletteFilter = state.ui.paletteFilter === next ? null : next;
      renderPalette();
    });
  });
}

function wireMovementControls() {
  window.addEventListener("keydown", (event) => {
    const dir = KEY_TO_DIR[event.key];
    if (!dir) return;
    if (state.walkModeActive) event.preventDefault();
    keys[dir] = true;
  });
  window.addEventListener("keyup", (event) => {
    const dir = KEY_TO_DIR[event.key];
    if (dir) keys[dir] = false;
  });

  document.getElementById("phone-btn").addEventListener("click", () => state.requestPhone?.());

  document.querySelectorAll("#dpad button").forEach((btn) => {
    const dir = btn.dataset.dir;
    btn.addEventListener("pointerdown", (event) => {
      event.preventDefault();
      keys[dir] = true;
    });
    ["pointerup", "pointerleave", "pointercancel"].forEach((evt) =>
      btn.addEventListener(evt, () => (keys[dir] = false))
    );
  });
}

// 엔터/스페이스로 대화창 진행 — 글자가 써지는 중이면 바로 다 보여주고,
// 선택지가 하나뿐이면 그걸 누른 것으로 친다. 선택지가 여러 개면(분기) 직접 눌러야 한다.
function wireDialogKeys() {
  window.addEventListener("keydown", (ev) => {
    if (ev.key !== "Enter" && ev.key !== " ") return;
    if (["INPUT", "TEXTAREA", "BUTTON"].includes(document.activeElement?.tagName)) return;
    const panel = document.getElementById("event-panel");
    if (!panel || panel.hidden) return;
    ev.preventDefault();
    const choices = panel.querySelector(".pm-choices");
    if (choices?.hidden) {
      panel.click(); // 아직 타이핑 중이면 눌러서 바로 다 보여주는 것과 같다
      return;
    }
    const enabled = [...(choices?.querySelectorAll("button") ?? [])].filter((b) => !b.disabled);
    if (enabled.length === 1) enabled[0].click();
  });
}

// 화면 파일 버전 — index.html의 ?v= 값과 같게 올려 주면 브라우저가 새 파일을 받아 간다
const APP_VERSION = "20261111g";

function loadLocalScript(src) {
  return new Promise((resolve) => {
    const el = document.createElement("script");
    el.src = `${src}?v=${APP_VERSION}`;
    el.onload = () => resolve(true);
    el.onerror = () => {
      console.warn(`${src}를 불러오지 못했다`);
      resolve(false);
    };
    document.head.appendChild(el);
  });
}

// 브라우저가 예전 index.html을 캐시해 두었어도 대화창 얼굴·일정 애니메이션이 동작하도록 보충한다
async function ensureUiModules() {
  if (typeof portraitSpec !== "function") await loadLocalScript("portraits.js");
  if (typeof showScene !== "function") await loadLocalScript("scenes.js");
  if (typeof wireWardrobe !== "function") await loadLocalScript("wardrobe.js");
  if (typeof initGitHubSave !== "function") await loadLocalScript("github-save.js");
  const wrap = document.querySelector(".map-wrap");
  if (wrap && !document.getElementById("intro-panel")) {
    const panel = document.createElement("div");
    panel.id = "intro-panel";
    panel.className = "intro-panel";
    panel.hidden = true;
    wrap.appendChild(panel);
  }
  if (wrap && !document.getElementById("scene-panel")) {
    const panel = document.createElement("div");
    panel.id = "scene-panel";
    panel.className = "scene-panel";
    panel.hidden = true;
    panel.innerHTML =
      '<canvas id="scene-canvas" width="128" height="80" aria-label="일정 애니메이션"></canvas><p id="scene-caption" class="scene-caption"></p>';
    wrap.appendChild(panel);
  }
  if (wrap && !document.getElementById("event-panel")) {
    const panel = document.createElement("div");
    panel.id = "event-panel";
    panel.className = "map-overlay-panel pm-dialog";
    panel.hidden = true;
    wrap.appendChild(panel);
  }
}

// img/characters/ 에 이로이 이미지가 있으면 사이드바·능력치 화면 얼굴도 바꾼다
async function applyCustomIroiImage() {
  if (typeof resolveCustomPortrait !== "function") return;
  const url = await resolveCustomPortrait("iroi");
  if (!url) return;
  PORTRAIT_SPECS.iroi.image = url;
  document.querySelectorAll("img.char-avatar, img.status-avatar, img.map-recenter-face").forEach((img) => {
    img.src = url;
  });
}

async function main() {
  await ensureUiModules();
  // 브라우저가 공간이 모자랄 때 이 게임의 저장을 함부로 지우지 않게 요청
  try {
    navigator.storage?.persist?.();
  } catch (err) {
    // 지원 안 하면 그냥 넘어감
  }
  applyCustomIroiImage();
  // 대화창 인물 사진을 뒤에서 미리 받아 둔다(게임 시작은 막지 않음)
  if (typeof preloadAllCustomPortraits === "function") setTimeout(() => preloadAllCustomPortraits(), 1500);
  const cloudReadyPromise = initCloudSave(); // 데이터 로딩과 동시에 진행 — 느려도 게임 시작을 막지 않음

  const [
    character,
    academies,
    categories,
    items,
    clothing,
    activities,
    stations,
    holidays,
    subjects,
    school,
    afterschool,
    neulbom,
    events,
    hotplaces,
    phone,
    placeEvents,
    parkFriends,
    travel,
    world3dTriggers,
    shopData,
    friendDefs,
    dreamDefs,
  ] = await Promise.all([
    loadJSON("data/character.json"),
    loadJSON("data/academies.json"),
    loadJSON("data/academy_categories.json"),
    loadJSON("data/items.json"),
    typeof loadClothingItems === "function" ? loadClothingItems() : Promise.resolve([]),
    loadJSON("data/activities.json"),
    loadStations("place.csv"),
    loadJSON("data/holidays.json"),
    loadJSON("data/subjects.json"),
    loadJSON("data/school_schedule.json"),
    loadJSON("data/afterschool.json"),
    loadJSON("data/neulbom.json"),
    loadJSON("data/events.json"),
    loadJSON("data/hotplaces.json"),
    loadJSON("data/phone.json"),
    loadJSON("data/place_events.json"),
    loadJSON("data/park_friends.json"),
    loadJSON("data/travel.json"),
    loadJSON("data/world3d_triggers.json").catch(() => null),
    loadJSON("data/shops.json").catch(() => null),
    loadJSON("data/friends.json").catch(() => []),
    loadJSON("data/dreams.json").catch(() => []),
  ]);
  state.parkFriends = parkFriends;
  state.travel = travel;
  state.world3dTriggers = world3dTriggers;
  initShopsFromData(shopData);
  mergeShopsIntoTriggers();
  state.friendDefs = Array.isArray(friendDefs) ? friendDefs : [];
  state.dreamDefs = Array.isArray(dreamDefs) ? dreamDefs : [];
  registerFriendPortraits();
  applyFriendContacts(phone);

  school.segments = school.segments.map((seg) => ({
    ...seg,
    startMin: clockToMinutes(seg.start),
    endMin: clockToMinutes(seg.end),
  }));
  state.school = school;
  SCHOOL_START_MIN = clockToMinutes(school.arrival.open);
  SCHOOL_LATE_MIN = clockToMinutes(school.arrival.lateAfter);
  state.subjectMap = Object.fromEntries(subjects.map((sub) => [sub.id, sub]));
  state.afterschoolGroups = afterschool;
  state.afterschoolCourses = afterschool.flatMap((g) => g.courses);
  state.ui.afterschoolCourse = state.afterschoolCourses[0]?.id ?? null;
  state.neulbom = neulbom;
  state.ui.careProgram = neulbom.programs[0]?.items[0]?.id ?? null;
  state.events = events;
  state.phone = phone;

  state.character = character;
  state.academies = academies;
  state.items = items;
  state.clothing = clothing;
  state.activities = activities;
  state.categoryMap = Object.fromEntries(categories.map((c) => [c.id, c]));
  state.holidaySet = new Set(holidays.map((h) => h.date));
  state.holidays = holidays;

  await cloudReadyPromise;
  const fromCloud = state.cloud.ready && (await loadFromCloud());
  let restored = fromCloud;
  if (!restored) {
    restored = loadGame();
    if (restored && state.cloud.ready) saveGame(); // 이 기기에만 있던 기존 세이브를 클라우드로 올려서 다른 기기와 동기화
  }
  renderDayHeader();
  pruneWeekPlan();
  ensureTodayInitialized();

  renderStats(character);
  renderAcademies(academies, state.categoryMap);
  renderActivityInfo();
  renderTimetable();
  renderShop();
  state.hotplaceDefs = hotplaces;
  state.hotplaces = hotplaces.map((p) => ({ ...p }));
  state.parks = stations.filter((r) => r.type === "park").map((r) => ({ id: r.id, name: r.name, pos: r.pos, icon: "🌳" }));
  state.libraries = stations.filter((r) => r.name.includes("도서관")).map((r) => ({ id: r.id, name: r.name, pos: r.pos, icon: "📚" }));
  try {
    await renderMap(character, academies, activities, stations, hotplaces);
  } catch (err) {
    // 로컬 테스트 등 카카오맵 API 키가 없는 환경에선 여기서 예외가 나는데, 그걸 그냥 두면
    // main() 전체가 멈춰서 아래 wireNav() 등도 안 불려 "지도" 말고 다른 탭(거리 모험 등)까지
    // 전부 못 쓰게 된다 — 지도 탭 하나만 깨지고 나머지는 정상 작동하도록 여기서 막는다.
    console.warn("지도를 그리지 못했다(카카오맵 API 키 없음 등) — 지도 탭 말고는 정상 작동한다", err);
  }
  state.placeEvents = placeEvents.map((pe) => ({
    ...pe,
    pos: state.places[pe.placeName] ?? null,
    doneToday: false,
    dwell: 0,
    callsToday: new Set(),
  }));
  wireScheduleEditor();
  wireMovementControls();
  wireDialogKeys();
  wireNav();
  wireHelp();
  wireSettings();
  wireMainBgm();
  wireSlots();
  wireTravel();
  wireRoomTravel();
  wireHomeHub();
  renderHomeHub();
  wireExam();
  wireDestConfirm();
  document.getElementById("apply-academy-week-btn")?.addEventListener("click", applyAcademyScheduleThisWeek);
  document.getElementById("room-avatar")?.addEventListener("click", sayRoomLine);
  if (typeof wireWardrobe === "function") wireWardrobe();
  wireMapRecenter();
  wireAppFullscreen();
  document.getElementById("sleep-btn").addEventListener("click", sleepAndAdvance);
  document.getElementById("rest-day-btn")?.addEventListener("click", restWholeDay);
  document.getElementById("new-game-btn")?.addEventListener("click", async () => {
    if (state.dayRunning) return;
    const ghOn = (() => {
      try {
        return !!localStorage.getItem("roymaker-gh-token");
      } catch (err) {
        return false;
      }
    })();
    if (!window.confirm(`저장된 진행 상황을 지우고 Day 1부터 새로 시작할까요?${ghOn ? "\n(깃허브 자동 저장이 연결돼 있어서 깃허브 세이브도 새 게임으로 바뀌어요. 20칸 저장은 그대로 남아요)" : ""}`)) return;
    try {
      localStorage.removeItem(SAVE_KEY);
      // 깃허브에 남은 예전 세이브가 다시 불러와지지 않게, 새 게임을 이 기기의 최신 상태로 표시
      localStorage.setItem("roymaker-local-saved-at", String(Date.now()));
    } catch (err) {
      console.warn(err);
    }
    if (state.cloud.ready) {
      try {
        await state.cloud.docRef.delete();
      } catch (err) {
        console.warn("클라우드 세이브 삭제 실패", err);
      }
    }
    location.reload();
  });
  if (restored) {
    const saveNoteEl = document.getElementById("save-note");
    if (saveNoteEl) {
      saveNoteEl.textContent = fromCloud
        ? `☁️ 클라우드에 저장된 진행 상황(Day ${state.day})을 불러왔어요.`
        : `💾 이 기기에 저장된 진행 상황(Day ${state.day})을 불러왔어요.`;
    }
  }
  // 깃허브 자동 저장이 연결돼 있으면, 깃허브 쪽이 더 최신일 때 불러온다(게임 시작은 막지 않음)
  if (typeof initGitHubSave === "function") initGitHubSave();
  window.__gameReady = true; // 시작 화면(title_screen.js)이 "시작" 단추를 켠다
}

main();
