// node build.mjs 출력폴더 [모델…]  : ground.py를 먼저 돌려 /tmp/pc_ground.json이 있어야 한다
import * as K from "./lib.mjs"; import { hills } from "./hills.mjs"; import fs from "fs";
const O = process.argv[2] || "/tmp/pc", only = process.argv.slice(3); fs.mkdirSync(O, { recursive: true });
const JOB = { 벽산평창힐스101동: () => hills("b101"), 벽산평창힐스102동: () => hills("b102"), 벽산평창힐스103동: () => hills("b103") };
for (const m of ["apts", "shops", "site"]) if (fs.existsSync(new URL(`./${m}.mjs`, import.meta.url))) Object.assign(JOB, (await import(`./${m}.mjs`)).JOB);
for (const k in JOB) if (!only.length || only.some((s) => k.includes(s))) { K.start(); K.seed(11); JOB[k](); await K.finish(`${O}/place_${k}.glb`, k); }
