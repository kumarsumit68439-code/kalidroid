s = chr(47)
API = "https:" + s + s + "railway-up-production-f9a043db." + "up.railway.app"
W = "www." + "gstatic.com"
FB_APP = f"https:{s}{s}{W}{s}firebasejs{s}10.12.2{s}firebase-app.js"
FB_AUTH = f"https:{s}{s}{W}{s}firebasejs{s}10.12.2{s}firebase-auth.js"

# 1. Zero-Expiry Live Token Fetcher in auth.js
open("public/auth.js", "w").write(f'''if(!localStorage.getItem("kd_ai_perm"))localStorage.setItem("kd_ai_perm","1");
if(!localStorage.getItem("kd_user")&&!location.pathname.endsWith("login.html")&&!location.pathname.endsWith("legal.html"))location.replace("login.html");
function logout(){{localStorage.removeItem("kd_user");localStorage.removeItem("kd_tok");location.replace("login.html");}}
let _authReady=null;
function getFreshTok(){{
  if(!_authReady)_authReady=import("{FB_APP}").then(async({{initializeApp}})=>{{const{{getAuth,onAuthStateChanged}}=await import("{FB_AUTH}");const a=getAuth(initializeApp(window.FB_CFG));return new Promise(res=>onAuthStateChanged(a,async u=>res(u?await u.getIdToken():localStorage.getItem("kd_tok"))));}});
  return _authReady;
}}
async function kdFetch(u,o={{}}){{const t=await getFreshTok();if(t)localStorage.setItem("kd_tok",t);o.headers={{...(o.headers||{{}}),"Authorization":"Bearer "+(t||"")}};return fetch(u,o);}}
''')

# 2. Add Bots & AI Agents to ui.js slidebar
ui = open("public/ui.js").read()
if "bots.html" not in ui:
    ui = ui.replace('["ai.html","02. Gemini AI Chat Studio"]', '["ai.html","02. Gemini AI Chat Studio"],["agents.html","03. AI Agents Hub & Studio"],["bots.html","04. Automation Bots & Tokens"]')
    open("public/ui.js", "w").write(ui)

# 3. Bots Management & VPS Webhook Page (bots.html)
open("public/bots.html", "w").write(f'''<!DOCTYPE html><html><head><title>Automation Bots</title><script src="cfg.js"></script><script src="auth.js"></script><script src="ui.js"></script><style>body{{padding:62px 12px 30px}}input,button{{width:100%;padding:10px;margin:5px 0;border-radius:6px;font-family:monospace;font-size:12px}}input{{background:#05080c;color:#00ff88;border:1px solid var(--ac)}}button{{background:var(--ac);color:#000;border:none;font-weight:bold;cursor:pointer}}code{{display:block;background:#000;padding:8px;border-radius:5px;color:#00ff88;word-break:break-all;margin:5px 0;font-size:11px}}</style></head><body><h2>Automation Bots (VPS / Docker / Webhook)</h2><div class="card"><b>CREATE NEW BOT</b><input id="bname" placeholder="Bot Name (e.g. SIEM-Alert-Bot)"><input id="bhook" placeholder="External Webhook URL (optional)"><button onclick="mkBot()">GENERATE BOT, CLIENT ID & TOKEN</button><small style="color:#8b949e">Client Secret is generated & locked securely inside Supabase Backend (Never exposed in browser).</small></div><div id="blist">Loading your bots...</div><script>
const API="{API}";
async function ldBots(){{
  const arr=await(await kdFetch(API+"/api/bots")).json();
  blist.innerHTML=arr.map(b=>`<div class="card"><b>🤖 ${{b.bot_name}}</b> • <span style="color:var(--ac)">${{b.status}}</span><br><small>Client ID: ${{b.client_id}}<br>Client Secret: •••••••••••••••• (Hidden in Vault)</small><code>Bot Token: ${{b.bot_token}}</code><code>VPS Webhook: POST ${{API}}/bot/trigger/${{b.bot_token}}</code><button onclick="trig('${{b.bot_token}}')" style="background:#111922;color:var(--ac);border:1px solid var(--ac)">TEST AUTO-NOTIFY</button> <button onclick="delB('${{b.bot_id}}')" style="background:#ff5555;color:#fff">DELETE BOT</button></div>`).join("")||"No bots created yet.";
}}
async function mkBot(){{if(!bname.value.trim())return;await kdFetch(API+"/api/bots",{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{name:bname.value,webhook:bhook.value}})}});bname.value="";bhook.value="";ldBots();}}
async function trig(tok){{const r=await(await fetch(API+"/bot/trigger/"+tok,{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{message:"Automated Security & Health Alert from Bot"}})}})).json();alert(r.ok?"Bot Notification Sent to SIEM & Admins!":"Failed");}}
async function delB(id){{await kdFetch(API+"/api/bots/"+id,{{method:"DELETE"}});ldBots();}}
ldBots();
</script></body></html>''')

