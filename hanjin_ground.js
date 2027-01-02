// ── 행당한진타운 둘레 땅 ──
// 단지 GLB(place_행당한진타운.glb)는 거리뷰 사진으로 잡은 높이로 만들었고, 게임 지형은 90m 격자 수치표고라 단지 남쪽
// 언덕길(행당로6길)이 20m 넘게 낮게 나온다. 그래서 단지 둘레 땅만 사진 높이로 끌어올린다.
//  · 단지 밖: 6길을 따라 정한 높이(o.O)를 비중(o.W)만큼 섞고, 멀어지면 원래 지형으로 돌아간다
//  · 단지 안: GLB 바닥 바로 밑(지하 1층·램프가 있는 곳은 그 바닥 밑)으로 내려 땅이 모델을 뚫고 나오지 않게 한다
// 좌표와 높이는 모두 raw(m).
// 길 건너 행당대림아파트(place_행당대림아파트.glb)도 여기서 함께 다룬다. 그쪽은 둘레 높이를 게임 지형에 맞춰 만들었으므로
// 바깥 땅은 그대로 두고 단지 안쪽 땅만 GLB 바닥 밑으로 내린다(daelim_ground_data.js). 극동미라주(kukdong_ground_data.js)·N서울타워(namsan_ground_data.js)도 같은 방식이다 —
// 같은 방식의 단지를 더 넣으려면 아래 INNER_DATA에 자료만 추가하면 된다.
// 둘레 높이(O·W)까지 정하는 단지는 네모를 TOWN_BOXES에도 꼭 넣는다 — 거기 없는 자리는 단지가 없는 곳으로 보고 바로 넘긴다(farFromTowns).
// 그 자리가 단지 안인지 물을 때는 INNER를 직접 훑지 말고 innerAt(x, z)·outlineAt(x, z)를 쓴다(훨씬 빠르다).
import { HANJIN_GROUND as D } from "./hanjin_ground_data.js?v=20270326a";
import { DAELIM_GROUND } from "./daelim_ground_data.js?v=20261225g";
import { KUKDONG_GROUND } from "./kukdong_ground_data.js?v=20270424b";
import { CHEONGGYE_GROUND } from "./cheonggye_ground_data.js?v=20270424b"; // 청계벽산아파트

import { NAMSAN_GROUND as N } from "./namsan_ground_data.js?v=20270420a"; // 남산 정상(N서울타워)
import { SHILLA_GROUND as SL } from "./shilla_ground_data.js?v=20270424b"; // 신라호텔·장충체육관(부지 안쪽 + 둘레 장충단로·동호로)
import { XI_GROUND as XG } from "./xi_ground_data.js?v=20270424b"; // 금호센트럴자이·하이리버 2단지·주민센터 블록(부지 안쪽 + 둘레 새 도로)
import { BYEOKSAN_GROUND as BY } from "./byeoksan_ground_data.js?v=20270326a"; // 금호동 벽산아파트(도로로 나뉜 블록들 + 단지 안 도로 둘레)
import { HIRIVER_GROUND as HR } from "./hiriver_ground_data.js?v=20270326a"; // 래미안금호하이리버·금동어린이공원(부지 안쪽 + 무수막길 둘레)
import { XIPARK_GROUND as XP } from "./xipark_ground_data.js?v=20270424b"; // 신금호파크자이(부지 안쪽 + 매봉18길·금호산15가길 둘레)
import { TENSHILL_GROUND as TS } from "./tenshill_ground_data.js?v=20270122a"; // 텐즈힐 1단지(길로 나뉜 네 블록 + 단지 길 둘레)
import { TENSHILL2_GROUND as TS2 } from "./tenshill2_ground_data.js?v=20270424b"; // 텐즈힐 2단지(정문길로 나뉜 두 블록)
import { CENTRAS_GROUND as CT } from "./centras_ground_data.js?v=20270424b"; // 센트라스 서쪽(연결도로로 나뉜 두 블록 + 난계로·연결도로 둘레)
import { CENTRAS_EAST_GROUND as CE } from "./centras_east_ground_data.js?v=20270424b"; // 센트라스 동쪽(남쪽 길로 나뉜 두 블록 + 남쪽 길 둘레)
import { HYVER_GROUND as HV } from "./hyver_ground_data.js?v=20270424b"; // 래미안신당하이베르(큰길로 나뉜 두 블록 + 둘레 골목길·단지 큰길)
import { MUHAKBONG_GROUND as MB } from "./muhakbong_ground_data.js?v=20270305b"; // 무학봉공원(부지 안쪽만)
import { DAEHYEONSAN_GROUND as DS } from "./daehyeonsan_ground_data.js?v=20270326a"; // 대현산공원(부지 안쪽만)
import { VENEZIA_GROUND as VZ } from "./venezia_ground_data.js?v=20270424b"; // 베네치아메가몰·황학동 롯데캐슬(부지 + 마장로9길·21길·23길·윗길 둘레)
import { JANGCHUNG_GROUND as JC } from "./jangchung_ground_data.js?v=20270424b"; // 장충단공원(부지 안쪽만)
import { OKSU_EAST_GROUND as OE } from "./oksu_east_ground_data.js?v=20270341a"; // 옥수역 동쪽(옥수현대·어울림·강변풍림아이원·미타사 주택가 블록 + 독서당로40·42길·단지 길 둘레)
import { SFOREST_GROUND as SF } from "./sforest_ground_data.js?v=20270418b"; // 서울숲푸르지오 1·2차·달맞이근린공원(길로 나뉜 네 블록 + 금호로 남쪽·금호로1·3길·독서당로46길·단지 길·산책로 둘레)
import { SSAPT_GROUND as SA } from "./ssapt_ground_data.js?v=20270424b"; // 신당동 삼성아파트(부지 안쪽만)
import { GEUMHOSAN_GROUND as GK9 } from "./geumhosan_ground_data.js?v=20270327a"; // 응봉근린공원(부지 안쪽만)
import { HYOCHANG_GROUND as HY } from "./hyochang_ground_data.js?v=20270330a"; // 효창공원(부지 안쪽만)
import { BURAMSAN_GROUND as BURAM } from "./buramsan_ground_data.js?v=20270331a"; // 불암산 힐링타운(부지 안쪽만)
import { EUNGBONGDONG_GROUND as EB } from "./eungbongdong_ground_data.js?v=20270418a"; // 응봉동 대림1차·광희중·응봉초·주택가(네 블록 + 독서당로 동쪽·62길·고산자로 옆길 둘레)
import { NAKSAN_GROUND as NK } from "./naksan_ground_data.js?v=20270406a"; // 한양도성 낙산구간 공원(부지 안쪽만)
import { SAMSUNG_GROUND as SR } from "./samsung_ground_data.js?v=20270326a"; // 금호삼성래미안·독서당로51길 주택가(블록들 + 금호로·독서당로·51·55길 둘레)
import { SEONGDONG_GROUND as SG } from "./seongdong_ground_data.js?v=20270424b"; // 성동고·신당초·둘레 주택가(길로 나뉜 블록들 + 퇴계로·난계로·다산로42·44길·퇴계로88·90길 둘레)
import { EPYEON_GROUND as EP } from "./epyeon_ground_data.js?v=20270424b"; // 청구이편한세상(부지 안쪽 + 청구로 서쪽·청구로4길·다산로32·34·36길 둘레)
import { JONGHAP_GROUND as JH } from "./jonghap_ground_data.js?v=20270424b"; // 동대문종합시장·흥인지문 블록(부지 두 곳 + 종로·율곡로·종로46길 둘레)
import { MUSEUM_GROUND } from "./museum_ground_data.js?v=20270412a"; // 국립중앙박물관·국립한글박물관(부지 안쪽만, 거울못은 뺀다)
import { THEHILL_GROUND as TH } from "./thehill_ground_data.js?v=20270410a"; // 한남더힐·말레이시아대사관 블록(부지 안쪽 + 독서당로·29길·한남대로20길 둘레)
import { THEATER_GROUND as NT } from "./theater_ground_data.js?v=20270424b"; // 국립극장·장충단공원 남쪽(부지 안쪽 + 장충단로·진입로·남산공원길 둘레)
import { SEOULSUP_GROUND as SU } from "./seoulsup_ground_data.js?v=20270414a"; // 서울숲·강변북로·성수동 서쪽(길로 나뉜 부지 안쪽 + 길 둘레)
import { PYEONGCHANG_GROUND as PC } from "./pyeongchang_ground_data.js?v=20270424b"; // 평창동 벽산평창힐스 일대(부지 안쪽 + 평창문화로 둘레)
import { SDKH_GROUND as KH } from "./sdkh_ground_data.js?v=20270331a"; // 신당KCC스위첸·하나유보라·난계로변 주택(부지 안쪽 + 난계로10길 둘레)
import { WALKERHILL_GROUND as WK } from "./walkerhill_ground_data.js?v=20270413a"; // 워커힐 일대(호텔 언덕·아차산로 비탈 전체)
import { SOGANG_GROUND } from "./sogang_ground_data.js?v=20270426d"; // 서강대학교(부지 안쪽만)
import { UOS_GROUND as UO } from "./uos_ground_data.js?v=20270426d"; // 서울시립대학교
import { LOTTETOWER_GROUND as LT } from "./lottetower_ground_data.js?v=20270425a"; // 잠실 롯데월드타워·롯데월드몰(부지 안쪽 + 올림픽로·송파대로·잠실로)
import { KOOKMIN_GROUND as KM } from "./kookmin_ground_data.js?v=20270426d"; // 국민대학교(부지 안쪽만)
import { GANGDONG_GROUND as GN } from "./gangdong_ground_data.js?v=20270411a"; // 강동역 앞 이스트센트럴타워·래미안강동팰리스(부지 안쪽 + 둘레 네 길)
import { NAMSANPARK_A, NAMSANPARK_B as NP } from "./namsanpark_ground_data.js?v=20270420a"; // 남산공원(백범광장 + 위 광장·도서관·유적전시관·오름길 + 소월로·소파로·소월로3길 둘레)
import { GRANDPARK_GROUND as GP } from "./grandpark_ground_data.js?v=20270415a"; // 서울어린이대공원(부지 안쪽 + 능동로·광나루로·자양로·천호대로 둘레)
import { OKSUDONG_GROUND as OK } from "./oksudong_ground_data.js?v=20270410a"; // 옥수동 블록(길로 나뉜 네 블록 + 독서당로·한림말길·한림말3길)
import { DDP_GROUND as DP } from "./ddp_ground_data.js?v=20270424b"; // DDP 블록(부지 안쪽 + 장충단로·을지로·을지로45길·마장로 둘레)
import { PRUGIO_GROUND as PU } from "./prugio_ground_data.js?v=20270424b"; // 신당푸르지오 일대(부지 안쪽 + 청구로·다산로36길 북쪽·공원 앞길 둘레)
import { SHINPYEONG_GROUND } from "./shinpyeong_ground_data.js?v=20270424b"; // 신평화패션타운 블록(부지 안쪽만)
import { SDHD_GROUND as SD } from "./sdhd_ground_data.js?v=20270424b"; // 신당현대아파트(순환길 안 단지 + 금호중·신당푸르지오·모노레일 대지)
import { PUNGNIM_GROUND as PN } from "./pungnim_ground_data.js?v=20270424b"; // 왕십리풍림아이원(부지 안쪽 + 둘레 무학봉길·무학봉7길·난계로4길)
import { NAMDAN_GROUND as ND } from "./namdan_ground_data.js?v=20270424b"; // 금호파크힐스 남단(신금호공원·금호고·117동·성동중앙교회·난계로 상가·119안전센터 + 둘레 금호로·117동 옆 골목)
import { DAEHYUN_GROUND } from "./daehyun_ground_data.js?v=20270424b"; // 대현산배수지공원(모노레일 비탈 포함)
import { DONGDAEMUN_GROUND as DD } from "./dongdaemun_ground_data.js?v=20270424b"; // 동대문 현대아울렛·평화시장 일대(길로 나뉜 일곱 블록)
import { SEOULSTATION_GROUND } from "./seoulstation_ground_data.js?v=20270420a"; // 서울역 앞(서울스퀘어~숭례문~후암로, 길로 나뉜 블록들)
import { WARMEMORIAL_GROUND } from "./warmemorial_ground_data.js?v=20270424b"; // 전쟁기념관·삼각지(길로 나뉜 블록들)
import { WORLDCUP_GROUND as WC } from "./worldcup_ground_data.js?v=20270409a"; // 서울월드컵경기장·평화의공원(부지 안쪽 + 둘레 길·하천)
import { MUHAK_GROUND as MH } from "./muhak_ground_data.js?v=20270203a"; // 무학중·무학여고(길로 나뉜 여섯 블록 + 고산자로·행당로8길·행당로17길·골목 둘레)
import { WXI_GROUND as WX } from "./wxi_ground_data.js?v=20270424b"; // 왕십리자이(부지 안쪽 + 둘레 무학봉7길·난계로 갈림길·금호베스트빌/스위첸 터)
import { HAENGDANG_GROUND } from "./haengdang_ground_data.js?v=20270424b"; // 행당1동(KT 행당지사~나래타워)
import { SAMBU_GROUND } from "./sambu_ground_data.js?v=20270424b"; // 서울숲삼부 단지·왕십리역 광장·행당마을마당
import { CIVIC_GROUND } from "./civic_ground_data.js?v=20270206a"; // 성동구청·성동경찰서 블록
import { HILLSTATE_GROUND as HS, EUNGBONG_GROUND } from "./hillstate_ground_data.js?v=20270424b"; // 힐스테이트 서울숲리버 블록(부지 안쪽 + 금호로·독서당로·금호로 서쪽 길 둘레)과 응봉산
import { EUNGBONG4_GROUND as E4 } from "./eungbong4_ground_data.js?v=20270418a"; // 응봉신동아·금호현대·대림2차·행당신동아(부지 셋 + 독서당로·59길·63길 둘레)
import { GEUMBUK_GROUND as B } from "./geumbuk_ground_data.js?v=20270426d"; // 금북초 블록
import { GEUMHO_GROUND as GH } from "./geumho_ground_data.js?v=20270424b"; // 금호초·열린금호교육문화관 블록(부지 안쪽 + 금호산길·금호산12길 둘레)
import { GEUMHO_SHIFT as GS } from "./geumho_shift_ground_data.js?v=20270326a"; // 금호동 벽산~금호사거리: 기본 지형도 단지와 함께 옮긴 만큼(기준 지도 맞춤)
import { DOWNTOWN_SHIFT as DT } from "./downtown_shift_ground_data.js?v=20270424b"; // 도심(경복궁~서울역~남산): 기본 지형도 단지와 함께 옮긴 만큼(기준 지도 맞춤)
import { BANYAN_BOX, banyanInside, banyanGroundY, banyanRegion } from "./banyan_ground.js?v=20261225a"; // 반얀트리 서울 둘레(비탈·길 높이)
import { HYATT_BOX, hyattInside, hyattGroundY, hyattRegion } from "./hyatt_ground.js?v=20261227a"; // 그랜드 하얏트 서울 둘레(비탈·길 높이)

