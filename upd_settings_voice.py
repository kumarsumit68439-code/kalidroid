s = chr(47)
W = "www." + "gstatic.com"
A = f"https:{s}{s}{W}{s}firebasejs{s}10.12.2{s}firebase-app.js"
B = f"https:{s}{s}{W}{s}firebasejs{s}10.12.2{s}firebase-auth.js"

html = f'''<!DOCTYPE html><html><head><title>Settings & Voice AI</title><script src="cfg.js"></script><script src="auth.js"></script><script src="ui.js"></script><style>body{{padding:64px 14px 40px}}.row{{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}}input,select,button{{padding:10px;border-radius:6px;font-family:monospace}}input,select{{width:100%;background:#05080c;color:#00ff88;border:1px solid #333;margin:6px 0}}button{{background:var(--ac);color:#000;border:none;font-weight:bold;cursor:pointer}}b{{color:var(--ac)}}</style></head><body><h2>Settings, Voice AI & Security</h2>
<div class="card"><b>1. REALTIME VOICE AI COPILOT</b><div class="row"><button onclick="setVon('1')">VOICE AI: ON</button><button onclick="setVon('0')" style="background:#ff5555;color:#fff">VOICE AI: OFF</button></div><select id="vlang" onchange="localStorage.setItem('kd_v_lang',this.value)"><option value="hi-IN">Hindi / Hinglish (hi-IN)</option><option value="en-IN">English India (en-IN)</option><option value="en-US">English US (en-US)</option></select><select id="vsel" onchange="localStorage.setItem('kd_v_name',this.value)"><option value="">Default System Voice</option></select><button onclick="kdSpeak('Voice AI settings updated and active.')">TEST VOICE NOW</button></div>
<div class="card"><b>2. UI THEME MODE</b><div class="row"><button onclick="setMode('dark')">DARK</button><button onclick="setMode('light')">LIGHT</button><button onclick="setMode('mix')">DARK+LIGHT MIX</button></div></div>
<div class="card"><b>3. CHANGE YOUR PASSWORD</b><input id="npw" type="password" placeholder="New Password (min 6 chars)"><button id="cb">UPDATE PASSWORD</button><p id="pst" style="font-size:12px"></p></div>
<script>
vlang.value=localStorage.getItem("kd_v_lang")||"hi-IN";
function setVon(v){{localStorage.setItem("kd_v_on",v);location.reload();}}
function loadV(){{const vs=speechSynthesis.getVoices();if(vs.length)vsel.innerHTML='<option value="">Default System Voice</option>'+vs.map(v=>`<option value="${{v.name}}" ${{localStorage.getItem("kd_v_name")===v.name?"selected":""}}>${{v.name}} (${{v.lang}})</option>`).join("");}}
speechSynthesis.onvoiceschanged=loadV;loadV();
</script>
<script type="module">import{{initializeApp}}from"{A}";import{{getAuth,updatePassword,onAuthStateChanged}}from"{B}";const auth=getAuth(initializeApp(window.FB_CFG));cb.onclick=()=>onAuthStateChanged(auth,async u=>{{if(!u)return pst.textContent="Re-login first";try{{await updatePassword(u,npw.value);npw.value="";pst.textContent="Password Changed!";}}catch(e){{pst.textContent=e.message;}}}});</script></body></html>'''
open("public/settings.html", "w").write(html)
print("SETTINGS VOICE CONTROLS READY!")
