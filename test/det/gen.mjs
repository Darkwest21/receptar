// 80 zdrojů receptů: 4 jazyky × 20 různých receptů, každý zapsaný jinak. Očekávaný výsledek známe předem.
export const LGS=["cs","en","ru","uk"];
// suroviny: tvar, jaký stojí za množstvím (cs|en|ru|uk)
const F={flour:"hladké mouky|plain flour|пшеничной муки|пшеничного борошна",sugar:"cukru|sugar|сахара|цукру",salt:"soli|salt|соли|солі",pepper:"pepře|black pepper|черного перца|чорного перцю",
milk:"mléka|milk|молока|молока",egg:"vejce|eggs|яйца|яйця",butter:"másla|butter|сливочного масла|вершкового масла",oil:"oleje|vegetable oil|растительного масла|олії",
onion:"cibule|onion|лука|цибулі",garlic:"česneku|garlic|чеснока|часнику",potato:"brambor|potatoes|картофеля|картоплі",carrot:"mrkve|carrots|моркови|моркви",
chicken:"kuřecích prsou|chicken breast|куриного филе|курячого філе",pork:"vepřové plec|pork shoulder|свинины|свинини",mince:"mletého masa|minced beef|мясного фарша|м'ясного фаршу",
rice:"rýže|rice|риса|рису",pasta:"těstovin|pasta|макарон|макаронів",tomato:"rajčat|tomatoes|помидоров|помідорів",paste:"rajčatového protlaku|tomato paste|томатной пасты|томатної пасти",
cream:"smetany|cream|сливок|вершків",sour:"zakysané smetany|sour cream|сметаны|сметани",cheese:"sýra|cheese|твердого сыра|твердого сиру",curd:"tvarohu|cottage cheese|творога|сиру кисломолочного",
apple:"jablek|apples|яблок|яблук",cabbage:"zelí|cabbage|капусты|капусти",beet:"červené řepy|beetroot|свеклы|буряка",mush:"žampionů|mushrooms|шампиньонов|печериць",
water:"vody|water|воды|води",honey:"medu|honey|меда|меду",cocoa:"kakaa|cocoa powder|какао|какао",powder:"prášku do pečiva|baking powder|разрыхлителя|розпушувача",
pea:"hrášku|peas|зеленого горошка|зеленого горошку",paprika:"mleté papriky|paprika|молотой паприки|меленої паприки",dill:"kopru|dill|укропа|кропу",lemon:"citronové šťávy|lemon juice|лимонного сока|лимонного соку",
spinach:"špenátu|spinach|шпината|шпинату",oats:"ovesných vloček|rolled oats|овсяных хлопьев|вівсяних пластівців",banana:"banány|bananas|банана|банани",yog:"bílého jogurtu|yogurt|йогурта|йогурту"};
// 20 jídel: název cs|en|ru|uk, porce, příprava minut, teplota, suroviny "klíč množství jednotka", kroky
const R=[
["Bramboráky|Potato Pancakes|Драники|Деруни",4,40,0,"potato 800 g;egg 2 x;flour 3 T;garlic 3 cl;salt 1 t;oil 100 ml","grate:potato|mix:egg,flour|add:garlic,salt|fry:oil"],
["Palačinky|Thin Pancakes|Блинчики|Млинці",4,30,0,"flour 250 g;milk 500 ml;egg 2 x;sugar 1 T;salt 1 p;butter 30 g","mix:flour,milk|add:egg,sugar,salt|rest|fry:butter"],
["Kuřecí rizoto|Chicken Risotto|Ризотто с курицей|Ризото з куркою",4,45,0,"rice 300 g;chicken 400 g;onion 1 x;pea 150 g;water 700 ml;cheese 80 g;oil 2 T","fry:onion|add:chicken|add:rice,water|simmer|add:pea,cheese"],
["Guláš|Beef Goulash|Гуляш|Гуляш",6,120,0,"mince 600 g;onion 3 x;paprika 2 T;garlic 4 cl;paste 2 T;water 1 l;salt 2 t","fry:onion|add:paprika,mince|add:paste,water|simmer|add:garlic,salt"],
["Jablečný koláč|Apple Cake|Яблочный пирог|Яблучний пиріг",8,60,180,"flour 300 g;sugar 150 g;egg 3 x;butter 150 g;powder 1 t;apple 500 g","mix:butter,sugar|add:egg|add:flour,powder|add:apple|bake"],
["Čočková polévka|Tomato Soup|Томатный суп|Томатний суп",4,35,0,"tomato 800 g;onion 1 x;garlic 2 cl;water 500 ml;cream 100 ml;salt 1 t;oil 1 T","fry:onion,garlic|add:tomato,water|simmer|blend|add:cream,salt"],
["Tvarohové placky|Cheese Fritters|Сырники|Сирники",3,30,0,"curd 500 g;egg 1 x;sugar 3 T;flour 4 T;salt 1 p;oil 50 ml","mix:curd,egg|add:sugar,flour,salt|shape|fry:oil"],
["Boršč|Borscht|Борщ|Борщ",6,90,0,"beet 400 g;cabbage 300 g;potato 300 g;carrot 2 x;onion 1 x;paste 3 T;water 2 l;salt 1 T","boil:potato,cabbage|fry:onion,carrot|add:beet,paste|add:water,salt|simmer"],
["Zapečené těstoviny|Pasta Bake|Запеканка из макарон|Запіканка з макаронів",4,50,200,"pasta 400 g;mince 500 g;onion 1 x;tomato 400 g;cheese 200 g;oil 2 T","boil:pasta|fry:onion,mince|add:tomato|add:cheese|bake"],
["Houbová omáčka|Mushroom Sauce|Грибной соус|Грибний соус",4,30,0,"mush 500 g;onion 1 x;butter 40 g;cream 250 ml;flour 1 T;pepper 1 p","fry:onion,butter|add:mush|add:flour,cream|simmer|add:pepper"],
["Bublanina|Sponge Cake|Бисквит|Бісквіт",12,45,175,"egg 4 x;sugar 200 g;flour 200 g;oil 100 ml;milk 100 ml;powder 1 t","mix:egg,sugar|add:oil,milk|add:flour,powder|bake"],
["Ovesná kaše|Banana Porridge|Овсяная каша|Вівсяна каша",2,10,0,"oats 100 g;milk 300 ml;banana 2 x;honey 1 T;salt 1 p","mix:oats,milk|simmer|add:banana,honey,salt"],
["Kuře na paprice|Creamy Chicken|Курица в сливках|Курка у вершках",4,50,0,"chicken 600 g;onion 2 x;paprika 1 T;cream 200 ml;flour 2 T;oil 3 T","fry:onion|add:paprika,chicken|simmer|add:cream,flour"],
["Pečené brambory|Roast Potatoes|Запеченный картофель|Запечена картопля",4,55,220,"potato 1 kg;oil 4 T;garlic 4 cl;salt 1 t;dill 2 T","cut:potato|mix:oil,garlic,salt|bake|add:dill"],
["Kakaový hrnkový koláč|Chocolate Mug Cake|Шоколадный кекс|Шоколадний кекс",1,5,0,"flour 4 T;cocoa 2 T;sugar 3 T;milk 3 T;oil 2 T;egg 1 x","mix:flour,cocoa,sugar|add:milk,oil,egg|bake"],
["Špenátové těstoviny|Spinach Pasta|Паста со шпинатом|Паста зі шпинатом",2,25,0,"pasta 200 g;spinach 150 g;garlic 2 cl;cream 150 ml;cheese 50 g","boil:pasta|fry:garlic|add:spinach,cream|add:cheese,pasta"],
["Vepřová pečeně|Pulled Pork|Свинина в духовке|Свинина в духовці",8,240,140,"pork 2 kg;paprika 2 T;sugar 2 T;salt 1 T;pepper 1 t;honey 2 T","mix:paprika,sugar,salt,pepper|add:pork|rest|bake|add:honey"],
["Salát Coleslaw|Coleslaw|Капустный салат|Капустяний салат",6,20,0,"cabbage 500 g;carrot 2 x;sour 150 g;lemon 2 T;sugar 1 t;salt 1 t","cut:cabbage,carrot|mix:sour,lemon|add:sugar,salt|rest"],
["Banánové lívance|Banana Fritters|Банановые оладьи|Бананові оладки",2,20,0,"banana 2 x;egg 2 x;oats 60 g;powder 1 t;butter 20 g","blend|mix:banana,egg|add:oats,powder|fry:butter"],
["Domácí jogurtový dort|Yogurt Cake|Йогуртовый торт|Йогуртовий торт",10,70,170,"yog 400 g;egg 4 x;sugar 120 g;flour 100 g;lemon 1 T;butter 10 g","mix:egg,sugar|add:yog,flour,lemon|bake|rest"]];
// jména surovin v 1. pádě pro kroky
const S=Object.fromEntries(Object.entries(F).map(([k,v])=>[k,v.split("|")]));
const V={cs:{grate:"Nastrouhej najemno: {}.",mix:"V míse smíchej tyto suroviny: {}.",add:"Potom přidej {} a dobře promíchej.",fry:"Na pánvi opékej dozlatova: {}.",rest:"Nech 30 minut odpočinout.",simmer:"Vař na mírném ohni 20 minut.",boil:"Uvař v osolené vodě: {}.",bake:"Peč v troubě při {T} °C asi 30 minut.",blend:"Vše rozmixuj dohladka.",shape:"Z těsta vytvaruj malé placičky.",cut:"Nakrájej na kousky: {}."},
en:{grate:"Finely grate the {}.",mix:"In a bowl, mix the {}.",add:"Then add the {} and stir well.",fry:"Fry the {} in a pan until golden.",rest:"Leave to rest for 30 minutes.",simmer:"Simmer over low heat for 20 minutes.",boil:"Boil the {} in salted water.",bake:"Bake at {T} °C for about 30 minutes.",blend:"Blend everything until smooth.",shape:"Shape the dough into small patties.",cut:"Cut the {} into pieces."},
ru:{grate:"Натрите на мелкой терке: {}.",mix:"В миске смешайте: {}.",add:"Затем добавьте {} и хорошо перемешайте.",fry:"Обжарьте на сковороде до золотистого цвета: {}.",rest:"Дайте постоять 30 минут.",simmer:"Тушите на слабом огне 20 минут.",boil:"Отварите в подсоленной воде: {}.",bake:"Выпекайте при {T} °C около 30 минут.",blend:"Взбейте все блендером до однородности.",shape:"Сформируйте из теста небольшие лепешки.",cut:"Нарежьте кусочками: {}."},
uk:{grate:"Натріть на дрібній тертці: {}.",mix:"У мисці змішайте: {}.",add:"Потім додайте {} і добре перемішайте.",fry:"Обсмажте на сковороді до золотистого кольору: {}.",rest:"Дайте постояти 30 хвилин.",simmer:"Тушкуйте на слабкому вогні 20 хвилин.",boil:"Відваріть у підсоленій воді: {}.",bake:"Випікайте при {T} °C близько 30 хвилин.",blend:"Збийте все блендером до однорідності.",shape:"Сформуйте з тіста невеликі коржики.",cut:"Наріжте шматочками: {}."}};
const pl=(n,a,b,c)=>n===1?a:n>=2&&n<=4?b:c,plr=(n,a,b,c)=>n%10===1&&n%100!==11?a:n%10>=2&&n%10<=4&&(n%100<10||n%100>20)?b:c;
const U={g:["g","g","г","г"],kg:["kg","kg","кг","кг"],ml:["ml","ml","мл","мл"],l:["l","l","л","л"],T:["lžíce","tbsp","ст. л.","ст. л."],t:["lžička","tsp","ч. л.","ч. л."]};
const unit=(u,n,i)=>u==="x"?["ks","","шт.","шт."][i]:u==="cl"?[pl(n,"stroužek","stroužky","stroužků"),n===1?"clove":"cloves",plr(n,"зубчик","зубчика","зубчиков"),plr(n,"зубчик","зубчики","зубчиків")][i]:u==="p"?["špetka","pinch of","щепотка","дрібка"][i]:i===0&&u==="T"?pl(n,"lžíce","lžíce","lžic"):i===0&&u==="t"?pl(n,"lžička","lžičky","lžiček"):U[u][i];
const CU={g:"g",kg:"kg",ml:"ml",l:"l",T:"lžíce",t:"lžička",x:"ks",cl:"stroužek",p:"špetka"};
const H={ing:["Suroviny","Ingredients","Ингредиенты","Інгредієнти"],st:["Postup","Method","Приготовление","Приготування"],por:["porce","servings","порции","порції"],time:["Doba přípravy","Total time","Время приготовления","Час приготування"],min:["minut","minutes","минут","хвилин"],ser:["Počet porcí","Serves","Порций","Порцій"],
hi:["Ahoj, posílám ten recept, co jsi chtěla","Hi, here is that recipe you wanted","Привет, вот рецепт, который ты просила","Привіт, ось рецепт, який ти просила"],
story:["Tohle dělala už moje babička a doma po tom vždycky jen zaprášilo.","My grandma used to make this and it always disappeared in minutes.","Так готовила еще моя бабушка, и дома все съедали за минуту.","Так готувала ще моя бабуся, і вдома все з'їдали за хвилину."],
like:["Dejte odběr a sledujte mě pro další recepty","Subscribe and follow for more recipes","Подписывайтесь и ставьте лайк","Підписуйтесь та ставте вподобайку"],
bye:["Dobrou chuť!","Enjoy!","Приятного аппетита!","Смачного!"],tag:["#recept #vecere #domaci","#recipe #dinner #homemade","#рецепт #ужин #вкусно","#рецепт #вечеря #смачно"],
menu:["Domů | Recepty | Přihlásit se","Home | Recipes | Sign in","Главная | Рецепты | Войти","Головна | Рецепти | Увійти"],com:["Komentáře (12)","Comments (12)","Комментарии (12)","Коментарі (12)"],forw:["Na to budete potřebovat","What you need","Нам понадобится","Нам знадобиться"],how:["Jak na to","How to make it","Как готовить","Як готувати"],step:["Krok","Step","Шаг","Крок"]};
const num=n=>String(n);
const cap=s=>s[0].toUpperCase()+s.slice(1);
export function cases(shift=0){const out=[];LGS.forEach((lg,i)=>R.forEach((r,k)=>{const[names,por,min,temp,ings,steps]=r,name=names.split("|")[i];
 const I=ings.split(";").map(x=>{const[key,n,u]=x.split(" ");return{n:+n,u,nm:S[key][i],key}});
 const st=steps.split("|").map(s=>{const[v,a]=s.split(":");const list=(a||"").split(",").filter(Boolean).map(k=>S[k][i]).join(", ");return V[lg][v].replace("{}",list).replace("{T}",temp||180)});
 const h=x=>H[x][i];const dec=n=>i===1?String(n):String(n).replace(".",",");
 const qu=x=>[dec(x.n),unit(x.u,x.n,i)].filter(Boolean).join(" ").replace(/pinch of$/,"pinch");
 const a=x=>[qu(x),x.u==="p"&&i===1?"of "+x.nm:x.nm].join(" "),b=x=>`${cap(x.nm)} ${qu(x)}`,c=x=>`${cap(x.nm)} - ${qu(x)}`,d=x=>`${cap(x.nm)} – ${qu(x)}`,e=x=>`${cap(x.nm)}: ${qu(x)}`;
 const num1=s=>st.map((t,j)=>`${j+1}${s} ${t}`).join("\n"),meta=`${h("ser")}: ${por}\n${h("time")}: ${min} ${h("min")}`;
 const L=(f,p="")=>I.map(x=>p+f(x)).join("\n");
 const T=[
 ()=>`${name}\n\n${meta}\n\n${h("ing")}:\n${L(a)}\n\n${h("st")}:\n${num1(".")}`,
 ()=>`${name} 🍝💚\n\n${h("story")} ❤️\n\n🛒 ${h("ing")} (${por} ${h("por")}):\n${L(a,"🔸 ")}\n\n👩‍🍳 ${h("st")}:\n${st.map((t,j)=>["1️⃣","2️⃣","3️⃣","4️⃣","5️⃣","6️⃣"][j]+" "+t).join("\n")}\n\n${h("bye")} 😋\n${h("tag")}`,
 ()=>`${h("hi")}\n${name}\n${L(a)}\n${st.join(" ")}`,
 ()=>`${name.toUpperCase()}\n\n${I.map(a).join(", ")}\n\n${st.join(" ").replace(/(.{40,52}) /g,"$1\n")}`,
 ()=>`# ${name}\n\n**${h("ser")}:** ${por}\n\n## ${h("ing")}\n\n${L(a,"- ")}\n\n## ${h("st")}\n\n${st.map((t,j)=>`${j+1}. ${t}`).join("\n")}`,
 ()=>`${name}\n${L(b)}\n\n${st.join("\n")}`,
 ()=>`${h("menu")}\n${name}\n★★★★★ 4,8 (231)\n${meta}\n${h("ing")}\n${L(a,"▢ ")}\n${h("st")}\n${st.join("\n")}\n${h("com")}\n`,
 ()=>`${name}\n\n${h("forw")}:\n${I.map(x=>`${cap(x.nm)} ........ ${qu(x)}`).join("\n")}\n\n${h("how")}:\n${num1(")")}`,
 ()=>`${name}\n${h("ing")}:\n${L(c)}\n${h("st")}:\n${st.join(" ")}`,
 ()=>`«${name}»\n\n${h("story")}\n\n${h("ing")}:\n${L(d,"• ")}\n\n${h("st")}:\n${L(x=>"").trim()}${st.map(t=>"• "+t).join("\n")}`,
 ()=>`${name}\n\n${h("ing")}\n${L(e)}\n\n${st.map((t,j)=>`${h("step")} ${j+1}\n${t}`).join("\n")}`,
 ()=>`${name}\n\n${h("story")}\n${meta}\n\n${h("forw").toUpperCase()}:\n${L(a,"* ")}\n\n${h("how").toUpperCase()}:\n${st.join("\n\n")}`,
 ()=>`${name} | ${h("like")}\n\n00:00 Intro\n01:20 ${h("ing")}\n03:45 ${h("st")}\n\n${h("ing")}:\n${L(a)}\n\n${h("st")}:\n${st.join("\n")}\n\n${h("like")}!\nhttps://youtube.com/@kuchyne\nInstagram: https://instagram.com/kuchyne`,
 ()=>`🔥 ${name} 🔥\n———————\n${L(d,"▫️ ")}\n———————\n${st.map(t=>"✅ "+t).join("\n")}\n———————\n${h("tag")}`,
 ()=>`${name}\n\n${h("ing")}:\n\n${L(x=>a(x),"")}\n\n${h("st")}:\n\n${st.join("\n\n")}\n\n${h("bye")}`,
 ()=>`${name} (${por} ${h("por")}, ${min} ${h("min")})\n${I.map(a).join("\n")}\n---\n${num1(".")}`,
 ()=>`${name}\n${h("ing")}: ${I.map(a).join(", ")}.\n${h("st")}: ${st.join(" ")}`,
 ()=>`  ${name}  \n\n${h("ing")}\n${I.map(x=>`${qu(x)}\t${x.nm}`).join("\n")}\n\n${h("st")}\n${num1(".")}`,
 ()=>`${name}\n\n${meta}\n\n${h("ing")}:\n${I.map((x,j)=>`${j+1}. ${a(x)}`).join("\n")}\n\n${h("st")}:\n${num1(".")}`,
 ()=>`${h("story")}\n\n${name}\n\n${I.map(x=>"✔️ "+c(x)).join("\n")}\n\n${st.join("\n")}\n\n${h("bye")} ${h("like")}.`];
 out.push({id:`${lg}-${String(k+1).padStart(2,"0")}`,lg,style:(k+shift)%20,t:T[(k+shift)%20](),name,por:[0,1,4,6,11,15,18].includes((k+shift)%20)?por:0,ing:I.map(x=>[x.n,CU[x.u],x.nm]),st})}));return out}