async function unzip(b64) {
  const t = atob(b64), bin = new Uint8Array(t.length);
  for (let i = 0; i < t.length; i++) bin[i] = t.charCodeAt(i);
  return new Uint8Array(await new Response(new Blob([bin]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
}
async function grid(b64, cols) {
  const u8 = await unzip(b64), d = new Int16Array(u8.buffer), out = new Float32Array(d.length);
  for (let i = 0, acc = 0; i < d.length; i++) { acc = i % cols ? ((acc + d[i]) << 16) >> 16 : d[i]; out[i] = acc / 100; }
  return out;
}
const [ox, oz, oc, ocols, orows] = D.o, [it, is, ic, icols, irows] = D.i, [mt, ms, mc, mcols, mrows] = D.m, [fx, fz, fk] = D.fit;
let O = null, WT = null, I = null, M = null, FULL = null, J = null;
try {
  [O, WT, I, M, FULL, J] = await Promise.all([grid(D.O, ocols), grid(D.W, ocols), grid(D.I, icols), unzip(D.M), unzip(D.F), grid(D.J, icols)]);
} catch (e) { console.warn("[한진타운] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); O = null; }

// 둘레는 게임 지형 그대로 두고 안쪽 땅만 내리는 단지들
const INNER_DATA = [["서울시립대", UO], ["국민대학교", KM], ["서강대학교", SOGANG_GROUND], ["롯데월드타워", LT], ["옥수동", OK], ["한남더힐", TH], ["낙산공원", NK], ["어린이대공원", GP], ["백범광장", NAMSANPARK_A], ["남산공원", NP], ["응봉동", EB], ["옥수동쪽", OE], ["서울숲", SU], ["월드컵경기장", WC], ["강동역", GN], ["국립중앙박물관", MUSEUM_GROUND], ["응봉네단지", E4], ["불암산 힐링타운", BURAM], ["효창공원", HY], ["신당KCC유보라", KH], ["응봉근린공원", GK9], ["전쟁기념관", WARMEMORIAL_GROUND], ["신당삼성", SA], ["평창동", PC], ["서울숲푸르지오", SF], ["국립극장", NT], ["서울역앞", SEOULSTATION_GROUND], ["힐스테이트", HS], ["응봉산", EUNGBONG_GROUND], ["장충단공원", JC], ["대현산공원", DS], ["무학봉공원", MB], ["베네치아", VZ], ["삼성래미안", SR], ["성동고", SG], ["종합시장", JH], ["동대문", DD], ["신평화", SHINPYEONG_GROUND], ["DDP", DP], ["청구이편한세상", EP], ["신당푸르지오", PU], ["성동구청", CIVIC_GROUND], ["무학", MH], ["금파힐남단", ND], ["행당대림", DAELIM_GROUND], ["극동미라주", KUKDONG_GROUND], ["청계벽산", CHEONGGYE_GROUND], ["N서울타워", N], ["신라호텔", SL], ["금호센트럴자이", XG], ["금호벽산", BY], ["신금호파크자이", XP], ["래미안금호하이리버", HR], ["텐즈힐", TS], ["텐즈힐2", TS2], ["센트라스", CT], ["센트라스 동쪽", CE], ["하이베르", HV], ["신당현대", SD], ["풍림아이원", PN], ["왕십리자이", WX], ["대현산배수지공원", DAEHYUN_GROUND], ["서울숲삼부", SAMBU_GROUND], ["행당1동", HAENGDANG_GROUND]];
export const TOWN_HOLES = [...([...(SAMBU_GROUND.holes || []), ...(SU.holes || [])]), ...(WC.holes || []), ...(LT.holes || [])]; // 굴 입구처럼 땅을 뚫는 자리(raw 다각형)
const INNER = (await Promise.all(INNER_DATA.map(async ([name, E]) => {
  const [et, es, ec, ecols, erows] = E.i, [nt, ns, nc, ncols, nrows] = E.m, [gx, gz, gk] = E.fit;
  try {
    const [EI, EM, EF, EJ] = await Promise.all([grid(E.I, ecols), unzip(E.M), unzip(E.F), grid(E.J, ecols)]);
    const box = [gx + gk * nt, gz + gk * ns, gx + gk * (nt + (ncols - 1) * nc), gz + gk * (ns + (nrows - 1) * nc)]; // raw
    const has = (B, x, z) => {
      if (x < box[0] || x > box[2] || z < box[1] || z > box[3]) return false;
      const k = Math.round(((z - gz) / gk - ns) / nc) * ncols + Math.round(((x - gx) / gk - nt) / nc);
      return ((B[k >> 3] >> (7 - (k & 7))) & 1) === 1;
    };
    const at = (G, x, z) => bil(G, ecols, erows, ((x - gx) / gk - et) / ec, ((z - gz) / gk - es) / ec);
    return { name, box, inside: (x, z) => has(EM, x, z), outline: (x, z) => has(EF, x, z), low: (x, z) => at(EI, x, z), floor: (x, z) => at(EJ, x, z), edge: E.edge.map(([t, q]) => [gx + gk * t, gz + gk * q]), rings: (E.rings || []).map((r) => r.map(([t, q]) => [gx + gk * t, gz + gk * q])) };
  } catch (e) { console.warn(`[${name}] 단지 땅 데이터를 못 읽어 원래 지형을 쓴다`, e); return null; }
}))).filter(Boolean);

// 어느 단지 안인지 물을 때마다 단지를 모두 훑으면 동네를 지을 때 몇 초씩 걸린다 — 100raw 칸마다 걸친 단지만 적어 둔다(순서는 INNER 그대로라 답이 같다)
const INNER_CELL = 100, NO_INNER = [], innerCells = new Map();
INNER.forEach((t) => {
  for (let i = Math.floor(t.box[0] / INNER_CELL); i <= Math.floor(t.box[2] / INNER_CELL); i++)
    for (let j = Math.floor(t.box[1] / INNER_CELL); j <= Math.floor(t.box[3] / INNER_CELL); j++) {
      const k = i * 65536 + j, l = innerCells.get(k);
      if (l) l.push(t); else innerCells.set(k, [t]);
    }
});
const innerNear = (x, z) => innerCells.get(Math.floor(x / INNER_CELL) * 65536 + Math.floor(z / INNER_CELL)) || NO_INNER;
// 같은 자리를 잇달아 여러 번 묻기 때문에 마지막 답을 기억한다
let iaX = NaN, iaZ = NaN, iaT, ioX = NaN, ioZ = NaN, ioT;
function innerAt(x, z) {
  if (x === iaX && z === iaZ) return iaT;
  const l = innerNear(x, z); let t;
  for (let i = 0; i < l.length; i++) if (l[i].inside(x, z)) { t = l[i]; break; }
  iaX = x; iaZ = z; return (iaT = t);
}
function outlineAt(x, z) {
  if (x === ioX && z === ioZ) return ioT;
  const l = innerNear(x, z); let t;
  for (let i = 0; i < l.length; i++) if (l[i].outline(x, z)) { t = l[i]; break; }
  ioX = x; ioZ = z; return (ioT = t);
}

// 남산 정상(place_N서울타워.glb): 90m 격자 지형에는 광장·케이블카 승강장 단차가 없어서, 둘레 바깥 산비탈까지 네모 안을 통째로 정한다
// (네모 가장자리에서는 원래 지형과 같은 높이라 이음매가 없다). 단지 안쪽은 위 INNER와 같은 방식으로 내린다
const [nox, noz, noc, nocols, norows] = N.o;
let NO = null;
try { if (INNER.some((t) => t.name === "N서울타워")) NO = await grid(N.O, nocols); } catch (e) { console.warn("[N서울타워] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); }
export const NAMSAN_BOX = NO ? [nox, noz, nox + (nocols - 1) * noc, noz + (norows - 1) * noc] : null; // raw
const inNamsan = (x, z) => NO !== null && x > NAMSAN_BOX[0] && x < NAMSAN_BOX[2] && z > NAMSAN_BOX[1] && z < NAMSAN_BOX[3];
const namsanY = (x, z, base) => {
  const w = Math.min(1, Math.min(x - NAMSAN_BOX[0], NAMSAN_BOX[2] - x, z - NAMSAN_BOX[1], NAMSAN_BOX[3] - z) / 12);
  return base + (bil(NO, nocols, norows, (x - nox) / noc, (z - noz) / noc) - base) * w;
};

// 신라호텔·장충체육관: 90m 격자 지형이 호텔 언덕보다 5~12m 낮거나 높아서, 둘레 비탈과 장충단로·동호로 높이를 네모 안에서 통째로 정한다
// (SL.ring 밖은 원래 지형과 같은 값이라 이음매가 없다)
const [slx, slz, slc, slcols, slrows] = SL.o;
let SLO = null;
try { if (INNER.some((t) => t.name === "신라호텔")) SLO = await grid(SL.O, slcols); } catch (e) { console.warn("[신라호텔] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); }
const SHILLA_BOX = SLO ? [slx, slz, slx + (slcols - 1) * slc, slz + (slrows - 1) * slc] : null; // raw
const inShilla = (x, z) => {
  if (!SHILLA_BOX || x <= SHILLA_BOX[0] || x >= SHILLA_BOX[2] || z <= SHILLA_BOX[1] || z >= SHILLA_BOX[3]) return false;
  let c = false; const P = SL.ring;
  for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > z) !== (P[j][1] > z) && x < ((P[j][0] - P[i][0]) * (z - P[i][1])) / (P[j][1] - P[i][1]) + P[i][0]) c = !c;
  return c;
};
const shillaY = (x, z) => bil(SLO, slcols, slrows, (x - slx) / slc, (z - slz) / slc);
// 땅 메시를 나누는 영역 번호: 비탈은 높이 0.6m마다 다른 번호, 부지 안은 null(옹벽 안쪽 규칙을 따른다)
const shillaRegion = (x, z) => (!inShilla(x, z) || innerAt(x, z) ? null : -9000 - Math.round((shillaY(x, z) + 60) / 0.6));

// 금호센트럴자이 블록 둘레: 새 도로(무수막18길·금호로 남쪽·무수막길 동쪽) 폭 안은 길 높이, 멀어질수록 원래 지형(비중 XW)
const [xix, xiz, xic, xicols, xirows] = XG.o;
let XO = null, XW = null;
try { if (INNER.some((t) => t.name === "금호센트럴자이")) [XO, XW] = await Promise.all([grid(XG.O, xicols), grid(XG.W, xicols)]); } catch (e) { console.warn("[금호센트럴자이] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); XO = null; }
const XI_BOX = XO ? [xix, xiz, xix + (xicols - 1) * xic, xiz + (xirows - 1) * xic] : null; // raw
const xiW = (x, z) => (XI_BOX && x > XI_BOX[0] && x < XI_BOX[2] && z > XI_BOX[1] && z < XI_BOX[3] ? bil(XW, xicols, xirows, (x - xix) / xic, (z - xiz) / xic) : 0);
const xiY = (x, z, base, w) => base + (bil(XO, xicols, xirows, (x - xix) / xic, (z - xiz) / xic) - base) * w;
const xiRegion = (x, z) => (xiW(x, z) <= 0.02 || innerAt(x, z) ? null : -11000 - Math.round((bil(XO, xicols, xirows, (x - xix) / xic, (z - xiz) / xic) + 60) / 0.6));

// 금호동 벽산아파트: 단지 안 도로·난계로 옆길·독서당로55길 폭 안은 길 높이, 멀어질수록 원래 지형(자이블록과 같은 방식)
const [byx, byz, byc, bycols, byrows] = BY.o;
let BYO = null, BYW = null;
try { if (INNER.some((t) => t.name === "금호벽산")) [BYO, BYW] = await Promise.all([grid(BY.O, bycols), grid(BY.W, bycols)]); } catch (e) { console.warn("[금호벽산] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); BYO = null; }
const BY_BOX = BYO ? [byx, byz, byx + (bycols - 1) * byc, byz + (byrows - 1) * byc] : null; // raw
const byW = (x, z) => (BY_BOX && x > BY_BOX[0] && x < BY_BOX[2] && z > BY_BOX[1] && z < BY_BOX[3] ? bil(BYW, bycols, byrows, (x - byx) / byc, (z - byz) / byc) : 0);
const byO = (x, z) => bil(BYO, bycols, byrows, (x - byx) / byc, (z - byz) / byc);
const byY = (x, z, base, w) => base + (byO(x, z) - base) * w;
// 벽산 둘레의 옅은 자리(비중 0~1)는 한진타운 둘레 땅 위에 얹는다
const hjOuter = (x, z, base) => { if (!inBox(x, z)) return base; const u = (x - ox) / oc, v = (z - oz) / oc, w = bil(WT, ocols, orows, u, v); return w > 0 ? base + (bil(O, ocols, orows, u, v) - base) * w : base; };
const byRegion = (x, z) => (byW(x, z) <= 0.02 || innerAt(x, z) ? null : -15000 - Math.round((byO(x, z) + 60) / 0.6));

// 신금호파크자이: 둘레 길(매봉18길·금호산15가길·금호중앙교회 앞길) 폭 안은 길 높이, 멀어질수록 원래 지형(벽산과 같은 방식)
const [xpx, xpz, xpc, xpcols, xprows] = XP.o;
let XPO = null, XPW = null;
try { if (INNER.some((t) => t.name === "신금호파크자이")) [XPO, XPW] = await Promise.all([grid(XP.O, xpcols), grid(XP.W, xpcols)]); } catch (e) { console.warn("[신금호파크자이] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); XPO = null; }
const XP_BOX = XPO ? [xpx, xpz, xpx + (xpcols - 1) * xpc, xpz + (xprows - 1) * xpc] : null; // raw
const xpW = (x, z) => (XP_BOX && x > XP_BOX[0] && x < XP_BOX[2] && z > XP_BOX[1] && z < XP_BOX[3] ? bil(XPW, xpcols, xprows, (x - xpx) / xpc, (z - xpz) / xpc) : 0);
const xpO = (x, z) => bil(XPO, xpcols, xprows, (x - xpx) / xpc, (z - xpz) / xpc);
const xpY = (x, z, base, w) => base + (xpO(x, z) - base) * w;
const xpRegion = (x, z) => (xpW(x, z) <= 0.02 || innerAt(x, z) ? null : -17000 - Math.round((xpO(x, z) + 60) / 0.6));

// 래미안금호하이리버: 둘레 길(무수막길·공원 남쪽 골목) 폭 안은 길 높이, 멀어질수록 원래 지형(파크자이와 같은 방식)
const [hrx, hrz, hrc, hrcols, hrrows] = HR.o;
let HRO = null, HRW = null;
try { if (INNER.some((t) => t.name === "래미안금호하이리버")) [HRO, HRW] = await Promise.all([grid(HR.O, hrcols), grid(HR.W, hrcols)]); } catch (e) { console.warn("[래미안금호하이리버] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); HRO = null; }
const HR_BOX = HRO ? [hrx, hrz, hrx + (hrcols - 1) * hrc, hrz + (hrrows - 1) * hrc] : null; // raw
const hrW = (x, z) => (HR_BOX && x > HR_BOX[0] && x < HR_BOX[2] && z > HR_BOX[1] && z < HR_BOX[3] ? bil(HRW, hrcols, hrrows, (x - hrx) / hrc, (z - hrz) / hrc) : 0);
const hrO = (x, z) => bil(HRO, hrcols, hrrows, (x - hrx) / hrc, (z - hrz) / hrc);
const hrY = (x, z, base, w) => base + (hrO(x, z) - base) * w;
const hrRegion = (x, z) => (hrW(x, z) <= 0.02 || innerAt(x, z) ? null : -18000 - Math.round((hrO(x, z) + 60) / 0.6));

// 텐즈힐 1단지: 단지 안 길(서쪽길·가운뎃길·정문길·동쪽길) 폭 안은 길 높이, 멀어질수록 원래 지형(파크자이와 같은 방식)
const [tsx, tsz, tsc, tscols, tsrows] = TS.o;
let TSO = null, TSW = null;
try { if (INNER.some((t) => t.name === "텐즈힐")) [TSO, TSW] = await Promise.all([grid(TS.O, tscols), grid(TS.W, tscols)]); } catch (e) { console.warn("[텐즈힐] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); TSO = null; }
const TS_BOX = TSO ? [tsx, tsz, tsx + (tscols - 1) * tsc, tsz + (tsrows - 1) * tsc] : null; // raw
const ts1W = (x, z) => (TS_BOX && x > TS_BOX[0] && x < TS_BOX[2] && z > TS_BOX[1] && z < TS_BOX[3] ? bil(TSW, tscols, tsrows, (x - tsx) / tsc, (z - tsz) / tsc) : 0);
// 텐즈힐 2단지: 정문길(마장로 ↔ 난계로24길) 둘레. 1단지와 같은 방식이고 두 격자가 겹치는 자리는 비중이 큰 쪽을 쓴다
const [ts2x, ts2z, ts2c, ts2cols, ts2rows] = TS2.o;
let TS2O = null, TS2W = null;
try { if (INNER.some((t) => t.name === "텐즈힐2")) [TS2O, TS2W] = await Promise.all([grid(TS2.O, ts2cols), grid(TS2.W, ts2cols)]); } catch (e) { console.warn("[텐즈힐2] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); TS2O = null; }
const TS2_BOX = TS2O ? [ts2x, ts2z, ts2x + (ts2cols - 1) * ts2c, ts2z + (ts2rows - 1) * ts2c] : null; // raw
const ts2W = (x, z) => (TS2_BOX && x > TS2_BOX[0] && x < TS2_BOX[2] && z > TS2_BOX[1] && z < TS2_BOX[3] ? bil(TS2W, ts2cols, ts2rows, (x - ts2x) / ts2c, (z - ts2z) / ts2c) : 0);
// 센트라스 서쪽: 난계로·연결도로 둘레(텐즈힐·하이베르와 겹치는 자리는 비중이 큰 쪽)
const [ctx, ctz, ctc, ctcols, ctrows] = CT.o;
let CTO = null, CTW = null;
try { if (INNER.some((t) => t.name === "센트라스")) [CTO, CTW] = await Promise.all([grid(CT.O, ctcols), grid(CT.W, ctcols)]); } catch (e) { console.warn("[센트라스] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); CTO = null; }
const CT_BOX = CTO ? [ctx, ctz, ctx + (ctcols - 1) * ctc, ctz + (ctrows - 1) * ctc] : null; // raw
const ctW = (x, z) => (CT_BOX && x > CT_BOX[0] && x < CT_BOX[2] && z > CT_BOX[1] && z < CT_BOX[3] ? bil(CTW, ctcols, ctrows, (x - ctx) / ctc, (z - ctz) / ctc) : 0);
// 센트라스 동쪽: 주거동과 상가동 사이 남쪽 길 둘레(서쪽 연결도로와 이어진다)
const [cex, cez, cec, cecols, cerows] = CE.o;
let CEO = null, CEW = null;
try { if (INNER.some((t) => t.name === "센트라스 동쪽")) [CEO, CEW] = await Promise.all([grid(CE.O, cecols), grid(CE.W, cecols)]); } catch (e) { console.warn("[센트라스 동쪽] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); CEO = null; }
const CE_BOX = CEO ? [cex, cez, cex + (cecols - 1) * cec, cez + (cerows - 1) * cec] : null; // raw
const ceW = (x, z) => (CE_BOX && x > CE_BOX[0] && x < CE_BOX[2] && z > CE_BOX[1] && z < CE_BOX[3] ? bil(CEW, cecols, cerows, (x - cex) / cec, (z - cez) / cec) : 0);
// 래미안신당하이베르: 단지 큰길·다산로36가길·퇴계로88가길·90길 둘레(텐즈힐과 떨어져 있어 비중이 큰 쪽 하나만 쓴다)
const [hvx, hvz, hvc, hvcols, hvrows] = HV.o;
let HVO = null, HVW = null;
try { if (INNER.some((t) => t.name === "하이베르")) [HVO, HVW] = await Promise.all([grid(HV.O, hvcols), grid(HV.W, hvcols)]); } catch (e) { console.warn("[하이베르] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); HVO = null; }
const HV_BOX = HVO ? [hvx, hvz, hvx + (hvcols - 1) * hvc, hvz + (hvrows - 1) * hvc] : null; // raw
const hvW = (x, z) => (HV_BOX && x > HV_BOX[0] && x < HV_BOX[2] && z > HV_BOX[1] && z < HV_BOX[3] ? bil(HVW, hvcols, hvrows, (x - hvx) / hvc, (z - hvz) / hvc) : 0);
// 신당현대아파트: 단지 순환길·서문길·다산로36길 둘레. 하이베르·한진 둘레 땅(tsY까지) 위에 얹는다
const [sdx, sdz, sdc, sdcols, sdrows] = SD.o;
let SDO = null, SDW = null;
try { if (INNER.some((t) => t.name === "신당현대")) [SDO, SDW] = await Promise.all([grid(SD.O, sdcols), grid(SD.W, sdcols)]); } catch (e) { console.warn("[신당현대] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); SDO = null; }
const SD_BOX = SDO ? [sdx, sdz, sdx + (sdcols - 1) * sdc, sdz + (sdrows - 1) * sdc] : null; // raw
const sdW = (x, z) => (SD_BOX && x > SD_BOX[0] && x < SD_BOX[2] && z > SD_BOX[1] && z < SD_BOX[3] ? bil(SDW, sdcols, sdrows, (x - sdx) / sdc, (z - sdz) / sdc) : 0);
const sdO = (x, z) => bil(SDO, sdcols, sdrows, (x - sdx) / sdc, (z - sdz) / sdc);
const sdY = (x, z, base, w) => { const tw = tsW(x, z), nw = pnW(x, z), b0 = nw > 0 ? pnY(x, z, hjOuter(x, z, base), nw) : hjOuter(x, z, base), b = tw > 0 ? tsY(x, z, b0, tw) : b0; return b + (sdO(x, z) - b) * w; };
const sdRegion = (x, z) => (sdW(x, z) <= 0.02 || innerAt(x, z) ? null : -22000 - Math.round((sdO(x, z) + 60) / 0.6));
const ts0W = (x, z) => Math.max(ts1W(x, z), ts2W(x, z), hvW(x, z));
const tsW = (x, z) => Math.max(ts0W(x, z), ctW(x, z), ceW(x, z));
const tsO = (x, z) => (ceW(x, z) > Math.max(ts0W(x, z), ctW(x, z)) ? bil(CEO, cecols, cerows, (x - cex) / cec, (z - cez) / cec) : ctW(x, z) > ts0W(x, z) ? bil(CTO, ctcols, ctrows, (x - ctx) / ctc, (z - ctz) / ctc) : hvW(x, z) > 0 ? bil(HVO, hvcols, hvrows, (x - hvx) / hvc, (z - hvz) / hvc) : ts2W(x, z) > ts1W(x, z) ? bil(TS2O, ts2cols, ts2rows, (x - ts2x) / ts2c, (z - ts2z) / ts2c) : bil(TSO, tscols, tsrows, (x - tsx) / tsc, (z - tsz) / tsc));
const tsY = (x, z, base, w) => base + (tsO(x, z) - base) * w;
const tsRegion = (x, z) => (tsW(x, z) <= 0.02 || innerAt(x, z) ? null : -19000 - Math.round((tsO(x, z) + 60) / 0.6));

// 왕십리풍림아이원: 둘레 길(무학봉길·무학봉7길·난계로4길) 폭 안은 길 높이, 멀어질수록 원래 지형(파크자이와 같은 방식). 한진타운 둘레 땅과 겹치는 자리는 그 위에 얹는다
const [pnx, pnz, pnc, pncols, pnrows] = PN.o;
let PNO = null, PNW = null;
try { if (INNER.some((t) => t.name === "풍림아이원")) [PNO, PNW] = await Promise.all([grid(PN.O, pncols), grid(PN.W, pncols)]); } catch (e) { console.warn("[풍림아이원] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); PNO = null; }
const PN_BOX = PNO ? [pnx, pnz, pnx + (pncols - 1) * pnc, pnz + (pnrows - 1) * pnc] : null; // raw
const pnW = (x, z) => (PN_BOX && x > PN_BOX[0] && x < PN_BOX[2] && z > PN_BOX[1] && z < PN_BOX[3] ? bil(PNW, pncols, pnrows, (x - pnx) / pnc, (z - pnz) / pnc) : 0);
const pnO = (x, z) => bil(PNO, pncols, pnrows, (x - pnx) / pnc, (z - pnz) / pnc);
const pnY = (x, z, base, w) => base + (pnO(x, z) - base) * w;
const pnRegion = (x, z) => (pnW(x, z) <= 0.02 || innerAt(x, z) ? null : -20000 - Math.round((pnO(x, z) + 60) / 0.6));

// 왕십리자이: 둘레 길과 앞으로 지을 단지 터의 높이. 다른 단지 땅 위에 마지막으로 얹는다(다른 단지 부지 안에서는 비중 0)
const [wxx, wxz, wxc, wxcols, wxrows] = WX.o;
let WXO = null, WXW = null;
try { if (INNER.some((t) => t.name === "왕십리자이")) [WXO, WXW] = await Promise.all([grid(WX.O, wxcols), grid(WX.W, wxcols)]); } catch (e) { console.warn("[왕십리자이] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); WXO = null; }
const WX_BOX = WXO ? [wxx, wxz, wxx + (wxcols - 1) * wxc, wxz + (wxrows - 1) * wxc] : null; // raw
const wxW = (x, z) => (WX_BOX && x > WX_BOX[0] && x < WX_BOX[2] && z > WX_BOX[1] && z < WX_BOX[3] && !innerAt(x, z) ? bil(WXW, wxcols, wxrows, (x - wxx) / wxc, (z - wxz) / wxc) : 0);
const wxO = (x, z) => bil(WXO, wxcols, wxrows, (x - wxx) / wxc, (z - wxz) / wxc);
const wxY = (x, z, y, w) => y + (wxO(x, z) - y) * w;
const wxRegion = (x, z) => (wxW(x, z) <= 0.02 || innerAt(x, z) ? null : -21000 - Math.round((wxO(x, z) + 60) / 0.6));

// 금호파크힐스 남단: 좁힌 금호로와 117동 옆 골목 둘레 높이. 왕십리자이처럼 다른 땅 위에 마지막으로 얹는다(다른 단지 부지 안에서는 비중 0)
const [ndx, ndz, ndc, ndcols, ndrows] = ND.o;
let NDO = null, NDW = null;
try { if (INNER.some((t) => t.name === "금파힐남단")) [NDO, NDW] = await Promise.all([grid(ND.O, ndcols), grid(ND.W, ndcols)]); } catch (e) { console.warn("[금파힐남단] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); NDO = null; }
const ND_BOX = NDO ? [ndx, ndz, ndx + (ndcols - 1) * ndc, ndz + (ndrows - 1) * ndc] : null; // raw
const ndW = (x, z) => (ND_BOX && x > ND_BOX[0] && x < ND_BOX[2] && z > ND_BOX[1] && z < ND_BOX[3] && !innerAt(x, z) ? bil(NDW, ndcols, ndrows, (x - ndx) / ndc, (z - ndz) / ndc) : 0);
const ndO = (x, z) => bil(NDO, ndcols, ndrows, (x - ndx) / ndc, (z - ndz) / ndc);
const ndY = (x, z, y, w) => y + (ndO(x, z) - y) * w;
const ndRegion = (x, z) => (ndW(x, z) <= 0.02 || innerAt(x, z) ? null : -23000 - Math.round((ndO(x, z) + 60) / 0.6));
// 힐스테이트 서울숲리버 둘레: 금호로·독서당로·금호로 서쪽 비스듬한 길·금호로3가길 높이. 금파힐 남단과 같은 방식
const [hsx, hsz, hsc, hscols, hsrows] = HS.o;
let HSO = null, HSW = null;
try { if (INNER.some((t) => t.name === "힐스테이트")) [HSO, HSW] = await Promise.all([grid(HS.O, hscols), grid(HS.W, hscols)]); } catch (e) { console.warn("[힐스테이트] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); HSO = null; }
const HS_BOX = HSO ? [hsx, hsz, hsx + (hscols - 1) * hsc, hsz + (hsrows - 1) * hsc] : null; // raw
const hsW = (x, z) => (HS_BOX && x > HS_BOX[0] && x < HS_BOX[2] && z > HS_BOX[1] && z < HS_BOX[3] && !innerAt(x, z) ? bil(HSW, hscols, hsrows, (x - hsx) / hsc, (z - hsz) / hsc) : 0);
const hsO = (x, z) => bil(HSO, hscols, hsrows, (x - hsx) / hsc, (z - hsz) / hsc);
const hsY = (x, z, y, w) => y + (hsO(x, z) - y) * w;
const hsRegion = (x, z) => (hsW(x, z) <= 0.02 || innerAt(x, z) ? null : -31000 - Math.round((hsO(x, z) + 60) / 0.6));

// 베네치아메가몰: 마장로9길·롯데캐슬 윗길·난계로21길·23길 둘레 높이
const [vzx, vzz, vzc, vzcols, vzrows] = VZ.o;
let VZO = null, VZW = null;
try { if (INNER.some((t) => t.name === "베네치아")) [VZO, VZW] = await Promise.all([grid(VZ.O, vzcols), grid(VZ.W, vzcols)]); } catch (e) { console.warn("[베네치아] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); VZO = null; }
const VZ_BOX = VZO ? [vzx, vzz, vzx + (vzcols - 1) * vzc, vzz + (vzrows - 1) * vzc] : null; // raw
const vzIn = (x, z) => VZ_BOX && x > VZ_BOX[0] && x < VZ_BOX[2] && z > VZ_BOX[1] && z < VZ_BOX[3];
const vzW = (x, z) => (vzIn(x, z) && !innerAt(x, z) ? bil(VZW, vzcols, vzrows, (x - vzx) / vzc, (z - vzz) / vzc) : 0);
const vzO = (x, z) => bil(VZO, vzcols, vzrows, (x - vzx) / vzc, (z - vzz) / vzc);
const vzY = (x, z, y, w) => y + (vzO(x, z) - y) * w;
const vzRegion = (x, z) => (vzW(x, z) <= 0.02 || innerAt(x, z) ? null : -31000 - Math.round((vzO(x, z) + 60) / 0.6));

// 옥수역 동쪽 블록: 독서당로40·42길, 옥수현대·풍림 단지 길 둘레 높이
const [oex, oez, oec, oecols, oerows] = OE.o;
let OEO = null, OEW = null;
try { if (INNER.some((t) => t.name === "옥수동쪽")) [OEO, OEW] = await Promise.all([grid(OE.O, oecols), grid(OE.W, oecols)]); } catch (e) { console.warn("[옥수동쪽] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); OEO = null; }
const OE_BOX = OEO ? [oex, oez, oex + (oecols - 1) * oec, oez + (oerows - 1) * oec] : null; // raw
const oeIn = (x, z) => OE_BOX && x > OE_BOX[0] && x < OE_BOX[2] && z > OE_BOX[1] && z < OE_BOX[3];
const oeW = (x, z) => (oeIn(x, z) && !innerAt(x, z) ? bil(OEW, oecols, oerows, (x - oex) / oec, (z - oez) / oec) : 0);
const oeWo = (x, z) => (oeIn(x, z) ? bil(OEW, oecols, oerows, (x - oex) / oec, (z - oez) / oec) : 0); // 부지 안도 새 높이로 답한다
const oeO = (x, z) => bil(OEO, oecols, oerows, (x - oex) / oec, (z - oez) / oec);
const oeY = (x, z, y, w) => y + (oeO(x, z) - y) * w;
const oeRegion = (x, z) => (oeW(x, z) <= 0.02 || innerAt(x, z) ? null : -43000 - Math.round((oeO(x, z) + 60) / 0.6));

// 서울숲푸르지오·달맞이근린공원: 금호로 남쪽·금호로1·3길·단지 길·산책로 둘레 높이. 금호삼성래미안 둘레 땅 위에 얹는다(다른 단지 부지 안에서는 비중 0)
const [sfx, sfz, sfc, sfcols, sfrows] = SF.o;
let SFO = null, SFW = null;
try { if (INNER.some((t) => t.name === "서울숲푸르지오")) [SFO, SFW] = await Promise.all([grid(SF.O, sfcols), grid(SF.W, sfcols)]); } catch (e) { console.warn("[서울숲푸르지오] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); SFO = null; }
const SF_BOX = SFO ? [sfx, sfz, sfx + (sfcols - 1) * sfc, sfz + (sfrows - 1) * sfc] : null; // raw
const sfIn = (x, z) => SF_BOX && x > SF_BOX[0] && x < SF_BOX[2] && z > SF_BOX[1] && z < SF_BOX[3];
const sfW = (x, z) => (sfIn(x, z) && !innerAt(x, z) ? bil(SFW, sfcols, sfrows, (x - sfx) / sfc, (z - sfz) / sfc) : 0);
const sfO = (x, z) => bil(SFO, sfcols, sfrows, (x - sfx) / sfc, (z - sfz) / sfc);
const sfY = (x, z, y, w) => { const q = srW(x, z); if (q > 0) y = srY(x, z, y, q); return y + (sfO(x, z) - y) * w; };
const sfRegion = (x, z) => (sfW(x, z) <= 0.02 || innerAt(x, z) ? null : -30000 - Math.round((sfO(x, z) + 60) / 0.6));

// 응봉동: 실제 자리로 옮긴 독서당로 동쪽 절반·62길·고산자로 옆길 둘레 높이. 다른 단지 둘레 땅 위에 맨 나중에 얹는다(단지 부지 안에서는 비중 0)
const [ebx, ebz, ebc, ebcols, ebrows] = EB.o;
let EBO = null, EBW = null;
try { if (INNER.some((t) => t.name === "응봉동")) [EBO, EBW] = await Promise.all([grid(EB.O, ebcols), grid(EB.W, ebcols)]); } catch (e) { console.warn("[응봉동] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); EBO = null; }
const EB_BOX = EBO ? [ebx, ebz, ebx + (ebcols - 1) * ebc, ebz + (ebrows - 1) * ebc] : null; // raw
const ebIn = (x, z) => EB_BOX && x > EB_BOX[0] && x < EB_BOX[2] && z > EB_BOX[1] && z < EB_BOX[3];
const ebW = (x, z) => (ebIn(x, z) && !innerAt(x, z) ? bil(EBW, ebcols, ebrows, (x - ebx) / ebc, (z - ebz) / ebc) : 0);
const ebO = (x, z) => bil(EBO, ebcols, ebrows, (x - ebx) / ebc, (z - ebz) / ebc);
const ebY = (x, z, y, w) => y + (ebO(x, z) - y) * w;
const ebRegion = (x, z) => (ebW(x, z) <= 0.02 || innerAt(x, z) ? null : -41000 - Math.round((ebO(x, z) + 60) / 0.6));

// 금호삼성래미안: 옮긴 금호로·독서당로와 51길 둘레 높이. 벽산·하이리버 둘레 땅 위에 얹는다(다른 단지 부지 안에서는 비중 0)
const [srx, srz, src, srcols, srrows] = SR.o;
let SRO = null, SRW = null;
try { if (INNER.some((t) => t.name === "삼성래미안")) [SRO, SRW] = await Promise.all([grid(SR.O, srcols), grid(SR.W, srcols)]); } catch (e) { console.warn("[삼성래미안] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); SRO = null; }
const SR_BOX = SRO ? [srx, srz, srx + (srcols - 1) * src, srz + (srrows - 1) * src] : null; // raw
const srIn = (x, z) => SR_BOX && x > SR_BOX[0] && x < SR_BOX[2] && z > SR_BOX[1] && z < SR_BOX[3];
const srW = (x, z) => (srIn(x, z) && !innerAt(x, z) ? bil(SRW, srcols, srrows, (x - srx) / src, (z - srz) / src) : 0);
const srO = (x, z) => bil(SRO, srcols, srrows, (x - srx) / src, (z - srz) / src);
const srY = (x, z, y, w) => y + (srO(x, z) - y) * w;
const srRegion = (x, z) => (srW(x, z) <= 0.02 || innerAt(x, z) ? null : -29000 - Math.round((srO(x, z) + 60) / 0.6));

// 응봉네단지: 독서당로·59길·63길 둘레 높이. 다른 단지 둘레 땅 위에 마지막으로 얹는다(단지 부지 안에서는 비중 0)
const [e4x, e4z, e4c, e4cols, e4rows] = E4.o;
let E4O = null, E4G = null;
try { if (INNER.some((t) => t.name === "응봉네단지")) [E4O, E4G] = await Promise.all([grid(E4.O, e4cols), grid(E4.W, e4cols)]); } catch (e) { console.warn("[응봉네단지] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); E4O = null; }
const E4_BOX = E4O ? [e4x, e4z, e4x + (e4cols - 1) * e4c, e4z + (e4rows - 1) * e4c] : null; // raw
const e4W = (x, z) => (E4_BOX && x > E4_BOX[0] && x < E4_BOX[2] && z > E4_BOX[1] && z < E4_BOX[3] && !innerAt(x, z) ? bil(E4G, e4cols, e4rows, (x - e4x) / e4c, (z - e4z) / e4c) : 0);
const e4O = (x, z) => bil(E4O, e4cols, e4rows, (x - e4x) / e4c, (z - e4z) / e4c);
const e4Region = (x, z) => (e4W(x, z) <= 0.02 || innerAt(x, z) ? null : -38000 - Math.round((e4O(x, z) + 60) / 0.6));

// 성동고 일대: 새 골목길과 옮긴 퇴계로 둘레 높이. 하이베르 둘레 땅 위에 얹는다(다른 단지 부지 안에서는 비중 0)
const [sgx, sgz, sgc, sgcols, sgrows] = SG.o;
let SGO = null, SGW = null;
try { if (INNER.some((t) => t.name === "성동고")) [SGO, SGW] = await Promise.all([grid(SG.O, sgcols), grid(SG.W, sgcols)]); } catch (e) { console.warn("[성동고] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); SGO = null; }
const SG_BOX = SGO ? [sgx, sgz, sgx + (sgcols - 1) * sgc, sgz + (sgrows - 1) * sgc] : null; // raw
const sgIn = (x, z) => SG_BOX && x > SG_BOX[0] && x < SG_BOX[2] && z > SG_BOX[1] && z < SG_BOX[3];
const sgW = (x, z) => (sgIn(x, z) && !innerAt(x, z) ? bil(SGW, sgcols, sgrows, (x - sgx) / sgc, (z - sgz) / sgc) : 0);
const sgO = (x, z) => bil(SGO, sgcols, sgrows, (x - sgx) / sgc, (z - sgz) / sgc);
const sgY = (x, z, y, w) => y + (sgO(x, z) - y) * w;
const sgRegion = (x, z) => (sgW(x, z) <= 0.02 || innerAt(x, z) ? null : -28000 - Math.round((sgO(x, z) + 60) / 0.6));

// 청구이편한세상: 청구로 서쪽·청구로4길·다산로32·34·36길 북서쪽 둘레 높이. 신당푸르지오 둘레 땅 위에 얹는다(다른 단지 부지 안에서는 비중 0)
const [epx, epz, epc, epcols, eprows] = EP.o;
let EPO = null, EPW = null;
try { if (INNER.some((t) => t.name === "청구이편한세상")) [EPO, EPW] = await Promise.all([grid(EP.O, epcols), grid(EP.W, epcols)]); } catch (e) { console.warn("[청구이편한세상] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); EPO = null; }
const EP_BOX = EPO ? [epx, epz, epx + (epcols - 1) * epc, epz + (eprows - 1) * epc] : null; // raw
const epIn = (x, z) => EP_BOX && x > EP_BOX[0] && x < EP_BOX[2] && z > EP_BOX[1] && z < EP_BOX[3];
const epW = (x, z) => (epIn(x, z) && !innerAt(x, z) ? bil(EPW, epcols, eprows, (x - epx) / epc, (z - epz) / epc) : 0);
const epO = (x, z) => bil(EPO, epcols, eprows, (x - epx) / epc, (z - epz) / epc);
const epY = (x, z, y, w) => { const pu = puW(x, z); if (pu > 0) y = puY(x, z, y, pu); return y + (epO(x, z) - y) * w; };
const epRegion = (x, z) => (epW(x, z) <= 0.02 || innerAt(x, z) ? null : -26000 - Math.round((epO(x, z) + 60) / 0.6));

// 종합시장: 둘레 길 높이. 수치표고(90m)의 낙산 자락이 종로까지 번져 흥인지문 교차로가 7m 솟아 있던 것을 편다
const [jhx, jhz, jhc, jhcols, jhrows] = JH.o;
let JHO = null, JHW = null;
try { if (INNER.some((t) => t.name === "종합시장")) [JHO, JHW] = await Promise.all([grid(JH.O, jhcols), grid(JH.W, jhcols)]); } catch (e) { console.warn("[종합시장] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); JHO = null; }
const JH_BOX = JHO ? [jhx, jhz, jhx + (jhcols - 1) * jhc, jhz + (jhrows - 1) * jhc] : null; // raw
const jhIn = (x, z) => JH_BOX && x > JH_BOX[0] && x < JH_BOX[2] && z > JH_BOX[1] && z < JH_BOX[3];
const jhW = (x, z) => (jhIn(x, z) && !innerAt(x, z) ? bil(JHW, jhcols, jhrows, (x - jhx) / jhc, (z - jhz) / jhc) : 0);
const jhO = (x, z) => bil(JHO, jhcols, jhrows, (x - jhx) / jhc, (z - jhz) / jhc);
const jhY = (x, z, y, w) => y + (jhO(x, z) - y) * w;
const jhRegion = (x, z) => (jhW(x, z) <= 0.02 || innerAt(x, z) ? null : -27000 - Math.round((jhO(x, z) + 60) / 0.6));

// 남산공원: 소월로(힐튼호텔 앞~후암초 옆)·소파로·소월로3길(굴 포함) 둘레 높이
const [npx, npz, npc, npcols, nprows] = NP.o;
let NPO = null, NPW = null;
try { if (INNER.some((t) => t.name === "남산공원")) [NPO, NPW] = await Promise.all([grid(NP.O, npcols), grid(NP.W, npcols)]); } catch (e) { console.warn("[남산공원] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); NPO = null; }
const NP_BOX = NPO ? [npx, npz, npx + (npcols - 1) * npc, npz + (nprows - 1) * npc] : null; // raw
const npIn = (x, z) => NP_BOX && x > NP_BOX[0] && x < NP_BOX[2] && z > NP_BOX[1] && z < NP_BOX[3];
const npWo = (x, z) => (npIn(x, z) ? bil(NPW, npcols, nprows, (x - npx) / npc, (z - npz) / npc) : 0); // 부지 안쪽에서도 길 둘레 높이를 안다(입구 앞자락·보도 높이용)
const npW = (x, z) => (innerAt(x, z) ? 0 : npWo(x, z));
// 비중이 0인 칸의 높이는 비어 있어서 비중으로 나눠 섞는다
const npO = (x, z) => {
  const u = (x - npx) / npc, v = (z - npz) / npc, c = Math.max(0, Math.min(npcols - 2, Math.floor(u))), r = Math.max(0, Math.min(nprows - 2, Math.floor(v))), p = u - c, q = v - r, i = r * npcols + c;
  let s = 0, w = 0;
  for (const [k, f] of [[i, (1 - p) * (1 - q)], [i + 1, p * (1 - q)], [i + npcols, (1 - p) * q], [i + npcols + 1, p * q]]) { const g = f * NPW[k]; s += g * NPO[k]; w += g; }
  return w > 1e-6 ? s / w : NPO[i];
};
const npY = (x, z, y, w) => y + (npO(x, z) - y) * w;
const npRegion = (x, z) => (npW(x, z) <= 0.02 || innerAt(x, z) ? null : -38000 - Math.round((npO(x, z) + 60) / 0.6));

// 한남더힐: 독서당로(옥수동 고개~한남대로20길 아래)·독서당로29길·한남대로20길·서문 앞길 둘레 높이
const [thx, thz, thc, thcols, throws] = TH.o;
let THO = null, THW = null;
try { if (INNER.some((t) => t.name === "한남더힐")) [THO, THW] = await Promise.all([grid(TH.O, thcols), grid(TH.W, thcols)]); } catch (e) { console.warn("[한남더힐] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); THO = null; }
const TH_BOX = THO ? [thx, thz, thx + (thcols - 1) * thc, thz + (throws - 1) * thc] : null; // raw
const thIn = (x, z) => TH_BOX && x > TH_BOX[0] && x < TH_BOX[2] && z > TH_BOX[1] && z < TH_BOX[3];
const thW = (x, z) => (thIn(x, z) && !innerAt(x, z) ? bil(THW, thcols, throws, (x - thx) / thc, (z - thz) / thc) : 0);
const thWo = (x, z) => (thIn(x, z) ? bil(THW, thcols, throws, (x - thx) / thc, (z - thz) / thc) : 0); // 부지 안도 새 높이로 답한다(입구 토막)
const thO = (x, z) => bil(THO, thcols, throws, (x - thx) / thc, (z - thz) / thc);
const thY = (x, z, y, w) => y + (thO(x, z) - y) * w;
const thRegion = (x, z) => (thW(x, z) <= 0.02 || innerAt(x, z) ? null : -37000 - Math.round((thO(x, z) + 60) / 0.6));

// 국립극장: 장충단로(신라호텔 남쪽~국립극장교차로)·극장 진입로·남산공원길 둘레 높이. 신라호텔·반얀트리 둘레 땅 위에 얹는다
const [ntx, ntz, ntc, ntcols, ntrows] = NT.o;
let NTO = null, NTW = null;
try { if (INNER.some((t) => t.name === "국립극장")) [NTO, NTW] = await Promise.all([grid(NT.O, ntcols), grid(NT.W, ntcols)]); } catch (e) { console.warn("[국립극장] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); NTO = null; }
const NT_BOX = NTO ? [ntx, ntz, ntx + (ntcols - 1) * ntc, ntz + (ntrows - 1) * ntc] : null; // raw
const ntIn = (x, z) => NT_BOX && x > NT_BOX[0] && x < NT_BOX[2] && z > NT_BOX[1] && z < NT_BOX[3];
const ntW = (x, z) => (ntIn(x, z) && !innerAt(x, z) ? bil(NTW, ntcols, ntrows, (x - ntx) / ntc, (z - ntz) / ntc) : 0);
const ntO = (x, z) => bil(NTO, ntcols, ntrows, (x - ntx) / ntc, (z - ntz) / ntc);
const ntY = (x, z, y, w) => y + (ntO(x, z) - y) * w;
const ntRegion = (x, z) => (ntW(x, z) <= 0.02 || innerAt(x, z) ? null : -33000 - Math.round((ntO(x, z) + 60) / 0.6));

// 서울숲: 강변북로·성수대교 북단·뚝섬로·광나루로·왕십리로와 공원 둘레 높이. 범위를 벗어나면 원래 지형으로 돌아간다
const [sux, suz, suc, sucols, surows] = SU.o;
let SUO = null, SUW = null;
try { if (INNER.some((t) => t.name === "서울숲")) [SUO, SUW] = await Promise.all([grid(SU.O, sucols), grid(SU.W, sucols)]); } catch (e) { console.warn("[서울숲] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); SUO = null; }
const SU_BOX = SUO ? [sux, suz, sux + (sucols - 1) * suc, suz + (surows - 1) * suc] : null; // raw
const suIn = (x, z) => SU_BOX && x > SU_BOX[0] && x < SU_BOX[2] && z > SU_BOX[1] && z < SU_BOX[3];
const suWo = (x, z) => (suIn(x, z) ? bil(SUW, sucols, surows, (x - sux) / suc, (z - suz) / suc) : 0);
const suW = (x, z) => (suIn(x, z) && !innerAt(x, z) ? suWo(x, z) : 0);
const suO = (x, z) => bil(SUO, sucols, surows, (x - sux) / suc, (z - suz) / suc);
const suY = (x, z, y, w) => y + (suO(x, z) - y) * w;
const suRegion = (x, z) => (suW(x, z) <= 0.02 || innerAt(x, z) ? null : -42000 - Math.round((suO(x, z) + 60) / 0.6));

// 평창동: 새로 놓은 평창문화로와 둘레 비탈 높이. 멀어지면 원래 지형으로 돌아간다
const [pcx, pcz, pcc, pccols, pcrows] = PC.o;
let PCO = null, PCW = null;
try { if (INNER.some((t) => t.name === "평창동")) [PCO, PCW] = await Promise.all([grid(PC.O, pccols), grid(PC.W, pccols)]); } catch (e) { console.warn("[평창동] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); PCO = null; }
const PC_BOX = PCO ? [pcx, pcz, pcx + (pccols - 1) * pcc, pcz + (pcrows - 1) * pcc] : null; // raw
const pcIn = (x, z) => PC_BOX && x > PC_BOX[0] && x < PC_BOX[2] && z > PC_BOX[1] && z < PC_BOX[3];
const pcW = (x, z) => (pcIn(x, z) && !innerAt(x, z) ? bil(PCW, pccols, pcrows, (x - pcx) / pcc, (z - pcz) / pcc) : 0);
const pcWo = (x, z) => (pcIn(x, z) ? bil(PCW, pccols, pcrows, (x - pcx) / pcc, (z - pcz) / pcc) : 0); // 부지 안도 새 높이로 답한다(입구 앞자락 경사 계산용)
const pcO = (x, z) => bil(PCO, pccols, pcrows, (x - pcx) / pcc, (z - pcz) / pcc);
const pcY = (x, z, y, w) => y + (pcO(x, z) - y) * w;
const pcRegion = (x, z) => (pcW(x, z) <= 0.02 || innerAt(x, z) ? null : -36000 - Math.round((pcO(x, z) + 60) / 0.6));

// 신당KCC스위첸·하나유보라: 두 단지 사이 난계로10길 높이. 둘레의 다른 땅 위에 얹는다(단지 부지 안에서는 비중 0)
const [khx, khz, khc, khcols, khrows] = KH.o;
let KHO = null, KHW = null;
try { if (INNER.some((t) => t.name === "신당KCC유보라")) [KHO, KHW] = await Promise.all([grid(KH.O, khcols), grid(KH.W, khcols)]); } catch (e) { console.warn("[신당KCC유보라] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); KHO = null; }
const KH_BOX = KHO ? [khx, khz, khx + (khcols - 1) * khc, khz + (khrows - 1) * khc] : null; // raw
const khIn = (x, z) => KH_BOX && x > KH_BOX[0] && x < KH_BOX[2] && z > KH_BOX[1] && z < KH_BOX[3];
const khW = (x, z) => (khIn(x, z) && !innerAt(x, z) ? bil(KHW, khcols, khrows, (x - khx) / khc, (z - khz) / khc) : 0);
const khO = (x, z) => bil(KHO, khcols, khrows, (x - khx) / khc, (z - khz) / khc);
const khY = (x, z, y) => { const w = khW(x, z); return w > 0 ? y + (khO(x, z) - y) * w : y; };
const khRegion = (x, z) => (khW(x, z) <= 0.02 || innerAt(x, z) ? null : -38000 - Math.round((khO(x, z) + 60) / 0.6));

// 워커힐: 호텔 언덕·단지 길·아차산로 높이를 통째로 정한다(건물은 터 위에 하나씩 놓여서 부지 안쪽 자료가 없다). 멀어지면 원래 지형으로 돌아간다
const [wkx, wkz, wkc, wkcols, wkrows] = WK.o;
let WKO = null, WKW = null;
try { [WKO, WKW] = await Promise.all([grid(WK.O, wkcols), grid(WK.W, wkcols)]); } catch (e) { console.warn("[워커힐] 땅 데이터를 못 읽어 원래 지형을 쓴다", e); WKO = null; }
const WK_BOX = WKO ? [wkx, wkz, wkx + (wkcols - 1) * wkc, wkz + (wkrows - 1) * wkc] : null; // raw
const wkEdge = (x, z, v) => { if (v <= 0 || v >= 1) return v; const k = Math.floor((z - wkz) / wkc) * wkcols + Math.floor((x - wkx) / wkc); return Math.min(WKW[k], WKW[k + 1], WKW[k + wkcols], WKW[k + wkcols + 1]) < 0 ? 1 : v; }; // 물가(자료가 음수인 칸 옆)는 서서히 섞지 않고 바로 끊는다
const wkW = (x, z) => (WK_BOX && x > WK_BOX[0] && x < WK_BOX[2] && z > WK_BOX[1] && z < WK_BOX[3] ? wkEdge(x, z, Math.min(1, bil(WKW, wkcols, wkrows, (x - wkx) / wkc, (z - wkz) / wkc))) : 0);
const wkO = (x, z) => bil(WKO, wkcols, wkrows, (x - wkx) / wkc, (z - wkz) / wkc);
const wkRegion = (x, z) => (wkW(x, z) <= 0.02 ? null : -40000 - Math.round((wkO(x, z) + 60) / 0.9));

// 서울시립대학교: 부지 둘레 높이. 멀어지면 원래 지형으로 돌아간다
const [uox, uoz, uoc, uocols, uorows] = UO.o;
let UOO = null, UOW = null;
try { if (INNER.some((t) => t.name === "서울시립대")) [UOO, UOW] = await Promise.all([grid(UO.O, uocols), grid(UO.W, uocols)]); } catch (e) { console.warn("[서울시립대] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); UOO = null; }
const UO_BOX = UOO ? [uox, uoz, uox + (uocols - 1) * uoc, uoz + (uorows - 1) * uoc] : null; // raw
const uoIn = (x, z) => UO_BOX && x > UO_BOX[0] && x < UO_BOX[2] && z > UO_BOX[1] && z < UO_BOX[3];
const uoWo = (x, z) => (uoIn(x, z) ? bil(UOW, uocols, uorows, (x - uox) / uoc, (z - uoz) / uoc) : 0);
const uoW = (x, z) => (uoIn(x, z) && !innerAt(x, z) ? uoWo(x, z) : 0);
const uoO = (x, z) => bil(UOO, uocols, uorows, (x - uox) / uoc, (z - uoz) / uoc);
const uoY = (x, z, y, w) => y + (uoO(x, z) - y) * w;
const uoRegion = (x, z) => (uoW(x, z) <= 0.02 || innerAt(x, z) ? null : -42000 - Math.round((uoO(x, z) + 60) / 0.6));

// 잠실 롯데월드타워: 올림픽로·송파대로·잠실로 높이. 멀어지면 원래 지형으로 돌아간다
const [ltx, ltz, ltc, ltcols, ltrows] = LT.o;
let LTO = null, LTW = null;
try { if (INNER.some((t) => t.name === "롯데월드타워")) [LTO, LTW] = await Promise.all([grid(LT.O, ltcols), grid(LT.W, ltcols)]); } catch (e) { console.warn("[롯데월드타워] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); LTO = null; }
const LT_BOX = LTO ? [ltx, ltz, ltx + (ltcols - 1) * ltc, ltz + (ltrows - 1) * ltc] : null; // raw
const ltIn = (x, z) => LT_BOX && x > LT_BOX[0] && x < LT_BOX[2] && z > LT_BOX[1] && z < LT_BOX[3];
const ltW = (x, z) => (ltIn(x, z) && !innerAt(x, z) ? bil(LTW, ltcols, ltrows, (x - ltx) / ltc, (z - ltz) / ltc) : 0);
const ltWo = (x, z) => (ltIn(x, z) ? bil(LTW, ltcols, ltrows, (x - ltx) / ltc, (z - ltz) / ltc) : 0); // 부지 안도 길 높이로 답한다
const ltO = (x, z) => bil(LTO, ltcols, ltrows, (x - ltx) / ltc, (z - ltz) / ltc);
const ltY = (x, z, y, w) => y + (ltO(x, z) - y) * w;
const ltRegion = (x, z) => (ltW(x, z) <= 0.02 || innerAt(x, z) ? null : -38000 - Math.round((ltO(x, z) + 60) / 0.6));

// 강동역 앞: 천호대로·진황도로·천호대로163길·167길과 둘레 높이. 멀어지면 원래 지형으로 돌아간다
const [gnx, gnz, gnc, gncols, gnrows] = GN.o;
let GNO = null, GNW = null;
try { if (INNER.some((t) => t.name === "강동역")) [GNO, GNW] = await Promise.all([grid(GN.O, gncols), grid(GN.W, gncols)]); } catch (e) { console.warn("[강동역] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); GNO = null; }
const GN_BOX = GNO ? [gnx, gnz, gnx + (gncols - 1) * gnc, gnz + (gnrows - 1) * gnc] : null; // raw
const gnIn = (x, z) => GN_BOX && x > GN_BOX[0] && x < GN_BOX[2] && z > GN_BOX[1] && z < GN_BOX[3];
const gnW = (x, z) => (gnIn(x, z) && !innerAt(x, z) ? bil(GNW, gncols, gnrows, (x - gnx) / gnc, (z - gnz) / gnc) : 0);
const gnWo = (x, z) => (gnIn(x, z) ? bil(GNW, gncols, gnrows, (x - gnx) / gnc, (z - gnz) / gnc) : 0); // 부지 안도 길 높이로 답한다(입구 앞자락 경사 계산용)
const gnO = (x, z) => bil(GNO, gncols, gnrows, (x - gnx) / gnc, (z - gnz) / gnc);
const gnY = (x, z, y, w) => y + (gnO(x, z) - y) * w;
const gnRegion = (x, z) => (gnW(x, z) <= 0.02 || innerAt(x, z) ? null : -37000 - Math.round((gnO(x, z) + 60) / 0.6));

// 월드컵경기장: 증산로·월드컵로·농수산시장로·성산로, 강변북로와 나들목, 불광천·홍제천 둑 높이. 멀어지면 원래 지형으로 돌아간다
const [wcx, wcz, wcc, wccols, wcrows] = WC.o;
let WCO = null, WCW = null;
try { if (INNER.some((t) => t.name === "월드컵경기장")) [WCO, WCW] = await Promise.all([grid(WC.O, wccols), grid(WC.W, wccols)]); } catch (e) { console.warn("[월드컵경기장] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); WCO = null; }
const WC_BOX = WCO ? [wcx, wcz, wcx + (wccols - 1) * wcc, wcz + (wcrows - 1) * wcc] : null; // raw
const wcIn = (x, z) => WC_BOX && x > WC_BOX[0] && x < WC_BOX[2] && z > WC_BOX[1] && z < WC_BOX[3];
const wcW = (x, z) => (wcIn(x, z) && !innerAt(x, z) ? bil(WCW, wccols, wcrows, (x - wcx) / wcc, (z - wcz) / wcc) : 0);
const wcWo = (x, z) => (wcIn(x, z) ? bil(WCW, wccols, wcrows, (x - wcx) / wcc, (z - wcz) / wcc) : 0);
const wcO = (x, z) => bil(WCO, wccols, wcrows, (x - wcx) / wcc, (z - wcz) / wcc);
const wcY = (x, z, y, w) => y + (wcO(x, z) - y) * w;
const wcRegion = (x, z) => (wcW(x, z) <= 0.02 || innerAt(x, z) ? null : -57000 - Math.round((wcO(x, z) + 60) / 0.6));

// 어린이대공원: 새로 놓은 큰길과 부지 바로 바깥 높이. 멀어지면 원래 지형으로 돌아간다
const [gpx, gpz, gpc, gpcols, gprows] = GP.o;
let GPO = null, GPW = null;
try { if (INNER.some((t) => t.name === "어린이대공원")) [GPO, GPW] = await Promise.all([grid(GP.O, gpcols), grid(GP.W, gpcols)]); } catch (e) { console.warn("[어린이대공원] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); GPO = null; }
const GP_BOX = GPO ? [gpx, gpz, gpx + (gpcols - 1) * gpc, gpz + (gprows - 1) * gpc] : null; // raw
const gpIn = (x, z) => GP_BOX && x > GP_BOX[0] && x < GP_BOX[2] && z > GP_BOX[1] && z < GP_BOX[3];
const gpW = (x, z) => (gpIn(x, z) && !innerAt(x, z) ? bil(GPW, gpcols, gprows, (x - gpx) / gpc, (z - gpz) / gpc) : 0);
const gpWo = (x, z) => (gpIn(x, z) ? bil(GPW, gpcols, gprows, (x - gpx) / gpc, (z - gpz) / gpc) : 0);
const gpO = (x, z) => bil(GPO, gpcols, gprows, (x - gpx) / gpc, (z - gpz) / gpc);
const gpY = (x, z, y, w) => y + (gpO(x, z) - y) * w;
const gpRegion = (x, z) => (gpW(x, z) <= 0.02 || innerAt(x, z) ? null : -46000 - Math.round((gpO(x, z) + 60) / 0.6));

// 옥수동: 새로 놓은 독서당로·한림말길·한림말3길 높이. 길에서 멀어지면 원래 지형으로 돌아간다
const [okx, okz, okc, okcols, okrows] = OK.o;
let OKO = null, OKW = null;
try { if (INNER.some((t) => t.name === "옥수동")) [OKO, OKW] = await Promise.all([grid(OK.O, okcols), grid(OK.W, okcols)]); } catch (e) { console.warn("[옥수동] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); OKO = null; }
const OK_BOX = OKO ? [okx, okz, okx + (okcols - 1) * okc, okz + (okrows - 1) * okc] : null; // raw
const okIn = (x, z) => OK_BOX && x > OK_BOX[0] && x < OK_BOX[2] && z > OK_BOX[1] && z < OK_BOX[3];
const okWo = (x, z) => (okIn(x, z) ? bil(OKW, okcols, okrows, (x - okx) / okc, (z - okz) / okc) : 0); // 부지 안도 길 높이로 답한다(입구 앞자락 경사 계산용)
const okW = (x, z) => (okIn(x, z) && !innerAt(x, z) ? okWo(x, z) : 0);
const okO = (x, z) => bil(OKO, okcols, okrows, (x - okx) / okc, (z - okz) / okc);
const okY = (x, z, y, w) => y + (okO(x, z) - y) * w;
const okBase = (x, z, base) => { const b = base + shiftY(x, z), t = thWo(x, z); return t > 0 ? thY(x, z, b, t) : b; }; // 독서당로 남쪽은 한남더힐 땅 위에 얹는다
const okRegion = (x, z) => (okW(x, z) <= 0.02 || innerAt(x, z) ? null : -39000 - Math.round((okO(x, z) + 60) / 0.6));

// DDP: 둘레 길 높이. 수치표고에 남은 옛 공사 구덩이(을지로 쪽 약 4m)를 메운다
const [dpx, dpz, dpc, dpcols, dprows] = DP.o;
let DPO = null, DPW = null;
try { if (INNER.some((t) => t.name === "DDP")) [DPO, DPW] = await Promise.all([grid(DP.O, dpcols), grid(DP.W, dpcols)]); } catch (e) { console.warn("[DDP] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); DPO = null; }
const DP_BOX = DPO ? [dpx, dpz, dpx + (dpcols - 1) * dpc, dpz + (dprows - 1) * dpc] : null; // raw
const dpIn = (x, z) => DP_BOX && x > DP_BOX[0] && x < DP_BOX[2] && z > DP_BOX[1] && z < DP_BOX[3];
const dpW = (x, z) => (dpIn(x, z) && !innerAt(x, z) ? bil(DPW, dpcols, dprows, (x - dpx) / dpc, (z - dpz) / dpc) : 0);
const dpWo = (x, z) => (dpIn(x, z) ? bil(DPW, dpcols, dprows, (x - dpx) / dpc, (z - dpz) / dpc) : 0); // 보도 바깥 끝이 옆 부지(동대문 패션타운)에 걸쳐도 길 높이를 그대로 따른다
const dpO = (x, z) => bil(DPO, dpcols, dprows, (x - dpx) / dpc, (z - dpz) / dpc);
const dpY = (x, z, y, w) => y + (dpO(x, z) - y) * w;
const dpRegion = (x, z) => (dpW(x, z) <= 0.02 || innerAt(x, z) ? null : -26000 - Math.round((dpO(x, z) + 60) / 0.6));

// 신당푸르지오: 청구로·다산로36길 북쪽·동화어린이공원 앞길 둘레 높이. 신당현대 둘레 땅 위에 얹는다(다른 단지 부지 안에서는 비중 0)
const [pux, puz, puc, pucols, purows] = PU.o;
let PUO = null, PUW = null;
try { if (INNER.some((t) => t.name === "신당푸르지오")) [PUO, PUW] = await Promise.all([grid(PU.O, pucols), grid(PU.W, pucols)]); } catch (e) { console.warn("[신당푸르지오] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); PUO = null; }
const PU_BOX = PUO ? [pux, puz, pux + (pucols - 1) * puc, puz + (purows - 1) * puc] : null; // raw
const puIn = (x, z) => PU_BOX && x > PU_BOX[0] && x < PU_BOX[2] && z > PU_BOX[1] && z < PU_BOX[3];
const puW = (x, z) => (puIn(x, z) && !innerAt(x, z) ? bil(PUW, pucols, purows, (x - pux) / puc, (z - puz) / puc) : 0);
const puO = (x, z) => bil(PUO, pucols, purows, (x - pux) / puc, (z - puz) / puc);
const puY = (x, z, y, w) => y + (puO(x, z) - y) * w;
const puRegion = (x, z) => (puW(x, z) <= 0.02 || innerAt(x, z) ? null : -25000 - Math.round((puO(x, z) + 60) / 0.6));

// 무학중·무학여고: 고산자로·행당로 서쪽·행당로8길·행당로17길·골목 둘레 높이. 다른 땅 위에 마지막으로 얹는다(다른 단지 부지 안에서는 비중 0)
const [mhx, mhz, mhc, mhcols, mhrows] = MH.o;
let MHO = null, MHW = null;
try { if (INNER.some((t) => t.name === "무학")) [MHO, MHW] = await Promise.all([grid(MH.O, mhcols), grid(MH.W, mhcols)]); } catch (e) { console.warn("[무학] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); MHO = null; }
const MH_BOX = MHO ? [mhx, mhz, mhx + (mhcols - 1) * mhc, mhz + (mhrows - 1) * mhc] : null; // raw
const mhIn = (x, z) => MH_BOX && x > MH_BOX[0] && x < MH_BOX[2] && z > MH_BOX[1] && z < MH_BOX[3];
const mhW = (x, z) => (mhIn(x, z) && !innerAt(x, z) ? bil(MHW, mhcols, mhrows, (x - mhx) / mhc, (z - mhz) / mhc) : 0);
const mhWo = (x, z) => (mhIn(x, z) && (innerAt(x, z)?.name ?? "무학") === "무학" ? bil(MHW, mhcols, mhrows, (x - mhx) / mhc, (z - mhz) / mhc) : 0); // 바깥 길·보도가 따라갈 높이: 이 부지 안쪽 가장자리까지 길 높이를 쓴다
const mhO = (x, z) => bil(MHO, mhcols, mhrows, (x - mhx) / mhc, (z - mhz) / mhc);
const mhY = (x, z, y, w) => y + (mhO(x, z) - y) * w;
const mhRegion = (x, z) => (mhW(x, z) <= 0.02 || innerAt(x, z) ? null : -24000 - Math.round((mhO(x, z) + 60) / 0.3));

// 금북초 블록(place_금북초블록.glb): 둘레 안쪽 땅을 통째로 정한다(둘레 밖은 원래 지형 그대로)
const [bx, bz, bc, bcols, brows] = B.o;
let BG = null, BF = null;
try { [BG, BF] = await Promise.all([grid(B.G, bcols), grid(B.F, bcols)]); } catch (e) { console.warn("[금북초 블록] 땅 데이터를 못 읽어 원래 지형을 쓴다", e); BG = null; }
// 금호초·열린금호교육문화관 블록(place_금호초열린금호.glb): 둘레 안쪽은 금북초 블록과 같은 방식(G 땅 메시, F 걷는 바닥), 바깥 금호산길·금호산12길 둘레는 자이블록과 같은 방식(높이 O, 비중 W)
const [hx, hz, hc, hcols, hrows] = GH.o, [hox, hoz, hoc, hocols, horows] = GH.p;
let HG = null, HF = null, HO = null, HW = null;
try { [HG, HF, HO, HW] = await Promise.all([grid(GH.G, hcols), grid(GH.F, hcols), grid(GH.O, hocols), grid(GH.W, hocols)]); } catch (e) { console.warn("[금호초 블록] 땅 데이터를 못 읽어 원래 지형을 쓴다", e); HG = null; }
const GH_BOX = HG ? [Math.min(...GH.edge.map((p) => p[0])), Math.min(...GH.edge.map((p) => p[1])), Math.max(...GH.edge.map((p) => p[0])), Math.max(...GH.edge.map((p) => p[1]))] : null;
const GHO_BOX = HG ? [hox, hoz, hox + (hocols - 1) * hoc, hoz + (horows - 1) * hoc] : null; // raw
function inGeumho(x, z) {
  if (!GH_BOX || x < GH_BOX[0] || x > GH_BOX[2] || z < GH_BOX[1] || z > GH_BOX[3]) return false;
  let c = false; const P = GH.edge;
  for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > z) !== (P[j][1] > z) && x < ((P[j][0] - P[i][0]) * (z - P[i][1])) / (P[j][1] - P[i][1]) + P[i][0]) c = !c;
  return c;
}
const ghAt = (F, x, z) => bil(F, hcols, hrows, (x - hx) / hc, (z - hz) / hc);
const ghW = (x, z) => (GHO_BOX && x > GHO_BOX[0] && x < GHO_BOX[2] && z > GHO_BOX[1] && z < GHO_BOX[3] ? bil(HW, hocols, horows, (x - hox) / hoc, (z - hoz) / hoc) : 0);
const ghO = (x, z) => bil(HO, hocols, horows, (x - hox) / hoc, (z - hoz) / hoc);
const ghY = (x, z, base, w) => base + (ghO(x, z) - base) * w;
function geumhoRegion(x, z) {
  if (inGeumho(x, z)) {
    for (const [dx, dz] of [[2, 0], [-2, 0], [0, 2], [0, -2]]) if (!inGeumho(x + dx, z + dz)) return -7;
    return -13000 - Math.round((ghAt(HG, x, z) + 30) / 0.7);
  }
  return ghW(x, z) > 0.02 ? -14000 - Math.round((ghO(x, z) + 60) / 0.6) : null;
}
const GB_BOX = BG ? [Math.min(...B.edge.map((p) => p[0])), Math.min(...B.edge.map((p) => p[1])), Math.max(...B.edge.map((p) => p[0])), Math.max(...B.edge.map((p) => p[1]))] : null;
export function geumbukInside(x, z) {
  if (!GB_BOX || x < GB_BOX[0] || x > GB_BOX[2] || z < GB_BOX[1] || z > GB_BOX[3]) return false;
  let c = false; const P = B.edge;
  for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > z) !== (P[j][1] > z) && x < ((P[j][0] - P[i][0]) * (z - P[i][1])) / (P[j][1] - P[i][1]) + P[i][0]) c = !c;
  return c;
}
const gbAt = (F, x, z) => bil(F, bcols, brows, (x - bx) / bc, (z - bz) / bc);
// 땅 메시를 얼마나 잘게 나눌지 정하는 영역 번호: 둘레 근처는 옹벽처럼(-6), 안쪽은 높이 0.7m마다 다른 번호
// 벽산~금호사거리를 기준 지도 자리로 옮길 때 기본 지형도 단지·도로 둘레에서 같이 옮긴다 — 길과 단지 바닥 사이에 턱이 생기지 않게
const [gsx, gsz, gsc, gscols, gsrows] = GS.o;
let GSD = null;
try { GSD = await grid(GS.D, gscols); } catch (e) { console.warn("[금호동] 지형 보정 자료를 못 읽었다", e); }
const GS_BOX = GSD ? [gsx, gsz, gsx + (gscols - 1) * gsc, gsz + (gsrows - 1) * gsc] : null; // raw
const gsY = (x, z) => (GS_BOX && x > GS_BOX[0] && x < GS_BOX[2] && z > GS_BOX[1] && z < GS_BOX[3] ? bil(GSD, gscols, gsrows, (x - gsx) / gsc, (z - gsz) / gsc) : 0);
const [dtx, dtz, dtc, dtcols, dtrows] = DT.o;
let DTD = null;
try { DTD = await grid(DT.D, dtcols); } catch (e) { console.warn("[도심] 지형 보정 자료를 못 읽었다", e); }
const DT_BOX = DTD ? [dtx, dtz, dtx + (dtcols - 1) * dtc, dtz + (dtrows - 1) * dtc] : null; // raw
const dtY = (x, z) => (DT_BOX && x > DT_BOX[0] && x < DT_BOX[2] && z > DT_BOX[1] && z < DT_BOX[3] ? bil(DTD, dtcols, dtrows, (x - dtx) / dtc, (z - dtz) / dtc) : 0);
const shiftY = (x, z) => gsY(x, z) + dtY(x, z);
const shiftRegion = (x, z) => { const d = gsY(x, z); return d ? -99000 - Math.round(d / 0.6) : null; };
// 도심 보정이 실제로 있는 칸(raw 네모들): 땅 메시를 여기서 20 raw 간격으로 나눠 보정한 높이를 입힌다. 높이가 완만해서 단지 둘레처럼 잘게 나눌 필요는 없다
export const SHIFT_TILES = (() => {
  const out = [], T = 24, hit = (i, j) => { for (let r = j; r <= Math.min(dtrows - 1, j + T); r++) for (let c = i; c <= Math.min(dtcols - 1, i + T); c++) if (Math.abs(DTD[r * dtcols + c]) > 0.12) return true; return false; };
  if (DTD) for (let j = 0; j < dtrows - 1; j += T) for (let i = 0, s = -1; i < dtcols + T; i += T) { const h = i < dtcols - 1 && hit(i, j); if (h && s < 0) s = i; if (!h && s >= 0) { out.push([dtx + s * dtc, dtz + j * dtc, dtx + Math.min(i, dtcols - 1) * dtc, dtz + Math.min(j + T, dtrows - 1) * dtc]); s = -1; } }
  return out;
})();
export function geumbukRegion(x, z) {
  if (farFromTowns(x, z)) return null;
  if (!geumbukInside(x, z)) return okRegion(x, z) ?? thRegion(x, z) ?? gpRegion(x, z) ?? npRegion(x, z) ?? ebRegion(x, z) ?? suRegion(x, z) ?? wcRegion(x, z) ?? gnRegion(x, z) ?? ltRegion(x, z) ?? uoRegion(x, z) ?? wkRegion(x, z) ?? e4Region(x, z) ?? khRegion(x, z) ?? pcRegion(x, z) ?? oeRegion(x, z) ?? ntRegion(x, z) ?? hsRegion(x, z) ?? mhRegion(x, z) ?? vzRegion(x, z) ?? sfRegion(x, z) ?? srRegion(x, z) ?? sgRegion(x, z) ?? epRegion(x, z) ?? puRegion(x, z) ?? dpRegion(x, z) ?? jhRegion(x, z) ?? ndRegion(x, z) ?? geumhoRegion(x, z) ?? wxRegion(x, z) ?? banyanRegion(x, z) ?? hyattRegion(x, z) ?? shillaRegion(x, z) ?? xiRegion(x, z) ?? byRegion(x, z) ?? xpRegion(x, z) ?? hrRegion(x, z) ?? sdRegion(x, z) ?? tsRegion(x, z) ?? pnRegion(x, z) ?? shiftRegion(x, z);
  for (const [dx, dz] of [[2, 0], [-2, 0], [0, 2], [0, -2]]) if (!geumbukInside(x + dx, z + dz)) return -6;
  return -100 - Math.round((gbAt(BG, x, z) + 30) / 0.7);
}

function bil(F, cols, rows, u, v) {
  const c = Math.max(0, Math.min(cols - 2, Math.floor(u))), r = Math.max(0, Math.min(rows - 2, Math.floor(v)));
  const p = Math.max(0, Math.min(1, u - c)), q = Math.max(0, Math.min(1, v - r)), i = r * cols + c;
  return (F[i] * (1 - p) + F[i + 1] * p) * (1 - q) + (F[i + cols] * (1 - p) + F[i + cols + 1] * p) * q;
}
const HJ_BOX = O ? [ox, oz, ox + (ocols - 1) * oc, oz + (orows - 1) * oc] : null; // raw
export const TOWN_BOXES = [HJ_BOX, ...INNER.map((t) => t.box), GB_BOX, NAMSAN_BOX, BANYAN_BOX, HYATT_BOX, SHILLA_BOX, XI_BOX, GHO_BOX, BY_BOX, XP_BOX, HR_BOX, TS_BOX, TS2_BOX, CT_BOX, CE_BOX, HV_BOX, SD_BOX, PN_BOX, WX_BOX, HS_BOX, ND_BOX, MH_BOX, PU_BOX, DP_BOX, JH_BOX, EP_BOX, SG_BOX, SR_BOX, VZ_BOX, NT_BOX, SF_BOX, PC_BOX, GS_BOX, KH_BOX, E4_BOX, WK_BOX, GN_BOX, LT_BOX, UO_BOX, ...(WC_BOX ? WC.tiles : []), SU_BOX, OE_BOX, EB_BOX, NP_BOX, GP_BOX, TH_BOX, OK_BOX].filter(Boolean); // 단지별 네모(raw)
// 어느 단지 네모에도 안 드는 자리는 원래 땅 그대로다
const TOWN_CELL = 200, townCells = new Set();
[...TOWN_BOXES, DT_BOX, WC_BOX].filter(Boolean).forEach((b) => {
  for (let i = Math.floor(b[0] / TOWN_CELL); i <= Math.floor(b[2] / TOWN_CELL); i++)
    for (let j = Math.floor(b[1] / TOWN_CELL); j <= Math.floor(b[3] / TOWN_CELL); j++) townCells.add(i * 65536 + j);
});
const farFromTowns = (x, z) => !townCells.has(Math.floor(x / TOWN_CELL) * 65536 + Math.floor(z / TOWN_CELL));
// 단지마다 [이름, 땅 자료, 네모들(raw)] — 다듬은 땅을 저장할 때 그 자리에 걸친 단지 자료만 열쇠에 담는다(다른 단지를 고쳐도 다시 계산하지 않게)
export const townParts = () => {
  const g = (o, [x, z, k] = [0, 0, 1]) => o && [x + k * o[0], z + k * o[1], x + k * (o[0] + (o[3] - 1) * o[2]), z + k * (o[1] + (o[4] - 1) * o[2])];
  return [["행당한진", D], ["워커힐", WK], ["금북초", B], ["금호초", GH], ["금호동 보정", GS], ["도심 보정", DT], ...INNER_DATA].map(([name, E]) => [name, E, [g(E.o), g(E.p), g(E.i, E.fit), g(E.m, E.fit)].filter(Boolean)]);
};
export const HANJIN_EDGE = D.edge.map(([t, s]) => [fx + fk * t, fz + fk * s]); // 단지 둘레(raw)
const bitAt = (B, x, z) => {
  if (!O) return false;
  const c = Math.round(((x - fx) / fk - mt) / mc), r = Math.round(((z - fz) / fk - ms) / mc);
  if (c < 0 || r < 0 || c >= mcols || r >= mrows) return false;
  const k = r * mcols + c;
  return ((B[k >> 3] >> (7 - (k & 7))) & 1) === 1;
};
export const hanjinInside = (x, z) => bitAt(M, x, z) || !!innerAt(x, z) || geumbukInside(x, z) || inGeumho(x, z);   // 땅을 단지 바닥 밑으로 내리는 자리(옹벽 안쪽)
// 산 밑으로 도로(금호터널)가 지나가는 부지: 여기를 지나는 차는 산 위가 아니라 산을 얹기 전 땅 높이로 달린다
export const underHill = (x, z) => INNER.some((t) => t.name === "응봉근린공원" && t.outline(x, z));
export const hanjinOutline = (x, z) => bitAt(FULL, x, z) || !!outlineAt(x, z) || geumbukInside(x, z) || inGeumho(x, z); // 단지 GLB 둘레 전체
// 바깥길 보도가 단지 둘레선에 닿는 자리: p→q(raw) 선분이 처음 둘레선과 만나는 비율(0~1), 안 만나면 null
const EDGES = [HJ_BOX && HANJIN_EDGE, ...INNER.flatMap((t) => [t.edge, ...t.rings]), GB_BOX && B.edge, GH_BOX && GH.edge].filter(Boolean);
const EDGE_BOX = EDGES.map((P) => P.reduce((b, q) => [Math.min(b[0], q[0]), Math.min(b[1], q[1]), Math.max(b[2], q[0]), Math.max(b[3], q[1])], [Infinity, Infinity, -Infinity, -Infinity]));
export function townEdgeHit(px, pz, qx, qz) {
  const x0 = Math.min(px, qx), x1 = Math.max(px, qx), z0 = Math.min(pz, qz), z1 = Math.max(pz, qz), dx = qx - px, dz = qz - pz;
  let best = null;
  for (let e = 0; e < EDGES.length; e++) {
    const P = EDGES[e], B = EDGE_BOX[e];
    if (x1 < B[0] || x0 > B[2] || z1 < B[1] || z0 > B[3]) continue;
    for (let i = 0, n = P.length; i < n; i++) {
    const a = P[i], b = P[(i + 1) % n];
    if ((a[0] < x0 && b[0] < x0) || (a[0] > x1 && b[0] > x1) || (a[1] < z0 && b[1] < z0) || (a[1] > z1 && b[1] > z1)) continue;
    const ex = b[0] - a[0], ez = b[1] - a[1], d = dx * ez - dz * ex;
    if (Math.abs(d) < 1e-9) continue;
    const t = ((a[0] - px) * ez - (a[1] - pz) * ex) / d, u = ((a[0] - px) * dz - (a[1] - pz) * dx) / d;
    if (t >= 0 && t <= 1 && u >= 0 && u <= 1 && (best === null || t < best)) best = t;
    }
  }
  return best;
}
const inBox = (x, z) => O && x >= HJ_BOX[0] && x <= HJ_BOX[2] && z >= HJ_BOX[1] && z <= HJ_BOX[3];
export function hanjinWeight(x, z) {
  if (farFromTowns(x, z)) return 0;
  const wk = wkW(x, z);
  if (wk > 0) return wk;
  if (innerAt(x, z) || geumbukInside(x, z) || inGeumho(x, z) || inNamsan(x, z) || banyanInside(x, z) || hyattInside(x, z) || inShilla(x, z)) return 1;
  const xw = Math.max(okW(x, z), thW(x, z), gpW(x, z), npW(x, z), oeW(x, z), suW(x, z), wcW(x, z), gnW(x, z), ltW(x, z), uoW(x, z), e4W(x, z), khW(x, z), pcW(x, z), ntW(x, z), xiW(x, z), ghW(x, z), byW(x, z), xpW(x, z), hrW(x, z), tsW(x, z), sdW(x, z), pnW(x, z), wxW(x, z), hsW(x, z), ndW(x, z), mhW(x, z), puW(x, z), dpW(x, z), jhW(x, z), vzW(x, z), sfW(x, z), ebW(x, z), srW(x, z), sgW(x, z), epW(x, z));
  if (xw > 0) return xw;
  if (!inBox(x, z)) return gsY(x, z) ? 0.02 : 0;
  return hanjinInside(x, z) ? 1 : bil(WT, ocols, orows, (x - ox) / oc, (z - oz) / oc);
}
export function hanjinOuterY(x, z, base) {
  if (farFromTowns(x, z)) return base;
  const ok = okWo(x, z);
  if (ok > 0) return okY(x, z, okBase(x, z, base), ok);
  const np = npWo(x, z);
  if (np > 0) return npY(x, z, outerBaseY(x, z, base + dtY(x, z)), np);
  const y = hanjinOuterY9(x, z, base), eb = ebW(x, z); // 응봉동은 맨 위에 얹는다
  return eb > 0 ? ebY(x, z, y, eb) : y;
}
function hanjinOuterY9(x, z, base) { { const su = suWo(x, z); if (su > 0) return suY(x, z, base, su); } const y = hanjinOuterY1(x, z, base), w = e4W(x, z); return w > 0 ? y + (e4O(x, z) - y) * w : y; }
function hanjinOuterY1(x, z, base) {
  const th = thWo(x, z);
  if (th > 0) return thY(x, z, outerBaseY(x, z, base + shiftY(x, z)), th);
  const gp = gpWo(x, z);
  if (gp > 0) return gpY(x, z, base, gp);
  const uo = uoWo(x, z);
  if (uo > 0) return uoY(x, z, base, uo);
  const lt = ltWo(x, z);
  if (lt > 0) return ltY(x, z, base, lt);
  const gn = gnWo(x, z);
  if (gn > 0) return gnY(x, z, base, gn);
  const wk = wkW(x, z);
  if (wk > 0) return base + (wkO(x, z) - base) * wk;
  base += shiftY(x, z);
  const wc = wcWo(x, z);
  if (wc > 0) return wcY(x, z, base, wc);
  const oe = oeWo(x, z);
  if (oe > 0) return oeY(x, z, base, oe);
  const pc = pcWo(x, z);
  if (pc > 0) return pcY(x, z, base, pc);
  const nt = ntW(x, z);
  if (nt > 0) return ntY(x, z, outerBaseY(x, z, base), nt);
  const y = khY(x, z, hanjinOuterY0(x, z, base)), hs = hsW(x, z);
  return hs > 0 ? hsY(x, z, y, hs) : y;
}
function hanjinOuterY0(x, z, base) {
  const mh = mhWo(x, z);
  if (mh > 0) return mhY(x, z, outerBaseY(x, z, base), mh);
  const vz = vzW(x, z);
  if (vz > 0) return vzY(x, z, outerBaseY(x, z, base), vz);
  const sf = sfW(x, z);
  if (sf > 0) return sfY(x, z, outerBaseY(x, z, base), sf);
  const sr = srW(x, z);
  if (sr > 0) return srY(x, z, outerBaseY(x, z, base), sr);
  const sg = sgW(x, z);
  if (sg > 0) return sgY(x, z, outerBaseY(x, z, base), sg);
  const ep = epW(x, z);
  if (ep > 0) return epY(x, z, outerBaseY(x, z, base), ep);
  const jh = jhW(x, z);
  if (jh > 0) return jhY(x, z, outerBaseY(x, z, base), jh);
  const dp = dpWo(x, z);
  if (dp > 0) return dpY(x, z, outerBaseY(x, z, base), dp);
  const pu = puW(x, z);
  if (pu > 0) return puY(x, z, outerBaseY(x, z, base), pu);
  const nd = ndW(x, z);
  if (nd > 0) return ndY(x, z, outerBaseY(x, z, base), nd);
  const w = wxW(x, z);
  return w > 0 ? wxY(x, z, outerBaseY(x, z, base), w) : outerBaseY(x, z, base);
}
function outerBaseY(x, z, base) {
  if (geumbukInside(x, z)) return gbAt(BF, x, z);
  if (inGeumho(x, z)) return ghAt(HF, x, z);
  const hw = ghW(x, z);
  if (hw > 0) return ghY(x, z, base, hw);
  if (inNamsan(x, z)) return namsanY(x, z, base);
  if (inShilla(x, z)) return shillaY(x, z);
  const by = banyanGroundY(x, z) ?? hyattGroundY(x, z);
  if (by !== null) return by;
  const xw = xiW(x, z);
  if (xw > 0) return xiY(x, z, base, xw);
  const bw = byW(x, z);
  if (bw > 0) return byY(x, z, hjOuter(x, z, base), bw);
  const pw = xpW(x, z);
  if (pw > 0) return xpY(x, z, base, pw);
  const rw = hrW(x, z);
  if (rw > 0) return hrY(x, z, base, rw);
  const sw = sdW(x, z);
  if (sw > 0) return sdY(x, z, base, sw);
  const tw = tsW(x, z);
  const nw = pnW(x, z);
  if (tw > 0) return tsY(x, z, nw > 0 ? pnY(x, z, hjOuter(x, z, base), nw) : base, tw); // 겹치는 가장자리(하이베르·풍림)가 턱 없이 이어지게
  if (nw > 0) return pnY(x, z, hjOuter(x, z, base), nw);
  if (!inBox(x, z)) return base;
  const u = (x - ox) / oc, v = (z - oz) / oc, w = bil(WT, ocols, orows, u, v);
  return w > 0 ? base + (bil(O, ocols, orows, u, v) - base) * w : base;
}
// 단지 바닥(걷고 차가 달리는 면) 높이 raw — 단지 둘레선 안이 아니면 null.
// TOWN_LIFT: 단지 GLB를 바깥 보도 윗면과 맞추려고 올려 놓은 만큼(map_data.js의 두 단지 y에 이미 들어 있다)
export const TOWN_LIFT = 0.45;
export function townFloorY(x, z) {
  const t = outlineAt(x, z);
  if (t) return t.floor(x, z) + TOWN_LIFT;
  if (inBox(x, z) && bitAt(FULL, x, z)) return bil(J, icols, irows, ((x - fx) / fk - it) / ic, ((z - fz) / fk - is) / ic) + TOWN_LIFT;
  return null;
}
export function hanjinGroundY(x, z, base) {
  if (farFromTowns(x, z)) return base;
  const ok = okW(x, z);
  if (ok > 0) return okY(x, z, okBase(x, z, base), ok) - (outlineAt(x, z) ? 0.1 : 0);
  const np = npW(x, z);
  if (np > 0) return npY(x, z, groundBaseY(x, z, base), np) - (outlineAt(x, z) ? 0.1 : 0);
  const y = hanjinGroundY9(x, z, base), eb = ebW(x, z); // 응봉동은 맨 위에 얹는다
  return eb > 0 ? ebY(x, z, y, eb) - (outlineAt(x, z) ? 0.1 : 0) : y;
}
function hanjinGroundY9(x, z, base) { { const su = suW(x, z); if (su > 0) return suY(x, z, base, su) - (outlineAt(x, z) ? 0.1 : 0); } const y = hanjinGroundY1(x, z, base), w = e4W(x, z); return w > 0 ? y + (e4O(x, z) - y) * w - (outlineAt(x, z) ? 0.1 : 0) : y; }
function hanjinGroundY1(x, z, base) {
  const th = thW(x, z);
  if (th > 0) return thY(x, z, groundBaseY(x, z, base + shiftY(x, z)), th) - (outlineAt(x, z) ? 0.1 : 0);
  const gp = gpW(x, z);
  if (gp > 0) return gpY(x, z, base, gp) - (outlineAt(x, z) ? 0.1 : 0);
  const uo = uoW(x, z);
  if (uo > 0) return uoY(x, z, base, uo) - (outlineAt(x, z) ? 0.1 : 0);
  const lt = ltW(x, z);
  if (lt > 0) return ltY(x, z, base, lt) - (outlineAt(x, z) ? 0.1 : 0);
  const gn = gnW(x, z);
  if (gn > 0) return gnY(x, z, base, gn) - (outlineAt(x, z) ? 0.1 : 0);
  const wk = wkW(x, z);
  if (wk > 0) return base + (wkO(x, z) - base) * wk;
  base += shiftY(x, z);
  const wc = wcW(x, z);
  if (wc > 0) return wcY(x, z, base, wc) - (outlineAt(x, z) ? 0.1 : 0);
  const oe = oeW(x, z);
  if (oe > 0) return oeY(x, z, groundBaseY(x, z, base), oe) - (outlineAt(x, z) ? 0.1 : 0);
  const pc = pcW(x, z);
  if (pc > 0) return pcY(x, z, base, pc) - (outlineAt(x, z) ? 0.1 : 0);
  const nt = ntW(x, z);
  if (nt > 0) return ntY(x, z, groundBaseY(x, z, base), nt) - (outlineAt(x, z) ? 0.1 : 0);
  const y = khY(x, z, hanjinGroundY0(x, z, base)) - (khW(x, z) > 0 && outlineAt(x, z) ? 0.1 : 0), hs = hsW(x, z);
  return hs > 0 ? hsY(x, z, y, hs) - (outlineAt(x, z) ? 0.1 : 0) : y;
}
function hanjinGroundY0(x, z, base) {
  const mh = mhW(x, z);
  if (mh > 0) return mhY(x, z, groundBaseY(x, z, base), mh) - (outlineAt(x, z) ? 0.45 : 0); // 부지 가장자리(GLB 바닥이 덮는 자리)는 넉넉히 낮춰 보도 뒤로 흙이 비치지 않게
  const vz = vzW(x, z);
  if (vz > 0) return vzY(x, z, groundBaseY(x, z, base), vz) - (outlineAt(x, z) ? 0.1 : 0);
  const sf = sfW(x, z);
  if (sf > 0) return sfY(x, z, groundBaseY(x, z, base), sf) - (outlineAt(x, z) ? 0.1 : 0);
  const sr = srW(x, z);
  if (sr > 0) return srY(x, z, groundBaseY(x, z, base), sr) - (outlineAt(x, z) ? 0.1 : 0);
  const sg = sgW(x, z);
  if (sg > 0) return sgY(x, z, groundBaseY(x, z, base), sg) - (outlineAt(x, z) ? 0.1 : 0);
  const ep = epW(x, z);
  if (ep > 0) return epY(x, z, groundBaseY(x, z, base), ep) - (outlineAt(x, z) ? 0.1 : 0);
  const jh = jhW(x, z);
  if (jh > 0) return jhY(x, z, groundBaseY(x, z, base), jh) - (outlineAt(x, z) ? 0.1 : 0);
  const dp = dpW(x, z);
  if (dp > 0) return dpY(x, z, groundBaseY(x, z, base), dp) - (outlineAt(x, z) ? 0.1 : 0);
  const pu = puW(x, z);
  if (pu > 0) return puY(x, z, groundBaseY(x, z, base), pu) - (outlineAt(x, z) ? 0.1 : 0);
  const nd = ndW(x, z);
  if (nd > 0) return ndY(x, z, groundBaseY(x, z, base), nd) - (outlineAt(x, z) ? 0.1 : 0);
  const w = wxW(x, z);
  return w > 0 ? wxY(x, z, groundBaseY(x, z, base), w) - (outlineAt(x, z) ? 0.1 : 0) : groundBaseY(x, z, base);
}
function groundBaseY(x, z, base) {
  if (geumbukInside(x, z)) return gbAt(BG, x, z);
  if (inGeumho(x, z)) return ghAt(HG, x, z);
  const hw = ghW(x, z);
  if (hw > 0) return ghY(x, z, base, hw);
  const by = banyanGroundY(x, z) ?? hyattGroundY(x, z);
  if (by !== null) return by;
  const t = innerAt(x, z);
  if (t) return t.low(x, z);
  if (inShilla(x, z)) return shillaY(x, z);
  if (inNamsan(x, z)) return namsanY(x, z, base) - (outlineAt(x, z) ? 0.1 : 0);
  const xw = xiW(x, z);
  if (xw > 0) return xiY(x, z, base, xw);
  const bw = byW(x, z);
  if (bw > 0) return byY(x, z, hjOuter(x, z, base), bw);
  const pw = xpW(x, z);
  if (pw > 0) return xpY(x, z, base, pw);
  const rw = hrW(x, z);
  if (rw > 0) return hrY(x, z, base, rw);
  const sw = sdW(x, z);
  if (sw > 0) return sdY(x, z, base, sw);
  const tw = tsW(x, z);
  const nw = pnW(x, z);
  if (tw > 0) return tsY(x, z, nw > 0 ? pnY(x, z, hjOuter(x, z, base), nw) : base, tw); // 겹치는 가장자리(하이베르·풍림)가 턱 없이 이어지게
  if (nw > 0) return pnY(x, z, hjOuter(x, z, base), nw);
  if (!inBox(x, z)) return base;
  if (hanjinInside(x, z)) return bil(I, icols, irows, ((x - fx) / fk - it) / ic, ((z - fz) / fk - is) / ic);
  // 단지 둘레선 안쪽인데 땅을 내리지 않은 좁은 띠(보도 가장자리): 땅이 단지 보도 위로 비치지 않게 조금만 낮춘다
  const y = hanjinOuterY(x, z, base);
  return bitAt(FULL, x, z) ? y - 0.1 : y;
}
