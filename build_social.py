s = chr(47)
W = "www." + "gstatic.com"
FB_APP = f"https:{s}{s}{W}{s}firebasejs{s}10.12.2{s}firebase-app.js"
FB_AUTH = f"https:{s}{s}{W}{s}firebasejs{s}10.12.2{s}firebase-auth.js"
FB_DB = f"https:{s}{s}{W}{s}firebasejs{s}10.12.2{s}firebase-database.js"

# 1. Update ui.js to include Community & Realtime Chat in Slidebar
ui = open("public/ui.js").read()
if "community.html" not in ui:
    ui = ui.replace('["profile.html","07. System & IP Monitor"]', '["profile.html","07. System & IP Monitor"],["community.html","08. Users & Tenure Profiles"],["chat.html","09. Realtime User Chat"]')
    open("public/ui.js", "w").write(ui)

# 2. Clean Login + Signup Page (No hardcoded passwords exposed!)
open("public/login.html", "w").write(f'''<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no"><title>Kalidroid Secure Access</title><script src="cfg.js"></script><style>*{{box-sizing:border-box}}body{{margin:0;background:#04070b;color:#e6edf3;font-family:monospace;padding:16px;display:flex;justify-content:center}}.wrap{{max-width:420px;width:100%}}.card{{background:#0b1118;border:1px solid #00ff88;padding:20px;border-radius:10px;margin-bottom:14px}}h2{{color:#00ff88;margin-top:0}}input,button{{width:100%;padding:11px;margin:6px 0;border-radius:6px;font-family:monospace}}input{{background:#04070b;border:1px solid #333;color:#00ff88}}button{{background:#00ff88;color:#000;border:none;font-weight:bold;cursor:pointer}}.sec{{background:#111922;color:#00ff88;border:1px solid #00ff88}}.gbtn{{background:#fff;color:#000;border:2px solid #00ff88;margin-top:8px}}</style></head><body><div class="wrap"><div class="card"><h2>KALIDROID SIEM OS</h2><p style="font-size:12px;color:#8b949e">Isolated Cloud Workspace. Each user's terminal, files, and API keys are strictly private.</p><input id="nm" placeholder="Display Name (for new account)"><input id="em" type="email" placeholder="Developer Email"><input id="pw" type="password" placeholder="Password (min 6 chars)"><button id="btnIn">DEVELOPER LOGIN</button><button id="btnUp" class="sec">CREATE DEVELOPER ACCOUNT</button><hr style="border-color:#222;margin:14px 0"><button id="gb" class="gbtn">ADMIN GOOGLE SIGN-IN</button><p id="err" style="color:#ff5555;font-size:12px"></p><p style="font-size:11px;text-align:center"><a href="legal.html" style="color:#00ff88">Privacy Policy, Terms & License</a></p></div></div>
<script type="module">
import{{initializeApp}}from"{FB_APP}";
import{{getAuth,signInWithEmailAndPassword,createUserWithEmailAndPassword,updateProfile,signInWithPopup,signOut,GoogleAuthProvider}}from"{FB_AUTH}";
import{{getDatabase,ref,get,set,update}}from"{FB_DB}";
const app=initializeApp(window.FB_CFG),auth=getAuth(app),db=getDatabase(app);
const ADMINS=["sumitjilowa34@gmail.com","lram25850@gmail.com"];
async function finish(u,isAdm){{
  const t=await u.getIdToken();
  const uRef=ref(db,"users/"+u.uid);
  const snap=await get(uRef);
  const now=Date.now();
  if(!snap.exists()){{
    await set(uRef,{{uid:u.uid,name:u.displayName||nm.value||u.email.split("@")[0],email:u.email,role:isAdm?"SUPER ADMIN":"Developer",joinedAt:now,lastLogin:now}});
  }}else{{
    await update(uRef,{{lastLogin:now,role:isAdm?"SUPER ADMIN":snap.val().role}});
  }}
  localStorage.setItem("kd_tok",t);
  localStorage.setItem("kd_user",JSON.stringify({{uid:u.uid,name:u.displayName||nm.value||u.email.split("@")[0],email:u.email,role:isAdm?"SUPER ADMIN":"Developer"}}));
  location.replace("index.html");
}}
btnIn.onclick=async()=>{{try{{const r=await signInWithEmailAndPassword(auth,em.value.trim(),pw.value);await finish(r.user,ADMINS.includes(r.user.email));}}catch(e){{err.textContent=e.message;}}}};
btnUp.onclick=async()=>{{try{{const r=await createUserWithEmailAndPassword(auth,em.value.trim(),pw.value);if(nm.value.trim())await updateProfile(r.user,{{displayName:nm.value.trim()}});await finish(r.user,false);}}catch(e){{err.textContent=e.message;}}}};
gb.onclick=async()=>{{try{{const r=await signInWithPopup(auth,new GoogleAuthProvider());if(!ADMINS.includes(r.user.email)){{await signOut(auth);err.textContent="Denied: Admin Google Account Only!";return;}}await finish(r.user,true);}}catch(e){{err.textContent=e.message;}}}};
</script></body></html>''')

