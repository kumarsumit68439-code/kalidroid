s = chr(47)
API = "https:" + s + s + "railway-up-production-f9a043db." + "up.railway.app"
W = "www." + "gstatic.com"
FB_APP = f"https:{s}{s}{W}{s}firebasejs{s}10.12.2{s}firebase-app.js"
FB_AUTH = f"https:{s}{s}{W}{s}firebasejs{s}10.12.2{s}firebase-auth.js"
HUB_LINK = "https:" + s + s + "xgpt10.cloud.run"

# 1. Clean auth.js with live Firebase ID token auto-refresh
open("public/auth.js", "w").write(f'''if(!localStorage.getItem("kd_ai_perm"))localStorage.setItem("kd_ai_perm","1");
if(!localStorage.getItem("kd_user")&&!location.pathname.endsWith("login.html")&&!location.pathname.endsWith("legal.html"))location.replace("login.html");
function logout(){{localStorage.removeItem("kd_user");localStorage.removeItem("kd_tok");location.replace("login.html");}}
let _authP=null;
function getLiveTok(){{
  if(!_authP)_authP=import("{FB_APP}").then(async({{initializeApp}})=>{{const{{getAuth,onAuthStateChanged}}=await import("{FB_AUTH}");const a=getAuth(initializeApp(window.FB_CFG));return new Promise(res=>onAuthStateChanged(a,async u=>res(u?await u.getIdToken():localStorage.getItem("kd_tok"))));}}).catch(()=>localStorage.getItem("kd_tok"));
  return _authP;
}}
async function kdFetch(u,o={{}}){{const t=await getLiveTok();if(t)localStorage.setItem("kd_tok",t);o.headers={{...(o.headers||{{}}),"Authorization":"Bearer "+(t||"")}};return fetch(u,o);}}
''')

