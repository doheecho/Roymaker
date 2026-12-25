// TERRAIN_SHAPES에 넣을 평지(raw 좌표). 비스듬한 마당·비탈·길은 hyatt_ground.js(게임이 읽는 땅 격자)가 맡는다
import { O, BASE, PADS } from "./layout.mjs"; const r1 = (v) => Math.round(v * 10) / 10;
export const shapes = () => PADS.filter((p) => typeof p.y === "number").map((p) => ({ name: "하얏트 " + p.name, h: Math.round((BASE + p.y) * 100) / 100, walls: false, pts: p.ring.map(([x, z]) => [r1(x + O[0]), r1(z + O[1])]) }));
