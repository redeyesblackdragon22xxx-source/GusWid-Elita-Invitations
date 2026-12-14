
(function(){
var $=function(i){return document.getElementById(i)},st=$("stage"),intro=$("intro"),T=[];
var C=window.CONFIG||{},TT=C.t||{},im=C.images||{};
document.querySelectorAll("[data-k]").forEach(function(e){var v=TT[e.dataset.k];if(v!=null)e.textContent=v});
document.querySelectorAll("[data-h]").forEach(function(e){var v=TT[e.dataset.h];if(v)e.href=v});
function setImg(id,src){var e=$(id);if(src)e.src=src;else e.style.display="none"}
setImg("sceneImg",im.scene);setImg("archImg",im.arch);
if(im.door)document.querySelectorAll(".door").forEach(function(d){d.style.backgroundImage="url('"+im.door+"')"});
if(im.couple){var cp=$("couple");cp.src=im.couple;cp.hidden=false}
if(TT.couple)document.title="Undangan Pernikahan "+TT.couple;
var ev=new Date(C.eventISO),fm=function(d){return d.toISOString().replace(/[-:]|\.\d{3}/g,"")};
$("cal").href="https://calendar.google.com/calendar/render?action=TEMPLATE&text="+encodeURIComponent("Pernikahan "+(TT.couple||""))+"&dates="+fm(ev)+"/"+fm(new Date(ev.getTime()+(C.durationHours||4)*36e5))+"&location="+encodeURIComponent(TT.address||"");
function guestRaw(){var q=new URLSearchParams(location.search).get("to");if(q)return q;var p=location.pathname.replace(/^\/+|\/+$/g,"");if(p&&!/\.\w+$/.test(p)&&p.indexOf("/")<0)return p;return (location.hash||"").slice(1)}

// door ornament
// kelopak jatuh
for(var k=0;k<16;k++){var p=document.createElement("i");p.className="pt";p.style.left=(Math.random()*95)+"%";p.style.setProperty("--d",(7+Math.random()*6)+"s");p.style.setProperty("--l",(Math.random()*8)+"s");st.appendChild(p)}
// guest name from #hash
var h=(function(){try{return decodeURIComponent(guestRaw())}catch(e){return guestRaw()}})().replace(/[-_]+/g," ").trim();
var g=h?h.replace(/\b\w/g,function(c){return c.toUpperCase()}):"";
if(g){$("gname").textContent=g;$("n").value=g}
function later(f,ms){T.push(setTimeout(f,ms))}
$("go").onclick=function(){st.classList.add("open");later(function(){st.classList.add("rise")},900);later(function(){st.classList.add("nm")},4000);later(function(){st.classList.add("ready")},5200)};
$("enter").onclick=function(){intro.classList.add("gone");document.body.classList.remove("lock");scrollTo(0,0)};
$("again").onclick=function(){T.forEach(clearTimeout);st.className="stage";document.body.classList.add("lock");intro.classList.remove("gone");scrollTo(0,0)};
// countdown
var tgt=new Date(C.eventISO).getTime();
function tick(){var x=Math.max(0,tgt-Date.now()),s=Math.floor(x/1e3);$("d").textContent=Math.floor(s/86400);$("h").textContent=Math.floor(s%86400/3600);$("m").textContent=Math.floor(s%3600/60);$("s").textContent=s%60}
tick();setInterval(tick,1000);
// RSVP: isi rsvpUrl di js/config.js dengan URL Google Apps Script
var SCRIPT_URL=C.rsvpUrl||"",list=[];
try{list=JSON.parse(localStorage.getItem("rsvp")||"[]")}catch(e){}
function draw(){var w=$("wishes"),r=list.filter(function(x){return x.w});if(!r.length)return;w.innerHTML="";r.slice().reverse().forEach(function(x){var d=document.createElement("div");d.className="wish";var b=document.createElement("b"),p=document.createElement("span");b.textContent=x.n+" ("+x.s+")";p.textContent=x.w;d.append(b,p);w.append(d)})}
draw();
if(SCRIPT_URL){try{fetch(SCRIPT_URL).then(function(r){return r.json()}).then(function(x){list=x.reverse();draw()}).catch(function(){})}catch(e){}}
$("f").onsubmit=function(e){e.preventDefault();
 var r={n:$("n").value.trim(),s:document.querySelector("input[name=st]:checked").value,j:$("j").value,w:$("w").value.trim()};
 list.push(r);try{localStorage.setItem("rsvp",JSON.stringify(list))}catch(x){}
 if(SCRIPT_URL){try{fetch(SCRIPT_URL,{method:"POST",mode:"no-cors",body:JSON.stringify(r)})}catch(x){}}
 $("ok").style.display="block";$("w").value="";draw()};
$("cp").onclick=function(){var b=$("cp");try{navigator.clipboard.writeText($("rek").textContent.replace(/\s/g,"")).then(function(){b.textContent="Tersalin"})}catch(x){b.textContent="Salin manual"}};
})();
