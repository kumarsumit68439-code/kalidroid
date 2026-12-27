s = chr(47)
W = "www." + "gstatic.com"
A = f"https:{s}{s}{W}{s}firebasejs{s}10.12.2{s}firebase-app.js"
C = f"https:{s}{s}{W}{s}firebasejs{s}10.12.2{s}firebase-database.js"

html = f'''<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,minimum-scale=1,user-scalable=no"><title>1-on-1 Private Chat</title><script src="cfg.js"></script><script src="auth.js"></script><script src="ui.js"></script><style>*{{box-sizing:border-box}}html,body{{margin:0;padding:0;width:100%;height:100%;overflow:hidden}}body{{padding:56px 10px 10px;display:flex;flex-direction:column}}.top{{display:flex;gap:6px;margin-bottom:6px}}select,input,button{{padding:9px;border-radius:6px;font-family:monospace;font-size:12px}}select,input{{width:100%;background:#05080c;color:#00ff88;border:1px solid var(--ac)}}button{{background:var(--ac);color:#000;border:none;font-weight:bold;cursor:pointer}}#msgs{{flex:1;background:#000;padding:10px;border-radius:8px;overflow-y:auto;-webkit-overflow-scrolling:touch;border:1px solid var(--ac);margin-bottom:6px}}.m{{margin-bottom:8px;padding:8px;border-radius:6px;background:#0d131a;border-left:3px solid var(--ac)}}.mine{{border-left-color:#ffd700;background:#111a14}}.del{{background:#ff5555;color:#fff;padding:2px 6px;font-size:10px;float:right;border-radius:4px}}.row{{display:flex;gap:5px;margin-top:4px}}img{{max-width:170px;border-radius:6px;display:block;margin-top:5px}}</style></head><body>
<div class="top"><select id="peer" onchange="ld()"><option value="">-- Select User for 1-on-1 Chat --</option></select></div>
<div id="msgs">Select a user or tap Message on any profile...</div>
<div class="row"><button onclick="txt.value+='🔥'">🔥</button><button onclick="txt.value+='🛡️'">🛡️</button><button onclick="txt.value+='💻'">💻</button><button id="vb">🎤</button><button onclick="fi.click()">📎</button><input type="file" id="fi" style="display:none"></div>
<div class="row"><input id="txt" placeholder="Private message..." onkeydown="if(event.key==='Enter')snd.click()"><button id="snd" style="width:90px">SEND</button></div>
<script type="module">
import{{initializeApp}}from"{A}";import{{getDatabase,ref,onValue,push,remove}}from"{C}";
const db=getDatabase(initializeApp(window.FB_CFG)),me=JSON.parse(localStorage.getItem("kd_user")||"{{}}");
const targetUid=new URLSearchParams(location.search).get("to")||"";
let rm="";
onValue(ref(db,"users"),sn=>{{
  const us=Object.values(sn.val()||{{}}).filter(u=>u.uid!==me.uid);
  peer.innerHTML='<option value="">-- Select User --</option>'+us.map(u=>`<option value="${{u.uid}}" ${{u.uid===targetUid?"selected":""}}>${{u.name}} (${{u.email}})</option>`).join("");
  if(targetUid&&!rm)ld();
}});
window.ld=()=>{{
  if(!peer.value)return;
  rm=[me.uid,peer.value].sort().join("_");
  onValue(ref(db,"chats/"+rm),sn=>{{
    const obj=sn.val()||{{}};
    msgs.innerHTML=Object.entries(obj).map(([k,m])=>{{
      const isMe=m.senderUid===me.uid;
      return `<div class="m ${{isMe?'mine':''}}"><b>${{m.from}}</b> <small>${{new Date(m.ts).toLocaleTimeString()}}</small>${{isMe?`<button class="del" onclick="unsend('${{k}}')">🗑 Unsend</button>`:""}}<br>${{m.text||""}}${{m.img?`<img src="${{m.img}}">`:""}}${{m.audio?`<audio controls src="${{m.audio}}"></audio>`:""}}${{m.file?`<a href="${{m.file}}" download="${{m.fn}}" style="color:var(--ac)">📎 ${{m.fn}}</a>`:""}}</div>`;
    }}).join("")||"No messages yet. Say hello!";
    msgs.scrollTop=msgs.scrollHeight;
  }});
}};
window.unsend=k=>{{if(rm)remove(ref(db,"chats/"+rm+"/"+k));}};
snd.onclick=()=>{{if(!rm||!txt.value.trim())return;push(ref(db,"chats/"+rm),{{senderUid:me.uid,from:me.name,text:txt.value,ts:Date.now()}});txt.value="";}};
fi.onchange=e=>{{const f=e.target.files[0];if(!f||!rm)return;const r=new FileReader();r.onload=()=>{{const d={{senderUid:me.uid,from:me.name,ts:Date.now()}};if(f.type.startsWith("image/"))d.img=r.result;else{{d.file=r.result;d.fn=f.name;}}push(ref(db,"chats/"+rm),d);}};r.readAsDataURL(f);}};
let rc=null,ch=[];vb.onclick=async()=>{{if(!rm)return alert("Select user first");if(!rc){{const st=await navigator.mediaDevices.getUserMedia({{audio:true}});rc=new MediaRecorder(st);ch=[];rc.ondataavailable=e=>ch.push(e.data);rc.onstop=()=>{{const r=new FileReader();r.onload=()=>push(ref(db,"chats/"+rm),{{senderUid:me.uid,from:me.name,audio:r.result,ts:Date.now()}});r.readAsDataURL(new Blob(ch,{{type:"audio/webm"}}));}};rc.start();vb.textContent="⏹";}}else{{rc.stop();rc=null;vb.textContent="🎤";}}}};
</script></body></html>'''
open("public/chat.html", "w").write(html)
print("CHAT.HTML READY!")
