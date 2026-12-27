ui_code = '''let mv=document.querySelector("meta[name=viewport]");
if(!mv){mv=document.createElement("meta");mv.name="viewport";document.head.appendChild(mv);}
mv.content="width=device-width,initial-scale=1,maximum-scale=1,minimum-scale=1,user-scalable=no";

const css=document.createElement("style");
css.textContent=`
:root{--ac:#00ff88;--glow:rgba(0,255,136,.28);--bg:#04070d;--fg:#eef2f6;--cd:rgba(12,18,28,.86);--nav:rgba(8,12,20,.92);--bd:rgba(0,255,136,.35)}
body.th-light{--bg:#f1f5f9;--fg:#0f172a;--cd:rgba(255,255,255,.94);--nav:rgba(255,255,255,.95)}
body.th-mix{--bg:#e2e8f0;--fg:#0f172a;--cd:rgba(255,255,255,.95);--nav:rgba(8,12,20,.95)}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0;padding:0;width:100%;height:100%;overflow-x:hidden;background:var(--bg);color:var(--fg);font-family:'Courier New',monospace;transition:background .35s ease,color .35s ease}
body::before{content:"";position:fixed;inset:0;background:radial-gradient(circle at 15% 15%,var(--glow),transparent 42%),radial-gradient(circle at 85% 85%,var(--glow),transparent 42%),linear-gradient(rgba(255,255,255,.02) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.02) 1px,transparent 1px);background-size:100% 100%,100% 100%,28px 28px,28px 28px;pointer-events:none;z-index:-1;animation:bgPulse 8s ease-in-out infinite alternate}
@keyframes bgPulse{0%{opacity:.75;transform:scale(1)}100%{opacity:1;transform:scale(1.03)}}
@keyframes cardIn{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}
.card,.box{background:var(--cd)!important;color:var(--fg)!important;backdrop-filter:blur(14px);border:1px solid var(--bd)!important;border-radius:12px;padding:15px;margin-bottom:13px;box-shadow:0 8px 28px rgba(0,0,0,.35),0 0 14px var(--glow);animation:cardIn .35s ease both;transition:transform .2s ease,box-shadow .25s ease}
.card:active{transform:scale(.995)}
button{transition:all .2s cubic-bezier(.34,1.56,.64,1)!important;box-shadow:0 0 10px var(--glow)}
button:active{transform:scale(.93)!important}
.knav{position:fixed;top:0;left:0;right:0;height:54px;background:var(--nav);backdrop-filter:blur(16px);border-bottom:1px solid var(--ac);box-shadow:0 4px 20px rgba(0,0,0,.4);display:flex;align-items:center;justify-content:space-between;padding:0 12px;z-index:99998}
.kbtn{background:rgba(255,255,255,.05);border:1px solid var(--ac);color:var(--ac);padding:7px 12px;border-radius:8px;font-size:12px;font-weight:bold;cursor:pointer;letter-spacing:.5px}
.ksb{position:fixed;top:54px;left:0;width:276px;height:calc(100dvh - 54px);background:rgba(6,10,16,.97);backdrop-filter:blur(20px);border-right:1px solid var(--ac);box-shadow:6px 0 32px rgba(0,0,0,.65);transform:translateX(-108%);transition:transform .34s cubic-bezier(.22,1,.36,1);z-index:99999;overflow-y:auto;overscroll-behavior:contain;-webkit-overflow-scrolling:touch;padding:14px 12px 60px;display:flex;flex-direction:column;gap:7px}
.ksb.open{transform:translateX(0)}
.ksb a{padding:11px 13px;color:#e6edf3;text-decoration:none;border-radius:8px;border:1px solid rgba(255,255,255,.08);background:rgba(255,255,255,.025);display:flex;align-items:center;justify-content:space-between;font-size:12px;flex-shrink:0;transition:all .22s ease}
.ksb a:hover,.ksb a.act{background:var(--ac);color:#000;font-weight:bold;box-shadow:0 0 16px var(--glow);transform:translateX(5px)}
.kth{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-top:6px}
.kth button{padding:8px;border-radius:6px;border:1px solid rgba(255,255,255,.15);background:#101824;color:#fff;font-size:11px;box-shadow:none}
.kbg{position:fixed;inset:54px 0 0 0;background:rgba(0,0,0,.65);backdrop-filter:blur(3px);opacity:0;pointer-events:none;transition:opacity .3s ease;z-index:99997}
.kbg.open{opacity:1;pointer-events:auto}
::-webkit-scrollbar{width:5px;height:5px}::-webkit-scrollbar-thumb{background:var(--ac);border-radius:4px}
`;
document.head.appendChild(css);

window.setMode=m=>{document.body.className=m==="light"?"th-light":m==="mix"?"th-mix":"";localStorage.setItem("kd_mode",m);};
window.setAccent=(c,g)=>{document.documentElement.style.setProperty("--ac",c);document.documentElement.style.setProperty("--glow",g);document.documentElement.style.setProperty("--bd",g);localStorage.setItem("kd_acc",JSON.stringify([c,g]));};

window.addEventListener("DOMContentLoaded",()=>{
  setMode(localStorage.getItem("kd_mode")||"dark");
  try{const a=JSON.parse(localStorage.getItem("kd_acc"));if(a)setAccent(a[0],a[1]);}catch(e){}
  const u=JSON.parse(localStorage.getItem("kd_user")||"{}");
  const pgs=[
    ["index.html","01. SIEM SOC Dashboard"],
    ["ai.html","02. Gemini AI Chat Studio"],
    ["terminal.html","03. Real Kali Terminal"],
    ["jwt.html","04. Session JWT Token Lab"],
    ["api-fetcher.html","05. API & URL Fetcher"],
    ["ide.html","06. Code Editor & IDE"],
    ["profile.html","07. System & IP Monitor"],
    ["speedtest.html","08. Wi-Fi Speed Test"],
    ["community.html","09. Users & Tenure Profiles"],
    ["chat.html","10. 1-on-1 Private Chat"],
    ["groups.html","11. Realtime Public Groups"],
    ["gps.html","12. Real Hardware GPS"],
    ["settings.html","13. Settings & Password"],
    ["legal.html","14. Privacy & License"]
  ];
  const nav=document.createElement("div");nav.className="knav";
  nav.innerHTML=`<button class="kbtn" id="tgSb">☰ • MENU</button><span style="color:var(--ac);font-weight:bold;font-size:13px;letter-spacing:1.2px;text-shadow:0 0 10px var(--glow)">KALIDROID SIEM OS</span><button class="kbtn" id="hdSb">⋮ HIDE</button>`;
  const bg=document.createElement("div");bg.className="kbg";
  const sb=document.createElement("div");sb.className="ksb";
  sb.innerHTML=`<div style="padding:10px;border-radius:8px;background:rgba(255,255,255,.04);border:1px solid var(--bd);color:var(--ac);font-size:11px;flex-shrink:0"><b>${u.name||"USER"}</b><br><span style="opacity:.8">${u.role||"Member"}</span></div>`
    +pgs.map(p=>`<a href="${p[0]}" class="${location.pathname.endsWith(p[0])?"act":""}"><span>${p[1]}</span><span>›</span></a>`).join("")
    +`<div style="margin-top:6px;border-top:1px solid rgba(255,255,255,.1);padding-top:8px;flex-shrink:0"><small style="color:var(--ac)">THEME & NEON ACCENT</small><div class="kth"><button onclick="setMode('dark')">Dark</button><button onclick="setMode('light')">Light</button><button onclick="setMode('mix')">Dark+Light</button><button onclick="setAccent('#00ff88','rgba(0,255,136,.3)')">Emerald</button><button onclick="setAccent('#00d4ff','rgba(0,212,255,.3)')">Cyan</button><button onclick="setAccent('#ffd700','rgba(255,215,0,.3)')">Royal Gold</button></div></div>`
    +`<a href="#" onclick="logout()" style="border-color:#ff5555;color:#ff5555;margin-top:8px;justify-content:center;font-weight:bold">LOGOUT SESSION</a>`;
  document.body.prepend(bg,sb,nav);
  const tog=()=>[sb,bg].forEach(x=>x.classList.toggle("open"));
  tgSb.onclick=tog;bg.onclick=tog;hdSb.onclick=tog;
});
'''
open("public/ui.js", "w").write(ui_code)
print("PREMIUM AURORA GLASS UI WRITTEN!")
