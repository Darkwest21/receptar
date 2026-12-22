// 43 ručně psaných receptů (zprávy, Instagram, kuchařka, web…) → výstup se nesmí změnit. Schválit změnu: node test/det/snap.mjs --zapis
import fs from "fs";import {D,load,str} from "./load.mjs";
const f=new URL("./snap.txt",import.meta.url),now=load().map(c=>`===== ${c.id}\n${str(D.DETECT(c.t))}\n`).join("\n");
if(process.argv[2]==="--zapis"){fs.writeFileSync(f,now);console.log("zapsáno");process.exit(0)}
const a=fs.readFileSync(f,"utf8").split("\n"),b=now.split("\n");let n=0,id="";for(let i=0;i<Math.max(a.length,b.length);i++){if(/^=====/.test(b[i]||""))id=b[i];if(a[i]!==b[i]&&n++<20)console.log(`✗ ${id}\n   bylo: ${a[i]}\n   je:   ${b[i]}`)}
console.log(n?`změněno řádků: ${n}`:`schválené výstupy sedí (${load().length} receptů)`);process.exit(n?1:0);
