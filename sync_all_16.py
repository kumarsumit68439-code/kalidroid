import os

s = chr(47)
API = "https:" + s + s + "railway-up-production-f9a043db." + "up.railway.app"

# 1. Overwrite ui.js with ALL 16 PAGES guaranteed in slidebar
ui_code = '''let mv=document.querySelector("meta[name=viewport]");
if(!mv){mv=document.createElement("meta");mv.name="viewport";document.head.appendChild(mv);}
mv.content="width=device-width,initial-scale=1,maximum-scale=1,minimum-scale=1,user-scalable=no";

const css=document.createElement("style");
css.textContent=`
:root{--ac:#00ff88;--glow:rgba(0,255,136,.28);--bg:#04070d;--fg:#eef2f6;--cd:rgba(12,18,28,.88);--nav:rgba(8,12,20,.94);--bd:rgba(0,255,136,.35)}
body.th-light{--bg:#f1f5f9;--fg:#0f172a;--cd:rgba(255,255,255,.95);--nav:rgba(255,255,255,.96)}
body.th-mix{--bg:#e2e8f0;--fg:#0f172a;--cd:rgba(255,255,255,.95);--nav:rgba(8,12,20,.96)}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0;padding:0;width:100%;height:100%;overflow-x:hidden;background:var(--bg);color:var(--fg);font-family:'Courier New',monospace}
body::before{content:"";position:fixed;inset:0;background:radial-gradient(circle at 15% 15%,var(--glow),transparent 42%),radial-gradient(circle at 85% 85%,var(--glow),transparent 42%),linear-gradient(rgba(255,255,255,.02) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.02) 1px,transparent 1px);background-size:100% 100%,100% 100%,28px 28px,28px 28px;pointer-events:none;z-index:-1}
.card,.box{background:var(--cd)!important;color:var(--fg)!important;backdrop-filter:blur(14px);border:1px solid var(--bd)!important;border-radius:12px;padding:15px;margin-bottom:13px;box-shadow:0 8px 28px rgba(0,0,0,.35),0 0 14px var(--glow)}
button{transition:all .18s ease!important;box-shadow:0 0 10px var(--glow)}
button:active{transform:scale(.94)!important}
.knav{position:fixed;top:0;left:0;right:0;height:54px;background:var(--nav);backdrop-filter:blur(16px);border-bottom:1px solid var(--ac);display:flex;align-items:center;justify-content:space-between;padding:0 12px;z-index:99998}
.kbtn{background:rgba(255,255,255,.06);border:1px solid var(--ac);color:var(--ac);padding:7px 12px;border-radius:8px;font-size:12px;font-weight:bold;cursor:pointer}
.ksb{position:fixed;top:54px;left:0;width:278px;height:calc(100dvh - 54px);background:rgba(6,10,16,.98);border-right:1px solid var(--ac);transform:translateX(-108%);transition:transform .3s ease;z-index:99999;overflow-y:auto;overscroll-behavior:contain;-webkit-overflow-scrolling:touch;padding:12px 12px 70px;display:flex;flex-direction:column;gap:7px}
.ksb.open{transform:translateX(0)}
.ksb a{padding:11px 13px;color:#e6edf3;text-decoration:none;border-radius:8px;border:1px solid rgba(255,255,255,.09);background:rgba(255,255,255,.03);display:flex;align-items:center;justify-content:space-between;font-size:12px;flex-shrink:0}
.ksb a.act{background:var(--ac);color:#000;font-weight:bold;box-shadow:0 0 16px var(--glow)}
.kth{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-top:6px}
.kth button{padding:8px;border-radius:6px;border:1px solid rgba(255,255,255,.15);background:#101824;color:#fff;font-size:11px;box-shadow:none}
.kbg{position:fixed;inset:54px 0 0 0;background:rgba(0,0,0,.65);display:none;z-index:99997}
.kbg.open{display:block}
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
    ["ai.html","02. Unified AI Hub Studio"],
    ["agents.html","03. AI Agents Hub & Studio"],
    ["bots.html","04. Automation Bots & Tokens"],
    ["terminal.html","03. Real Kali Terminal"],
    ["jwt.html","06. Session JWT Token Lab"],
    ["api-fetcher.html","07. API & URL Fetcher"],
    ["ide.html","08. Code Editor & IDE"],
    ["profile.html","09. System & IP Monitor"],
    ["speedtest.html","10. Wi-Fi Speed Test"],
    ["community.html","11. Users & Tenure Profiles"],
    ["chat.html","12. 1-on-1 Private Chat"],
    ["groups.html","13. Realtime Public Groups"],
    ["gps.html","14. Real Hardware GPS"],
    ["settings.html","15. Settings & Voice AI"],
    ["legal.html","16. Privacy & License"]
  ];
  const nav=document.createElement("div");nav.className="knav";
  nav.innerHTML=`<button class="kbtn" id="tgSb">☰ • 16 PAGES</button><span style="color:var(--ac);font-weight:bold;font-size:13px">KALIDROID SIEM OS</span><button class="kbtn" id="hdSb">⋮ HIDE</button>`;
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

# 2. Ensure every HTML page in public/ loads cfg.js, auth.js, ui.js, voice_ai.js
for fn in os.listdir("public"):
    if fn.endswith(".html") and fn != "login.html":
        p = "public/" + fn
        t = open(p).read()
        for sc in ["voice_ai.js", "ui.js", "auth.js", "cfg.js"]:
            t = t.replace(f'<script src="{sc}"></script>', "")
        t = t.replace("</head>", '<script src="cfg.js"></script><script src="auth.js"></script><script src="ui.js"></script><script src="voice_ai.js"></script></head>')
        open(p, "w").write(t)

print("ALL 16 PAGES SYNCED & SCRIPT HEADERS FIXED!")
