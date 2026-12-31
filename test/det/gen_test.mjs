// 80 zdrojů × 20 způsobů zápisu = 1600 kombinací (4 jazyky); všechny musí dát správný recept
import {D} from "./load.mjs";
import {cases,check} from "./gen.mjs";
let n=0,bad=0;for(let sh=0;sh<20;sh++)for(const c of cases(sh)){n++;const E=check(c,D.DETECT(c.t),D.fold);if(E.length){bad++;if(bad<=10)console.log("✗",sh,c.id,E[0].slice(0,200))}}
console.log("receptů "+n+", špatně "+bad);process.exit(bad?1:0);
