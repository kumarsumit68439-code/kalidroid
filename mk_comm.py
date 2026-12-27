s = chr(47)
W = "www." + "gstatic.com"
A = f"https:{s}{s}{W}{s}firebasejs{s}10.12.2{s}firebase-app.js"
C = f"https:{s}{s}{W}{s}firebasejs{s}10.12.2{s}firebase-database.js"

html = f'''<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,minimum-scale=1,user-scalable=no"><title>Users & Profiles</title><script src="cfg.js"></script><script src="auth.js"></script><script src="ui.js"></script><style>body{{padding:62px 12px 30px;overflow-x:hidden}}input,button{{padding:10px;border-radius:6px;font-family:monospace;font-size:12px}}input{{width:100%;background:#05080c;color:#00ff88;border:1px solid var(--ac);margin-bottom:10px}}button{{background:var(--ac);color:#000;border:none;font-weight:bold;cursor:pointer;margin-top:6px}}.badge{{display:inline-block;padding:3px 9px;border-radius:12px;font-size:11px;font-weight:bold;border:1px solid var(--ac);color:var(--ac);margin:4px 0}}.adm{{border-color:#ffd700;color:#ffd700}}#pModal{{position:fixed;inset:52px 0 0 0;background:rgba(4,7,11,.97);z-index:99990;padding:16px;display:none;overflow-y:auto}}</style></head><body>
<div class="card" id="myCard">Loading My Profile...</div>
<input id="q" placeholder="Search any user or admin by name or email..." oninput="render()">
<div id="list">Loading directory...</div>
<div id="pModal"></div>
<script type="module">
import{{initializeApp}}from"{A}";import{{getDatabase,ref,onValue}}from"{C}";
const db=getDatabase(initializeApp(window.FB_CFG)),me=JSON.parse(localStorage.getItem("kd_user")||"{{}}");
const ADM=["sumitjilowa34@gmail.com","lram25850@gmail.com"];
let all=[];
function getInfo(u){{
  const d=Math.max(1,Math.floor((Date.now()-(u.joinedAt||Date.now()))/86400000));
  const isA=ADM.includes(u.email);
  const ti=isA?"👑 LEGACY FOUNDER • ADMIN":d>=365?"🏆 VETERAN (1+ YR)":d>=30?"⚡ PRO DEVELOPER":"🔹 BASIC MEMBER";
  return {{d,isA,ti}};
}}
onValue(ref(db,"users"),sn=>{{
  all=Object.values(sn.val()||{{}});
  const self=all.find(x=>x.uid===me.uid)||me;
  const inf=getInfo(self);
  myCard.innerHTML=`<small style="color:var(--ac)">MY OWN PROFILE</small><br><b>${{self.name}}</b> (${{self.email}})<br><span class="badge ${{inf.isA?'adm':''}}">${{inf.ti}}</span><br><small>Account Age: ${{inf.d}} days • Status: Online</small>`;
  render();
}});
window.render=()=>{{
  const f=q.value.toLowerCase();
  list.innerHTML=all.filter(u=>(u.name+u.email).toLowerCase().includes(f)).map(u=>{{
    const inf=getInfo(u);
    return `<div class="card"><b>${{u.name}}</b> (${{u.email}})<br><span class="badge ${{inf.isA?'adm':''}}">${{inf.ti}}</span><br><button onclick="openProf('${{u.uid}}')">CHECK PROFILE</button> ${{u.uid!==me.uid?`<button onclick="location.href='chat.html?to=${{u.uid}}'" style="background:#111922;color:var(--ac);border:1px solid var(--ac)">💬 MESSAGE</button>`:""}}</div>`;
  }}).join("")||"No matching users.";
}};
window.openProf=uid=>{{
  const u=all.find(x=>x.uid===uid);if(!u)return;
  const inf=getInfo(u);
  const last=u.lastLogin?new Date(u.lastLogin).toLocaleString():"Recently";
  pModal.style.display="block";
  pModal.innerHTML=`<div class="card"><button onclick="pModal.style.display='none'" style="background:#ff5555;color:#fff;margin-bottom:10px">← BACK TO DIRECTORY</button><h2>${{u.name}}</h2><span class="badge ${{inf.isA?'adm':''}}">${{inf.ti}}</span><p><b>Email:</b> ${{u.email}}<br><b>Role:</b> ${{u.role}}<br><b>Account Age:</b> ${{inf.d}} days<br><b>Last Active:</b> ${{last}}</p>${{u.uid!==me.uid?`<button onclick="location.href='chat.html?to=${{u.uid}}'">💬 OPEN DIRECT MESSAGE CHAT</button>`:`<b style="color:var(--ac)">This is your own profile</b>`}}</div>`;
}};
</script></body></html>'''
open("public/community.html", "w").write(html)
print("COMMUNITY.HTML READY!")