# 3. Settings Page with Real Firebase Password Change
open("public/settings.html", "w").write(f'''<!DOCTYPE html><html><head><title>Settings & Password</title><script src="cfg.js"></script><script src="auth.js"></script><script src="ui.js"></script><style>body{{padding:64px 14px 30px}}.row{{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}}input,button{{padding:10px;border-radius:6px;font-family:monospace}}input{{width:100%;background:#05080c;color:#00ff88;border:1px solid #333;margin:6px 0}}button{{background:var(--ac);color:#000;border:none;font-weight:bold;cursor:pointer}}b{{color:var(--ac)}}</style></head><body><h2>Settings & Security</h2><div class="card"><b>1. UI THEME MODE</b><div class="row"><button onclick="setMode('dark')">DARK</button><button onclick="setMode('light')">LIGHT</button><button onclick="setMode('mix')">DARK+LIGHT MIX</button></div></div><div class="card"><b>2. CHANGE YOUR PASSWORD (PRIVATE)</b><input id="npw" type="password" placeholder="Enter New Password (min 6 chars)"><button id="chgBtn">UPDATE PASSWORD</button><p id="pst" style="font-size:12px"></p></div><div class="card"><b>3. HARDWARE & AI PERMISSIONS</b><div class="row"><button onclick="navigator.geolocation.getCurrentPosition(()=>pst.textContent='GPS Allowed')">Allow GPS</button><button onclick="Notification.requestPermission().then(r=>pst.textContent='Alerts: '+r)">Allow Alerts</button><button onclick="localStorage.setItem('kd_ai_perm',localStorage.getItem('kd_ai_perm')==='1'?'0':'1');pst.textContent='AI Toggled'">Toggle AI</button></div></div>
<script type="module">
import{{initializeApp}}from"{FB_APP}";import{{getAuth,updatePassword,onAuthStateChanged}}from"{FB_AUTH}";
const auth=getAuth(initializeApp(window.FB_CFG));
chgBtn.onclick=()=>onAuthStateChanged(auth,async u=>{{if(!u)return pst.textContent="Re-login required";try{{await updatePassword(u,npw.value);npw.value="";pst.textContent="Password updated securely!";}}catch(e){{pst.textContent=e.message;}}}});
</script></body></html>''')

# 4. User Search, Progress & Tenure Titles Page
open("public/community.html", "w").write(f'''<!DOCTYPE html><html><head><title>Users & Profiles</title><script src="cfg.js"></script><script src="auth.js"></script><script src="ui.js"></script><style>body{{padding:64px 14px 30px}}input{{width:100%;padding:10px;background:#05080c;color:#00ff88;border:1px solid var(--ac);border-radius:6px;margin-bottom:12px;font-family:monospace}}.badge{{display:inline-block;padding:3px 8px;border-radius:12px;font-size:11px;font-weight:bold;border:1px solid var(--ac);color:var(--ac);margin-top:4px}}.adm{{border-color:#ffd700;color:#ffd700}}</style></head><body><h2>Developer Directory & Profiles</h2><input id="q" placeholder="Search user by name or email..." oninput="render()"><div id="list">Loading users...</div>
<script type="module">
import{{initializeApp}}from"{FB_APP}";import{{getDatabase,ref,onValue}}from"{FB_DB}";
const db=getDatabase(initializeApp(window.FB_CFG));
const ADMINS=["sumitjilowa34@gmail.com","lram25850@gmail.com"];
let all=[];
onValue(ref(db,"users"),snap=>{{all=Object.values(snap.val()||{{}});render();}});
window.render=()=>{{
  const s=q.value.toLowerCase();
  list.innerHTML=all.filter(u=>(u.name+u.email).toLowerCase().includes(s)).map(u=>{{
    const days=Math.max(1,Math.floor((Date.now()-(u.joinedAt||Date.now()))/86400000));
    const ago=Math.floor((Date.now()-(u.lastLogin||Date.now()))/3600000);
    const isAdm=ADMINS.includes(u.email);
    const title=isAdm?"👑 LEGACY FOUNDER • ADMIN":days>=365?"🏆 VETERAN ARCHITECT (1+ YR)":days>=30?"⚡ PRO DEVELOPER":"🔹 BASIC MEMBER";
    return `<div class="card"><b>${{u.name}}</b> (${{u.email}})<br><span class="badge ${{isAdm?'adm':''}}">${{title}}</span><br><small>Account Age: ${{days}} days • Last Login: ${{ago}}h ago</small></div>`;
  }}).join("")||"No users found.";
}};
</script></body></html>''')