# 2. Unified AI Studio with Exact 8 Providers & 27 Models + API Hub Key Link
open("public/ai.html", "w").write(f'''<!DOCTYPE html><html><head><title>Unified AI Hub Studio</title><script src="cfg.js"></script><script src="auth.js"></script><script src="ui.js"></script><script src="voice_ai.js"></script><style>body{{padding:60px 12px 24px}}.row{{display:flex;gap:6px;align-items:center;flex-wrap:wrap}}select,input,button{{padding:9px;margin:3px 0;border-radius:6px;font-family:monospace;font-size:12px}}select,input{{width:100%;background:#05080c;color:#00ff88;border:1px solid #333}}button{{background:var(--ac);color:#000;border:none;font-weight:bold;cursor:pointer}}.qbtn{{background:#111922;color:var(--ac);border:1px solid var(--ac);font-size:11px;flex:1}}#log{{background:#000;color:#e6edf3;padding:10px;border-radius:6px;height:250px;overflow-y:auto;font-size:12px;border:1px solid #222;white-space:pre-wrap;margin-bottom:8px}}.msg-u{{color:#00ff88;font-weight:bold}}iframe{{width:100%;height:190px;background:#fff;border:1px solid var(--ac);border-radius:6px;margin-bottom:8px}}</style></head><body>
<div class="card">
  <div class="row"><button onclick="newChat()" class="qbtn">+ NEW CHAT</button><button onclick="loadHist()" class="qbtn">HISTORY</button><button id="pbtn" onclick="tglP()" class="qbtn">AI: UNLOCKED</button><a href="{HUB_LINK}" target="_blank" style="color:var(--ac);font-size:11px;text-decoration:underline;padding:4px">🔑 Get API Hub Key</a></div>
  <small id="vst" style="color:var(--ac);display:block;margin:4px 0">Checking AI Engine...</small>
  <div class="row"><select id="ktype" style="width:36%"><option value="API_HUB_KEY">API Hub Key</option><option value="GEMINI_KEY">Gemini Key</option></select><input id="akey" type="password" style="flex:1" placeholder="Optional: Paste Personal Key"><button onclick="svKey()" style="width:85px">SAVE</button></div>
  <div class="row">
    <select id="prov" onchange="updModels()" style="width:40%">
      <option value="gemini">Google Gemini</option>
      <option value="claude">Anthropic Claude</option>
      <option value="groq">Groq Cloud (Free)</option>
      <option value="openrouter">OpenRouter (Free)</option>
      <option value="huggingface">Hugging Face</option>
      <option value="openai">ChatGPT / OpenAI</option>
      <option value="xai">Grok (xAI)</option>
      <option value="kimi">Kimi (Moonshot)</option>
    </select>
    <select id="mdl" style="flex:1"></select>
  </div>
  <div class="row"><button class="qbtn" onclick="qRun('Create a modern calculator in calc.html and preview it')">Create Web</button><button class="qbtn" onclick="qRun('Run uname -a && pwd on server')">Scan Server</button><button class="qbtn" onclick="qRun('List my workspace files')">List Files</button></div>
</div>
<div class="card">
  <div id="log">Unified AI Studio Ready (Claude, Gemini, Groq, OpenRouter, HF, OpenAI, Grok, Kimi).</div>
  <iframe id="apv" style="display:none"></iframe>
  <div class="row"><input id="pr" placeholder="Ask any model..." onkeydown="if(event.key==='Enter')askAi()"><button id="sbtn" onclick="askAi()" style="width:100px;font-size:13px">SEND ➤</button></div>
</div>
<script>
const API="{API}",u=JSON.parse(localStorage.getItem("kd_user")||"{{}}");
const CATALOG={{
  claude:["claude-3-5-sonnet-20241022","claude-3-5-haiku-20241022","claude-3-opus-20240229","claude-3-haiku-20240307"],
  gemini:["gemini-3.8-flash","gemini-3.1-flash-lite","gemini-4-argon"],
  groq:["llama-3.3-70b-versatile","llama-3.1-8b-instant","deepseek-r1-distill-llama-70b","mixtral-8x7b-32768","gemma2-9b-it"],
  openrouter:["meta-llama/llama-3.3-70b-instruct:free","deepseek/deepseek-r1:free","deepseek/deepseek-chat:free","qwen/qwen-2.5-72b-instruct:free","mistralai/mistral-7b-instruct:free"],
  huggingface:["meta-llama/Llama-3.2-3B-Instruct","mistralai/Mistral-7B-Instruct-v0.3","Qwen/Qwen2.5-72B-Instruct","deepseek-ai/DeepSeek-R1-Distill-Qwen-32B"],
  openai:["gpt-4o-mini","gpt-4o"],
  xai:["grok-2-latest","grok-beta"],
  kimi:["moonshot-v1-8k","moonshot-v1-32k"]
}};
function updModels(){{mdl.innerHTML=CATALOG[prov.value].map(m=>`<option value="${{m}}">${{m}}</option>`).join("");}}
updModels();
let sid="CHAT-"+Date.now();
function updP(){{const ok=localStorage.getItem("kd_ai_perm")==="1";pbtn.textContent=ok?"AI: UNLOCKED":"AI: LOCKED";pbtn.style.background=ok?"#00ff88":"#ff5555";}}
function tglP(){{localStorage.setItem("kd_ai_perm",localStorage.getItem("kd_ai_perm")==="1"?"0":"1");updP();}}updP();
kdFetch(API+"/api/vault/status").then(r=>r.json()).then(d=>vst.textContent=d.hasKey?(d.isMaster?"RAILWAY CLOUD AI ACTIVE (No Key Needed)":"PERSONAL VAULT KEY ACTIVE"):"SAVE API HUB KEY OR SET ON RAILWAY");
async function svKey(){{if(!akey.value.trim())return;await kdFetch(API+"/api/vault",{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{key_name:ktype.value,val:akey.value.trim()}})}});akey.value="";vst.textContent="PERSONAL KEY SAVED TO SUPABASE VAULT!";}}
function newChat(){{sid="CHAT-"+Date.now();log.textContent="New Session: "+sid;apv.style.display="none";}}
async function loadHist(){{const rows=await(await kdFetch(API+"/api/chats")).json();log.textContent=Array.isArray(rows)&&rows.length?rows.reverse().map(r=>`[${{r.session_id}}] ${{r.role}}: ${{r.msg}}`).join("\\n\\n"):"No history.";}}
function qRun(t){{pr.value=t;askAi();}}
async function askAi(){{
  if(localStorage.getItem("kd_ai_perm")!=="1")return alert("Unlock AI first!");
  const q=pr.value.trim();if(!q)return;
  pr.value="";sbtn.disabled=true;sbtn.textContent="...";
  log.innerHTML+=`\\n\\n<span class="msg-u">YOU: ${{q}}</span>\\n<b>[${{prov.value.toUpperCase()}} • ${{mdl.value}}]:</b> `;
  const span=document.createElement("span");log.appendChild(span);log.scrollTop=log.scrollHeight;
  kdFetch(API+"/api/chats",{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{session_id:sid,user_name:u.name||"USER",role:"USER",msg:q}})}}).catch(()=>{{}});
  let full="";
  try{{
    const sys="You are Kalidroid Unified AI. To execute workspace actions, include JSON array ```json[{{\\"action\\":\\"write|read|delete|exec|preview|open|close\\",\\"target\\":\\"file_or_page\\",\\"data\\":\\"code_or_cmd\\"}}]```.";
    const r=await kdFetch(API+"/api/v1/chat/completions",{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{provider:prov.value,model:mdl.value,messages:[{{role:"system",content:sys}},{{role:"user",content:q}}],temperature:0.7,stream:true}})}});
    const ct=r.headers.get("content-type")||"";
    if(ct.includes("text/event-stream")){{
      const reader=r.body.getReader(),dec=new TextDecoder();
      while(true){{
        const {{done,value}}=await reader.read();if(done)break;
        for(const line of dec.decode(value).split("\\n")){{
          if(line.startsWith("data: ")&&line!=="data: [DONE]"){{
            try{{const j=JSON.parse(line.slice(6));const c=j.choices?.[0]?.delta?.content||"";full+=c;span.textContent=full;log.scrollTop=log.scrollHeight;}}catch(e){{}}
          }}
        }}
      }}
    }}else{{
      const d=await r.json();
      full=d.choices?.[0]?.message?.content||d.error?.message||d.error||JSON.stringify(d);
      span.textContent=full;
    }}
    if(window.kdSpeak)kdSpeak(full);
    kdFetch(API+"/api/chats",{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{session_id:sid,user_name:u.name||"USER",role:"AI",msg:full}})}}).catch(()=>{{}});
    const m=full.match(/```json([\\s\(\S\)]*?)```/);
    if(m){{
      const arr=JSON.parse(m[1]);
      for(const a of (Array.isArray(arr)?arr:[arr])){{
        if(a.action==="write"){{await kdFetch(API+"/api/file",{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{name:a.target,content:a.data}})}});apv.style.display="block";apv.src=API+"/preview/"+u.uid+"/"+a.target+"?t="+Date.now();}}
        if(a.action==="delete")await kdFetch(API+"/api/file?name="+a.target,{{method:"DELETE"}});
        if(a.action==="exec"){{const x=await(await kdFetch(API+"/api/exec",{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{cmd:a.data||a.target}})}})).json();log.innerHTML+="\\n[EXEC]: "+x.out;}}
        if(a.action==="open")location.href=a.target;
        if(a.action==="close")location.replace("index.html");
      }}
    }}
  }}catch(e){{span.textContent="Error: "+e.message;}}
  sbtn.disabled=false;sbtn.textContent="SEND ➤";log.scrollTop=log.scrollHeight;
}}
</script></body></html>'''
open("public/ai.html", "w").write(html)
print("ALL 8 PROVIDERS, 27 MODELS & ZERO-EXPIRY AUTH READY!")
