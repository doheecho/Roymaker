// TERRAIN_SHAPES에 넣을 평지(raw 좌표). 비탈·길 높이는 banyan_ground.js(게임이 읽는 땅 격자)가 맡는다
import { O, BASE, PADS, TRING } from "./layout.mjs";
const r1 = (v) => Math.round(v * 10) / 10;
export const shapes = () => PADS.map((p) => ({ name: "반얀트리 " + p.name, h: Math.round((BASE + p.y) * 100) / 100, ...(/카바나|페스타|골프|호텔/.test(p.name) ? { walls: false } : {}), pts: TRING(p).map(([x, z]) => [r1(x + O[0]), r1(z + O[1])]) }));
