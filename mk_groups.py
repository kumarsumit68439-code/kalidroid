s = chr(47)
W = "www." + "gstatic.com"
A = f"https:{s}{s}{W}{s}firebasejs{s}10.12.2{s}firebase-app.js"
C = f"https:{s}{s}{W}{s}firebasejs{s}10.12.2{s}firebase-database.js"

html = f'''<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,minimum-scale=1,user-scalable=no"><title>Realtime Groups</title><script src="cfg.js"></script><script src="auth.js"></script><script src="ui.js"></script><style>*{{box-sizing:border-box}}html,body{{margin:0;padding:0;width:100%;height:100%;overflow-x:hidden}}body{{padding:60px 10px 20px}}.row{{display:flex;gap:6px;align-items:center}}input,button{{padding:9px;border-radius:6px;font-family:monospace;font-size:12px}}input{{width:100%;background:#05080c;color:#00ff88;border:1px solid var(--ac)}}button{{background:var(--ac);color:#000;border:none;font-weight:bold;cursor:pointer}}#roomBox{{display:none;flex-direction:column;height:calc(100dvh - 70px)}}#roomBox.fs{{position:fixed;inset:0;height:100dvh;z-index:100000;background:#04070b;padding:10px}}#gmsgs{{flex:1;background:#000;padding:10px;border-radius:8px;overflow-y:auto;-webkit-overflow-scrolling:touch;border:1px solid var(--ac);margin:6px 0}}.m{{margin-bottom:8px;padding:8px;border-radius:6px;background:#0d131a;border-left:3px solid var(--ac)}}.del{{background:#ff5555;color:#fff;padding:2px 6px;font-size:10px;float:right;border-radius:4px}}#memBox{{background:#0b1118;border:1px solid var(--ac);padding:8px;border-radius:6px;max-height:130px;overflow-y:auto;display:none;margin-bottom:6px;font-size:11px}}img{{max-width:170px;border-radius:6px;display:block;margin-top:5px}}</style></head><body>
<div id="lobby">
  <div class="card"><b>CREATE NEW PUBLIC GROUP</b><div class="row" style="margin-top:6px"><input id="gname" placeholder="Group Name (e.g. Cyber Hunters)"><button onclick="mkGrp()" style="width:110px">CREATE</button></div></div>
  <h3>ALL LIVE GROUPS (PUBLIC)</h3>
  <div id="glist">Loading groups...</div>
</div>
<div id="roomBox">
  <div class="row"><button onclick="leaveView()" style="background:#ff5555;color:#fff">← BACK</button><b id="rTitle" style="flex:1;color:var(--ac);text-align:center">GROUP</b><button onclick="memBox.style.display=memBox.style.display==='block'?'none':'block'">👥 MEMBERS</button><button onclick="roomBox.classList.toggle('fs')">⛶ FULL</button></div>
  <div id="memBox"></div>
  <div id="gmsgs"></div>
  <div class="row"><button onclick="gtxt.value+='🔥'">🔥</button><button onclick="gtxt.value+='🛡️'">🛡️</button><button onclick="gtxt.value+='🚀'">🚀</button><button id="gvb">🎤</button><button onclick="gfi.click()">📎</button><input type="file" id="gfi" style="display:none"></div>
  <div class="row" style="margin-top:4px"><input id="gtxt" placeholder="Group message..." onkeydown="if(event.key==='Enter')gsnd.click()"><button id="gsnd" style="width:90px">SEND</button></div>
</div>
<script type="module">
import{{initializeApp}}from"{A}";import{{getDatabase,ref,onValue,push,set,update,remove}}from"{C}";
const db=getDatabase(initializeApp(window.FB_CFG)),me=JSON.parse(localStorage.getItem("kd_user")||"{{}}");
let curG=null,groups={{}};
onValue(ref(db,"groups"),sn=>{{
  groups=sn.val()||{{}};
  glist.innerHTML=Object.entries(groups).map(([id,g])=>{{
    const mc=Object.keys(g.members||{{}}).length;
    return `<div class="card"><b>${{g.name}}</b><br><small>Admin: ${{g.adminName}} • Members: ${{mc}}</small><br><button onclick="joinOpen('${{id}}')" style="margin-top:6px">JOIN & OPEN GROUP</button></div>`;
  }}).join("")||"No groups created yet. Create the first one above!";
  if(curG&&groups[curG])renderRoom();
}});
window.mkGrp=async()=>{{
  if(!gname.value.trim())return;
  const r=push(ref(db,"groups"));
  await set(r,{{name:gname.value.trim(),adminUid:me.uid,adminName:me.name,members:{{[me.uid]:{{uid:me.uid,name:me.name,email:me.email}}}}}});
  gname.value="";joinOpen(r.key);
}};
window.joinOpen=async id=>{{
  curG=id;
  await update(ref(db,"groups/"+id+"/members/"+me.uid),{{uid:me.uid,name:me.name,email:me.email}});
  lobby.style.display="none";roomBox.style.display="flex";
  renderRoom();
}};
window.leaveView=()=>{{curG=null;roomBox.classList.remove("fs");roomBox.style.display="none";lobby.style.display="block";}};
function renderRoom(){{
  const g=groups[curG];if(!g)return;
  const isAdm=g.adminUid===me.uid;
  rTitle.textContent=g.name+(isAdm?" (ADMIN)":"");
  const mems=Object.values(g.members||{{}});
  memBox.innerHTML="<b>GROUP MEMBERS ("+mems.length+")</b><br>"+mems.map(m=>`${{m.name}} ${{m.uid===g.adminUid?"👑 [ADMIN]":(isAdm?`<button onclick="mkAdm('${{m.uid}}','${{m.name}}')" style="padding:2px 6px;font-size:10px;margin-left:6px">Transfer Admin</button>`:"")}}`).join("<br>");
  const ms=g.messages||{{}};
  gmsgs.innerHTML=Object.entries(ms).map(([k,m])=>{{
    const isMe=m.senderUid===me.uid;
    return `<div class="m"><b>${{m.from}}</b> <small>${{new Date(m.ts).toLocaleTimeString()}}</small>${{isMe?`<button class="del" onclick="gunsend('${{k}}')">🗑 Unsend</button>`:""}}<br>${{m.text||""}}${{m.img?`<img src="${{m.img}}">`:""}}${{m.audio?`<audio controls src="${{m.audio}}"></audio>`:""}}${{m.file?`<a href="${{m.file}}" download="${{m.fn}}" style="color:var(--ac)">📎 ${{m.fn}}</a>`:""}}</div>`;
  }}).join("")||"Welcome to "+g.name+"!";
  gmsgs.scrollTop=gmsgs.scrollHeight;
}}
window.mkAdm=(uid,name)=>{{if(curG&&confirm("Transfer Group Admin to "+name+"?"))update(ref(db,"groups/"+curG),{{adminUid:uid,adminName:name}});}};
window.gunsend=k=>{{if(curG)remove(ref(db,"groups/"+curG+"/messages/"+k));}};
gsnd.onclick=()=>{{if(!curG||!gtxt.value.trim())return;push(ref(db,"groups/"+curG+"/messages"),{{senderUid:me.uid,from:me.name,text:gtxt.value,ts:Date.now()}});gtxt.value="";}};
gfi.onchange=e=>{{const f=e.target.files[0];if(!f||!curG)return;const r=new FileReader();r.onload=()=>{{const d={{senderUid:me.uid,from:me.name,ts:Date.now()}};if(f.type.startsWith("image/"))d.img=r.result;else{{d.file=r.result;d.fn=f.name;}}push(ref(db,"groups/"+curG+"/messages"),d);}};r.readAsDataURL(f);}};
let rc=null,ch=[];gvb.onclick=async()=>{{if(!curG)return;if(!rc){{const st=await navigator.mediaDevices.getUserMedia({{audio:true}});rc=new MediaRecorder(st);ch=[];rc.ondataavailable=e=>ch.push(e.data);rc.onstop=()=>{{const r=new FileReader();r.onload=()=>push(ref(db,"groups/"+curG+"/messages"),{{senderUid:me.uid,from:me.name,audio:r.result,ts:Date.now()}});r.readAsDataURL(new Blob(ch,{{type:"audio/webm"}}));}};rc.start();gvb.textContent="⏹";}}else{{rc.stop();rc=null;gvb.textContent="🎤";}}}};
</script></body></html>'''
open("public/groups.html", "w").write(html)
print("GROUPS.HTML READY!")
