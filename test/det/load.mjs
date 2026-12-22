// detektor receptů přímo z index.html (to, co jde do appky)
import fs from "fs";
const html=fs.readFileSync(new URL("../../index.html",import.meta.url),"utf8");
const a=html.indexOf("/*DET>*/"),b=html.indexOf("/*<DET*/");if(a<0||b<0)throw new Error("detektor v index.html nenalezen");
const block=html.slice(a,b),i=block.indexOf("(_DET=(()=>{")+12,j=block.lastIndexOf("\nreturn{text:");
export const src=block.slice(i,j);
const names=[...new Set([...src.matchAll(/(?:^(?:const|let|function)\s+|,)([A-Za-z_$][\w$]*)\s*[=(]/gm)].map(m=>m[1]))].filter(n=>!/^(if|for|while|return|function|of|in|new)$/.test(n));
export const D=new Function(src+"\nreturn{"+names.map(n=>`${n}:typeof ${n}!=="undefined"?${n}:undefined`).join(",")+"}")();
const dir=new URL("./cases/",import.meta.url);
export const load=()=>fs.readdirSync(dir).filter(f=>f.endsWith(".txt")).sort().flatMap(f=>fs.readFileSync(new URL(f,dir),"utf8").split(/^@@ /m).filter(x=>x.trim()).map(x=>{const i=x.indexOf("\n");return{id:x.slice(0,i).trim(),t:x.slice(i+1)}}));
export const str=r=>`${r.n}${r.sub?" ("+r.sub+")":""} | ${r.lg} | porce ${r.por}${r.porOk?"":"?"} | čas ${r.cas||"-"}\n`+r.ing.map(([g,l])=>` [${g}]\n`+l.map(x=>"  - "+[x[0]==null?"":Array.isArray(x[0])?x[0].join("–"):String(x[0]),x[1],x[2]].filter(Boolean).join(" ")).join("\n")).join("\n")+"\n"+r.st.map(([g,l])=>` {${g}}\n`+l.map((x,i)=>`  ${i+1}. ${x}`).join("\n")).join("\n");
