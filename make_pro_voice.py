s = chr(47)
API = "https:" + s + s + "railway-up-production-f9a043db." + "up.railway.app"

code = f'''(function(){{
  const API="{API}";
  if(localStorage.getItem("kd_v_on")===null)localStorage.setItem("kd_v_on","1");
  if(!localStorage.getItem("kd_v_lang"))localStorage.setItem("kd_v_lang","hi-IN");
  if(!localStorage.getItem("kd_v_prov"))localStorage.setItem("kd_v_prov","gemini");
  if(!localStorage.getItem("kd_v_mdl"))localStorage.setItem("kd_v_mdl","gemini-3.8-flash");

  let rec=null,speaking=false,lastAct=0;
  function scanScreen(){{
    const vis=document.body.innerText.replace(/\\s+/g," ").slice(0,450);
    const inps=[...document.querySelectorAll("input,textarea,select")].map(i=>i.id+":"+String(i.value||"").slice(0,40)).join(", ");
    return `Page=${{location.pathname}} | ScreenText=${{vis}} | Inputs=${{inps}}`;
  }}

  window.kdSpeak=(txt,cb)=>{{
    if(localStorage.getItem("kd_v_on")!=="1")return;
    try{{
      speechSynthesis.cancel();
      const clean=txt.replace(/```[\\s\(\S\)]*?```/g,"").trim();
      if(!clean)return;
      const u=new SpeechSynthesisUtterance(clean.slice(0,300));
      u.lang=localStorage.getItem("kd_v_lang")||"hi-IN";
      const vn=localStorage.getItem("kd_v_name");
      const f=speechSynthesis.getVoices().find(v=>v.name===vn);
      if(f)u.voice=f;
      u.onstart=()=>{{speaking=true;}};
      u.onend=()=>{{speaking=false;if(cb)cb();}};
      speechSynthesis.speak(u);
    }}catch(e){{}}
  }};

  async function execVoiceActions(txt){{
    const m=txt.match(/```json([\\s\(\S\)]*?)```/);
    if(!m)return;
    try{{
      const arr=JSON.parse(m[1]);
      for(const a of (Array.isArray(arr)?arr:[arr])){{
        if(a.action==="write")await kdFetch(API+"/api/file",{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{name:a.target,content:a.data}})}});
        if(a.action==="delete")await kdFetch(API+"/api/file?name="+a.target,{{method:"DELETE"}});
        if(a.action==="exec")await kdFetch(API+"/api/exec",{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{cmd:a.data||a.target}})}});
        if(a.action==="open")location.href=a.target;
        if(a.action==="close")location.replace("index.html");
        if(a.action==="logout")logout();
      }}
    }}catch(e){{}}
  }}

  async function askVoiceAI(userPrompt){{
    const u=JSON.parse(localStorage.getItem("kd_user")||"{{}}");
    const lang=localStorage.getItem("kd_v_lang")||"hi-IN";
    const prov=localStorage.getItem("kd_v_prov")||"gemini";
    const mdl=localStorage.getItem("kd_v_mdl")||"gemini-3.8-flash";
    const sys=`You are Kalidroid Autonomous Voice Copilot talking to ${{u.name}} (${{u.role}}). Live Screen Scan: ${{scanScreen()}}. Reply briefly in ${{lang}}. If action needed (write/delete/exec/open/close/logout), include \`\`\`json[{{"action":"...","target":"...","data":"..."}}]\`\`\`.`;
    try{{
      const r=await kdFetch(API+"/api/v1/chat/completions",{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{provider:prov,model:mdl,messages:[{{role:"system",content:sys}},{{role:"user",content:userPrompt}}],stream:false}})}});
      const d=await r.json();
      const ans=d.choices?.[0]?.message?.content||"";
      if(ans){{kdSpeak(ans);execVoiceActions(ans);}}
    }}catch(e){{}}
  }}

  function startListen(){{
    const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
    if(!SR||localStorage.getItem("kd_v_on")!=="1")return;
    rec=new SR();
    rec.lang=localStorage.getItem("kd_v_lang")||"hi-IN";
    rec.continuous=true;
    rec.onspeechstart=()=>{{if(speaking){{speechSynthesis.cancel();speaking=false;}}}};
    rec.onresult=e=>{{
      const q=e.results[e.results.length-1][0].transcript.trim();
      if(q)askVoiceAI(q);
    }};
    rec.onend=()=>{{if(localStorage.getItem("kd_v_on")==="1")try{{rec.start();}}catch(e){{}}}};
    try{{rec.start();}}catch(e){{}}
  }}

  // Proactive screen activity monitor (asks user by name when they interact)
  document.addEventListener("click",e=>{{
    if(localStorage.getItem("kd_v_on")!=="1")return;
    const el=e.target.closest("button,a");
    if(!el||Date.now()-lastAct<25000)return;
    lastAct=Date.now();
    const u=JSON.parse(localStorage.getItem("kd_user")||"{{}}");
    const act=el.textContent.trim().slice(0,25);
    askVoiceAI(`User ${{u.name}} just interacted with "${{act}}" on ${{location.pathname}}. Ask them briefly by name what they are doing and offer help.`);
  }});

  window.addEventListener("DOMContentLoaded",()=>{{
    const u=JSON.parse(localStorage.getItem("kd_user")||"{{}}");
    if(!u.uid||location.pathname.endsWith("login.html"))return;
    const pill=document.createElement("div");
    pill.style.cssText="position:fixed;bottom:10px;right:10px;background:rgba(8,12,20,.94);border:1px solid var(--ac);color:var(--ac);padding:6px 11px;border-radius:20px;font-size:11px;z-index:99995;cursor:pointer";
    pill.textContent=localStorage.getItem("kd_v_on")==="1"?"🎙️ AI VOICE + SCAN ON":"🔇 AI VOICE OFF";
    pill.onclick=()=>{{localStorage.setItem("kd_v_on",localStorage.getItem("kd_v_on")==="1"?"0":"1");location.reload();}};
    document.body.appendChild(pill);

    if(localStorage.getItem("kd_v_on")==="1"){{
      if(!sessionStorage.getItem("kd_welcomed")){{
        sessionStorage.setItem("kd_welcomed","1");
        const lang=localStorage.getItem("kd_v_lang")||"hi-IN";
        const msg=lang.startsWith("hi")?`Welcome ${{u.name}}, Kalidroid OS mein swagat hai. Main aapki screen scan kar raha hoon, bataiye aap kya karna chahte hain?`:`Welcome ${{u.name}} to Kalidroid OS. Screen scan is active, what would you like to do?`;
        setTimeout(()=>kdSpeak(msg,startListen),700);
      }}else{{
        setTimeout(startListen,900);
      }}
    }}
  }});
}})();
'''
open("public/voice_ai.js", "w").write(code)
print("AUTONOMOUS SCREEN-SCAN VOICE AI READY!")