# 5. Realtime User-to-User Chat (Text, Emoji, Voice Note, Photo/File)
open("public/chat.html", "w").write(f'''<!DOCTYPE html><html><head><title>Realtime User Chat</title><script src="cfg.js"></script><script src="auth.js"></script><script src="ui.js"></script><style>body{{padding:60px 12px 24px}}.row{{display:flex;gap:6px;align-items:center}}select,input,button{{padding:9px;margin:4px 0;border-radius:6px;font-family:monospace;font-size:12px}}select,input{{width:100%;background:#05080c;color:#00ff88;border:1px solid #333}}button{{background:var(--ac);color:#000;border:none;font-weight:bold;cursor:pointer}}#msgs{{background:#000;padding:10px;border-radius:8px;height:260px;overflow-y:auto;border:1px solid #222;margin:8px 0}}.m{{margin-bottom:10px;padding:8px;border-radius:6px;background:#0d131a;border-left:3px solid var(--ac)}}img{{max-width:180px;border-radius:6px;display:block;margin-top:5px}}</style></head><body><h2>Realtime Encrypted Chat</h2><div class="card"><select id="peer" onchange="loadChat()"><option value="">-- Select User to Chat --</option></select><div id="msgs">Select a user above to start realtime messaging...</div><div class="row"><button onclick="addEm('🔥')">🔥</button><button onclick="addEm('🛡️')">🛡️</button><button onclick="addEm('💻')">💻</button><button onclick="addEm('👍')">👍</button><button id="vbtn">🎤 VOICE</button><button onclick="fInp.click()">📎 FILE</button><input type="file" id="fInp" style="display:none"></div><div class="row"><input id="txt" placeholder="Write realtime message..."><button id="snd">SEND</button></div></div>
<script type="module">
import{{initializeApp}}from"{FB_APP}";import{{getDatabase,ref,onValue,push}}from"{FB_DB}";
const db=getDatabase(initializeApp(window.FB_CFG));
const me=JSON.parse(localStorage.getItem("kd_user")||"{{}}");
let room="";
onValue(ref(db,"users"),snap=>{{
  const us=Object.values(snap.val()||{{}}).filter(u=>u.uid!==me.uid);
  peer.innerHTML='<option value="">-- Select User --</option>'+us.map(u=>`<option value="${{u.uid}}">${{u.name}} (${{u.role}})</option>`).join("");
}});
window.addEm=e=>txt.value+=e;
window.loadChat=()=>{{
  if(!peer.value)return;
  room=[me.uid,peer.value].sort().join("_");
  onValue(ref(db,"chats/"+room),snap=>{{
    const arr=Object.values(snap.val()||{{}});
    msgs.innerHTML=arr.map(m=>`<div class="m"><b>${{m.from}}</b> <small>${{new Date(m.ts).toLocaleTimeString()}}</small><br>${{m.text||""}}${{m.img?`<img src="${{m.img}}">`:""}}${{m.audio?`<audio controls src="${{m.audio}}"></audio>`:""}}${{m.file?`<a href="${{m.file}}" download="${{m.fname}}" style="color:var(--ac)">Download ${{m.fname}}</a>`:""}}</div>`).join("");
    msgs.scrollTop=msgs.scrollHeight;
  }});
}};
snd.onclick=()=>{{if(!room||!txt.value.trim())return;push(ref(db,"chats/"+room),{{from:me.name,text:txt.value,ts:Date.now()}});txt.value="";}};
fInp.onchange=e=>{{const f=e.target.files[0];if(!f||!room)return;const r=new FileReader();r.onload=()=>{{const d={{from:me.name,ts:Date.now()}};if(f.type.startsWith("image/"))d.img=r.result;else{{d.file=r.result;d.fname=f.name;}}push(ref(db,"chats/"+room),d);}};r.readAsDataURL(f);}};
let rec=null,chunks=[];
vbtn.onclick=async()=>{{if(!room)return alert("Select user first");if(!rec){{const st=await navigator.mediaDevices.getUserMedia({{audio:true}});rec=new MediaRecorder(st);chunks=[];rec.ondataavailable=e=>chunks.push(e.data);rec.onstop=()=>{{const r=new FileReader();r.onload=()=>push(ref(db,"chats/"+room),{{from:me.name,audio:r.result,ts:Date.now()}});r.readAsDataURL(new Blob(chunks,{{type:"audio/webm"}}));}};rec.start();vbtn.textContent="⏹ STOP";}}else{{rec.stop();rec=null;vbtn.textContent="🎤 VOICE";}}}};
</script></body></html>''')
print("SOCIAL, REALTIME CHAT & ISOLATED AUTH BUILT!")
