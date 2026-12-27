s = chr(47)
W = "www." + "gstatic.com"
A = f"https:{s}{s}{W}{s}firebasejs{s}10.12.2{s}firebase-app.js"
B = f"https:{s}{s}{W}{s}firebasejs{s}10.12.2{s}firebase-auth.js"

html = f'''<!DOCTYPE html><html><head><title>Settings & Locked Voice AI</title><script src="cfg.js"></script><script src="auth.js"></script><script src="ui.js"></script><script src="voice_ai.js"></script><style>body{{padding:64px 14px 40px}}.row{{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}}input,select,button{{padding:10px;border-radius:6px;font-family:monospace}}input,select{{width:100%;background:#05080c;color:#00ff88;border:1px solid #333;margin:6px 0}}button{{background:var(--ac);color:#000;border:none;font-weight:bold;cursor:pointer}}b{{color:var(--ac)}}</style></head><body><h2>Settings, Locked Voice AI & Security</h2>
<div class="card"><b>1. REALTIME VOICE AI COPILOT & LOCKED MODEL</b>
<div class="row"><button onclick="setVon('1')">VOICE AI: ON</button><button onclick="setVon('0')" style="background:#ff5555;color:#fff">VOICE AI: OFF</button></div>
<select id="vlang"><option value="hi-IN">Hindi / Hinglish (hi-IN)</option><option value="en-IN">English India (en-IN)</option><option value="en-US">English US (en-US)</option></select>
<select id="vprov" onchange="updVM()"><option value="gemini">Google Gemini</option><option value="claude">Anthropic Claude</option><option value="groq">Groq Cloud (Free)</option><option value="openrouter">OpenRouter (Free)</option><option value="huggingface">Hugging Face</option><option value="openai">ChatGPT / OpenAI</option><option value="xai">Grok (xAI)</option><option value="kimi">Kimi (Moonshot)</option></select>
<select id="vmdl"></select>
<select id="vsel"><option value="">Default System Voice</option></select>
<button onclick="lockVoice()">🔒 SAVE & LOCK VOICE AI SETTINGS</button>
<p id="vst" style="font-size:12px;color:var(--ac)"></p></div>
<div class="card"><b>2. UI THEME MODE</b><div class="row"><button onclick="setMode('dark')">DARK</button><button onclick="setMode('light')">LIGHT</button><button onclick="setMode('mix')">DARK+LIGHT MIX</button></div></div>
<div class="card"><b>3. CHANGE PASSWORD</b><input id="npw" type="password" placeholder="New Password (min 6 chars)"><button id="cb">UPDATE PASSWORD</button><p id="pst" style="font-size:12px"></p></div>
<script>
const CAT={{claude:["claude-3-5-sonnet-20241022","claude-3-5-haiku-20241022","claude-3-opus-20240229","claude-3-haiku-20240307"],gemini:["gemini-3.8-flash","gemini-3.1-flash-lite","gemini-4-argon"],groq:["llama-3.3-70b-versatile","llama-3.1-8b-instant","deepseek-r1-distill-llama-70b","mixtral-8x7b-32768","gemma2-9b-it"],openrouter:["meta-llama/llama-3.3-70b-instruct:free","deepseek/deepseek-r1:free","deepseek/deepseek-chat:free","qwen/qwen-2.5-72b-instruct:free","mistralai/mistral-7b-instruct:free"],huggingface:["meta-llama/Llama-3.2-3B-Instruct","mistralai/Mistral-7B-Instruct-v0.3","Qwen/Qwen2.5-72B-Instruct","deepseek-ai/DeepSeek-R1-Distill-Qwen-32B"],openai:["gpt-4o-mini","gpt-4o"],xai:["grok-2-latest","grok-beta"],kimi:["moonshot-v1-8k","moonshot-v1-32k"]}};
vlang.value=localStorage.getItem("kd_v_lang")||"hi-IN";
vprov.value=localStorage.getItem("kd_v_prov")||"gemini";
function updVM(){{vmdl.innerHTML=CAT[vprov.value].map(m=>`<option value="${{m}}" ${{localStorage.getItem("kd_v_mdl")===m?"selected":""}}>${{m}}</option>`).join("");}}
updVM();
function setVon(v){{localStorage.setItem("kd_v_on",v);location.reload();}}
function lockVoice(){{localStorage.setItem("kd_v_lang",vlang.value);localStorage.setItem("kd_v_prov",vprov.value);localStorage.setItem("kd_v_mdl",vmdl.value);localStorage.setItem("kd_v_name",vsel.value);vst.textContent="LOCKED: "+vprov.value+" / "+vmdl.value;if(window.kdSpeak)kdSpeak("Voice AI locked to "+vmdl.value);}}
function loadV(){{const vs=speechSynthesis.getVoices();if(vs.length)vsel.innerHTML='<option value="">Default System Voice</option>'+vs.map(v=>`<option value="${{v.name}}" ${{localStorage.getItem("kd_v_name")===v.name?"selected":""}}>${{v.name}} (${{v.lang}})</option>`).join("");}}
speechSynthesis.onvoiceschanged=loadV;loadV();
</script>
<script type="module">import{{initializeApp}}from"{A}";import{{getAuth,updatePassword,onAuthStateChanged}}from"{B}";const auth=getAuth(initializeApp(window.FB_CFG));cb.onclick=()=>onAuthStateChanged(auth,async u=>{{if(!u)return pst.textContent="Re-login first";try{{await updatePassword(u,npw.value);npw.value="";pst.textContent="Password Changed!";}}catch(e){{pst.textContent=e.message;}}}});</script></body></html>'''
open("public/settings.html", "w").write(html)
print("LOCKED SETTINGS PAGE READY!")
