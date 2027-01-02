// NODE_MODULES=… node build.mjs 출력폴더 [이름 일부…]  (ground.py를 먼저 돌려 /tmp/gd_ground.json이 있어야 한다)
import * as K from "./lib.mjs"; import fs from "fs"; const O = process.argv[2] || "/tmp/gd", only = process.argv.slice(3); fs.mkdirSync(O, { recursive: true }); const JOB = {}, ORG = {};
for (const m of ["ect", "tower", "hill", "site"]) if (fs.existsSync(new URL(`./${m}.mjs`, import.meta.url))) { const q = await import(`./${m}.mjs`); Object.assign(JOB, q.JOB); Object.assign(ORG, q.ORG || {}); }
for (const k in JOB) if (!only.length || only.some((s) => k.includes(s))) { K.start(); K.seed(11); JOB[k](); await K.finish(`${O}/place_${k}.glb`, k, ORG[k]); }