# 4. AI Agents Creator, My Agents & Global Published Hub (agents.html)
open("public/agents.html", "w").write(f'''<!DOCTYPE html><html><head><title>AI Agents Hub</title><script src="cfg.js"></script><script src="auth.js"></script><script src="ui.js"></script><style>body{{padding:62px 12px 30px}}.row{{display:flex;gap:6px;flex-wrap:wrap}}input,textarea,button{{width:100%;padding:9px;margin:4px 0;border-radius:6px;font-family:monospace;font-size:12px}}input,textarea{{background:#05080c;color:#00ff88;border:1px solid var(--ac)}}button{{background:var(--ac);color:#000;border:none;font-weight:bold;cursor:pointer}}.tab{{flex:1;background:#111922;color:var(--ac);border:1px solid var(--ac)}}.chk{{display:flex;gap:8px;flex-wrap:wrap;font-size:11px;margin:6px 0}}#chatModal{{position:fixed;inset:54px 0 0 0;background:#04070b;z-index:99990;padding:12px;display:none;flex-direction:column}}#clog{{flex:1;background:#000;padding:10px;border:1px solid var(--ac);border-radius:8px;overflow-y:auto;white-space:pre-wrap;font-size:12px;margin:8px 0}}</style></head><body>
<div class="row" style="margin-bottom:10px"><button class="tab" onclick="showTab('pub')">🌐 GLOBAL PUBLISHED AGENTS</button><button class="tab" onclick="showTab('my')">🤖 MY AGENTS</button><button class="tab" onclick="showTab('mk')">+ CREATE AGENT</button></div>
<div id="tab_mk" class="card" style="display:none"><b>CREATE CUSTOM AI AGENT (No API Key Needed)</b><input id="aname" placeholder="Agent Name (e.g. Cyber Pentest Copilot)"><textarea id="ainst" rows="3" placeholder="System Instructions (e.g. You are a senior Kali Linux security auditor...)"></textarea><div class="chk"><label><input type="checkbox" value="read" checked style="width:auto"> Read</label><label><input type="checkbox" value="write" checked style="width:auto"> Write</label><label><input type="checkbox" value="exec" style="width:auto"> Run Cmd</label><label><input type="checkbox" value="delete" style="width:auto"> Delete</label><label><input type="checkbox" value="admin" style="width:auto"> Admin</label></div><button onclick="mkAg()">SAVE TO MY AGENTS</button></div>
<div id="tab_my" style="display:none"></div>
<div id="tab_pub"></div>
<div id="chatModal"><div class="row"><button onclick="chatModal.style.display='none'" style="background:#ff5555;color:#fff;width:90px">← BACK</button><b id="agTitle" style="flex:1;color:var(--ac);text-align:center">AGENT CHAT</b></div><div id="clog">Agent Ready (Powered by Railway Cloud AI)...</div><div class="row"><input id="aprompt" placeholder="Ask this AI agent..." onkeydown="if(event.key==='Enter')sendAg()"><button onclick="sendAg()" style="width:90px">SEND</button></div></div>
<script>
const API="{API}";let curAg=null;
function showTab(t){{["mk","my","pub"].forEach(x=>document.getElementById("tab_"+x).style.display=x===t?"block":"none");if(t==="my")ldMine();if(t==="pub")ldPub();}}
async function mkAg(){{if(!aname.value.trim())return;const perms=[...document.querySelectorAll(".chk input:checked")].map(x=>x.value);await kdFetch(API+"/api/agents",{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{name:aname.value,instructions:ainst.value,perms}})}});aname.value="";ainst.value="";showTab("my");}}
async function ldMine(){{const arr=await(await kdFetch(API+"/api/agents/mine")).json();tab_my.innerHTML=arr.map(a=>`<div class="card"><b>${{a.agent_name}}</b> • ${{a.is_published?"🌐 PUBLISHED":"🔒 PRIVATE"}}<br><small>${{a.instructions}}</small><div class="row" style="margin-top:6px"><button onclick="openAg('${{a.agent_id}}','${{a.agent_name}}')">💬 CHAT</button><button onclick="pubAg('${{a.agent_id}}',${{!a.is_published}})" style="background:#111922;color:var(--ac);border:1px solid var(--ac)">${{a.is_published?"UNPUBLISH":"PUBLISH TO HUB"}}</button><button onclick="delAg('${{a.agent_id}}')" style="background:#ff5555;color:#fff">DELETE</button></div></div>`).join("")||"No agents created yet.";}}
async function ldPub(){{const arr=await(await kdFetch(API+"/api/agents/public")).json();tab_pub.innerHTML=arr.map(a=>`<div class="card"><b>🌐 ${{a.agent_name}}</b> <small>by ${{a.owner_name}}</small><br><small>${{a.instructions}}</small><br><button onclick="openAg('${{a.agent_id}}','${{a.agent_name}}')" style="margin-top:6px">💬 CHAT WITH AGENT</button></div>`).join("")||"No published agents yet. Create & publish one!";}}
async function pubAg(id,st){{await kdFetch(API+"/api/agents/"+id+"/publish",{{method:"PATCH",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{publish:st}})}});ldMine();}}
async function delAg(id){{await kdFetch(API+"/api/agents/"+id,{{method:"DELETE"}});ldMine();}}
function openAg(id,name){{curAg=id;agTitle.textContent=name;clog.textContent="Connected to "+name+" (Direct Railway AI Engine)...";chatModal.style.display="flex";}}
async function sendAg(){{const q=aprompt.value.trim();if(!q||!curAg)return;aprompt.value="";clog.textContent+="\\n\\n> YOU: "+q;const d=await(await kdFetch(API+"/api/agent/chat",{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{agent_id:curAg,prompt:q}})}})).json();const txt=d.candidates?.[0]?.content?.parts?.[0]?.text||d.error?.message||d.error||JSON.stringify(d);clog.textContent+="\\nAGENT: "+txt;clog.scrollTop=clog.scrollHeight;}}
showTab("pub");
</script></body></html>''')
print("ZERO-EXPIRY AUTH, BOTS & GLOBAL AI AGENTS HUB READY!")
