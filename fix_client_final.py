s = chr(47)
API = "https:" + s + s + "railway-up-production-f9a043db." + "up.railway.app"
W = "www." + "gstatic.com"
FB_APP = f"https:{s}{s}{W}{s}firebasejs{s}10.12.2{s}firebase-app.js"
FB_AUTH = f"https:{s}{s}{W}{s}firebasejs{s}10.12.2{s}firebase-auth.js"

# 1. Auto-refresh token in auth.js
open("public/auth.js", "w").write(f'''if(!localStorage.getItem("kd_ai_perm"))localStorage.setItem("kd_ai_perm","1");
if(!localStorage.getItem("kd_user")&&!location.pathname.endsWith("login.html")&&!location.pathname.endsWith("legal.html"))location.replace("login.html");
function logout(){{localStorage.removeItem("kd_user");localStorage.removeItem("kd_tok");location.replace("login.html");}}
function kdFetch(u,o={{}}){{o.headers={{...(o.headers||{{}}),"Authorization":"Bearer "+(localStorage.getItem("kd_tok")||"")}};return fetch(u,o);}}
import("{FB_APP}").then(async({{initializeApp}})=>{{const{{getAuth,onIdTokenChanged}}=await import("{FB_AUTH}");const a=getAuth(initializeApp(window.FB_CFG));onIdTokenChanged(a,async u=>{{if(u)localStorage.setItem("kd_tok",await u.getIdToken());}});}}).catch(()=>{{}});
''')

# 2. Ensure all 14 pages are in ui.js slidebar
open("public/ui.js", "w").write('''let mv=document.querySelector("meta[name=viewport]");if(!mv){mv=document.createElement("meta");mv.name="viewport";document.head.appendChild(mv);}mv.content="width=device-width,initial-scale=1,maximum-scale=1,minimum-scale=1,user-scalable=no";
const st=document.createElement("style");st.textContent=":root{--ac:#00ff88;--bg:#04070b;--fg:#e6edf3;--cd:#0b1118;--nav:#080d14}body.th-light{--ac:#0066cc;--bg:#f1f5f9;--fg:#0f172a;--cd:#ffffff;--nav:#ffffff}body.th-mix{--ac:#00b865;--bg:#e2e8f0;--fg:#0f172a;--cd:#ffffff;--nav:#080d14}*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}html,body{margin:0;padding:0;width:100%;height:100%;overflow-x:hidden;background:var(--bg);color:var(--fg);font-family:monospace}.card,.box{background:var(--cd)!important;color:var(--fg)!important;border:1px solid var(--ac)!important;border-radius:8px;padding:14px;margin-bottom:12px}.knav{position:fixed;top:0;left:0;right:0;height:52px;background:var(--nav);border-bottom:1px solid var(--ac);display:flex;align-items:center;justify-content:space-between;padding:0 12px;z-index:99998}.kbtn{background:transparent;border:1px solid var(--ac);color:var(--ac);padding:6px 10px;border-radius:6px;font-size:13px;font-weight:bold;cursor:pointer}.ksb{position:fixed;top:52px;left:0;width:270px;height:calc(100dvh - 52px);background:#070b11;border-right:1px solid var(--ac);transform:translateX(-105%);transition:transform .28s ease;z-index:99999;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:12px 12px 50px;display:flex;flex-direction:column;gap:7px}.ksb.open{transform:translateX(0)}.ksb a{padding:10px 12px;color:#e6edf3;text-decoration:none;border-radius:6px;border:1px solid rgba(255,255,255,.1);display:block;font-size:12px;flex-shrink:0}.ksb a.act{background:var(--ac);color:#000;font-weight:bold}.kbg{position:fixed;inset:52px 0 0 0;background:rgba(0,0,0,.6);display:none;z-index:99997}.kbg.open{display:block}";document.head.appendChild(st);
window.setMode=m=>{document.body.className=m==="light"?"th-light":m==="mix"?"th-mix":"";localStorage.setItem("kd_mode",m);};
window.addEventListener("DOMContentLoaded",()=>{setMode(localStorage.getItem("kd_mode")||"dark");const u=JSON.parse(localStorage.getItem("kd_user")||"{}");const pgs=[["index.html","01. SIEM SOC Dashboard"],["ai.html","02. Gemini AI Chat Studio"],["terminal.html","03. Real Kali Terminal"],["jwt.html","04. Session JWT Token Lab"],["api-fetcher.html","05. API & URL Fetcher"],["ide.html","06. Code Editor & IDE"],["profile.html","07. System & IP Monitor"],["speedtest.html","08. Wi-Fi Speed Test"],["community.html","09. Users & Tenure Profiles"],["chat.html","10. 1-on-1 Private Chat"],["groups.html","11. Realtime Public Groups"],["gps.html","12. Real & Sim GPS Tracker"],["settings.html","13. Settings & Password"],["legal.html","14. Privacy & License"]];const nav=document.createElement("div");nav.className="knav";nav.innerHTML=`<button class="kbtn" id="tgSb">☰ • PAGES</button><span style="color:var(--ac);font-weight:bold;font-size:13px">KALIDROID SIEM OS</span><button class="kbtn" id="hdSb">⋮ HIDE</button>`;const bg=document.createElement("div");bg.className="kbg";const sb=document.createElement("div");sb.className="ksb";sb.innerHTML=`<div style="padding:8px;border-bottom:1px solid #222;color:var(--ac);font-size:11px;flex-shrink:0"><b>${u.name||"USER"}</b> • ${u.role||""}</div>`+pgs.map(p=>`<a href="${p[0]}" class="${location.pathname.endsWith(p[0])?"act":""}">${p[1]}</a>`).join("")+`<a href="#" onclick="logout()" style="border-color:#ff5555;color:#ff5555;margin-top:8px;text-align:center">LOGOUT</a>`;document.body.prepend(bg,sb,nav);const tog=()=>[sb,bg].forEach(x=>x.classList.toggle("open"));tgSb.onclick=tog;bg.onclick=tog;hdSb.onclick=tog;});
''')

# 3. Ensure cfg.js is loaded before auth.js on all HTML pages
for fn in os.listdir("public"):
    if fn.endswith(".html") and fn != "login.html":
        p = "public/" + fn
        t = open(p).read()
        if "cfg.js" not in t:
            t = t.replace('<script src="auth.js"></script>', '<script src="cfg.js"></script><script src="auth.js"></script>')
            open(p, "w").write(t)

print("ALL 14 PAGES, AUTO-TOKEN REFRESH & SAFE AI READY!")