// co se liší od očekávání
export function check(c,r,fold){const E=[];const got=r.ing.flatMap(g=>g[1]),steps=r.st.filter(g=>g[0]!=="Tipy").flatMap(g=>g[1]),z=s=>fold(String(s)).replace(/[^a-zа-яіїєґ0-9]+/g," ").trim();
 if(r.lg!==c.lg)E.push("jazyk "+r.lg);
 if(!z(r.n).includes(z(c.name))||z(r.n).length>z(c.name).length+4)E.push("název „"+r.n+"“ místo „"+c.name+"“");
 if(c.por&&r.por!==c.por)E.push("porce "+r.por+" místo "+c.por);
 if(got.length!==c.ing.length)E.push("surovin "+got.length+" místo "+c.ing.length+": "+got.map(x=>x.join(" ")).join(" / "));
 else c.ing.forEach((x,j)=>{const g=got[j],st=w=>z(w).split(" ").map(a=>a.slice(0,3)).join(" ");if(g[0]!==x[0]||g[1]!==x[1]||!(g[2]===x[2]||/^(soli|salt|соли|солі|лимонного соку|кропу)$/.test(x[2])&&/^(Sůl|Salt|Соль|Сіль|Лимонний сік|Кріп)$/i.test(g[2])||st(g[2]).includes(st(x[2]).split(" ").pop())))E.push("surovina "+JSON.stringify(g)+" místo "+JSON.stringify(x))});
 const all=z(steps.join(" ")),miss=c.st.filter(s=>!all.includes(z(s)));if(miss.length)E.push("postup chybí: "+miss.join(" | "));
 if(all.length>z(c.st.join(" ")).length*1.08+12)E.push("v postupu navíc: "+steps.join(" | ").slice(0,300));
 return E}
