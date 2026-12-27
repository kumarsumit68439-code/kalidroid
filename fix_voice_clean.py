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
    const vis=(document.body?.innerText||"").replace(/\\s+/g," ").slice(0,400);
    const inps=[...document.querySelectorAll("input,textarea,select")].map(i=>i.id+":"+String(i.value||"").slice(0,35)).join(", ");
    return `Page=${{location.pathname}} | Screen=${{vis}} | Inputs=${{inps}}`;
  }}

  window.kdSpeak=(txt,cb)=>{{
    if(localStorage.getItem("kd_v_on")!=="1")return;
    try{{
      speechSynthesis.cancel();
      const clean=txt.split("```")[0].trim();
      if(!clean)return;
      const u=new SpeechSynthesisUtterance(clean.slice(0,280));
      u.lang=localStorage.getItem("kd_v_lang")||"hi-IN";
      const vn=localStorage.getItem("kd_v_name");
      const f=speechSynthesis.getVoices().find(v=>v.name===vn);
      if(f)u.voice=f;
      u.onstart=()=>{{speaking=true;}};
      u.onend=()=>{{speaking=false;if(cb)cb();}};
      speechSynthesis.speak(u);
    }}catch(e){{}}
  }};

  async function runActs(txt){{
    const parts=txt.split("```json");
    if(parts.length<2)return;
    try{{
      const raw=parts[1].split("```")[0].trim();
      const arr=JSON.parse(raw);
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

  async function askVoice(q){{
    const u=JSON.parse(localStorage.getItem("kd_user")||"{{}}");
    const lang=localStorage.getItem("kd_v_lang")||"hi-IN";
    const prov=localStorage.getItem("kd_v_prov")||"gemini";
    const mdl=localStorage.getItem("kd_v_mdl")||"gemini-3.8-flash";
    const sys=`You are Kalidroid Voice Copilot talking to ${{u.name}} (${{u.role}}). Live Screen: ${{scanScreen()}}. Reply briefly in ${{lang}}. For actions (write/delete/exec/open/close/logout), append \`\`\`json[{{"action":"...","target":"...","data":"..."}}]\`\`\`.`;
    try{{
      const r=await kdFetch(API+"/api/v1/chat/completions",{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{provider:prov,model:mdl,messages:[{{role:"system",content:sys}},{{role:"user",content:q}}],stream:false}})}});
      const d=await r.json();
      const ans=d.choices?.[0]?.message?.content||"";
      if(ans){{kdSpeak(ans);runActs(ans);}}
    }}catch(e){{}}
  }}

  window.startVoiceMic=()=>{{
    const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
    if(!SR||localStorage.getItem("kd_v_on")!=="1")return;
    if(rec)try{{rec.stop();}}catch(e){{}}
    rec=new SR();
    rec.lang=localStorage.getItem("kd_v_lang")||"hi-IN";
    rec.continuous=true;
    rec.onspeechstart=()=>{{if(speaking){{speechSynthesis.cancel();speaking=false;}}}};
    rec.onresult=e=>{{
      const q=e.results[e.results.length-1][0].transcript.trim();
      if(q)askVoice(q);
    }};
    rec.onend=()=>{{if(localStorage.getItem("kd_v_on")==="1")try{{rec.start();}}catch(e){{}}}};
    try{{rec.start();}}catch(e){{}}
  }};

  document.addEventListener("click",e=>{{
    if(localStorage.getItem("kd_v_on")!=="1")return;
    const el=e.target.closest("button,a");
    if(!el||el.id==="vPill"||Date.now()-lastAct<25000)return;
    lastAct=Date.now();
    const u=JSON.parse(localStorage.getItem("kd_user")||"{{}}");
    askVoice(`User ${{u.name}} tapped "${{el.textContent.trim().slice(0,25)}}" on ${{location.pathname}}. Ask briefly by name what they are doing and offer help.`);
  }});

  window.addEventListener("DOMContentLoaded",()=>{{
    const u=JSON.parse(localStorage.getItem("kd_user")||"{{}}");
    if(!u.uid||location.pathname.endsWith("login.html"))return;
    const pill=document.createElement("div");
    pill.id="vPill";
    pill.style.cssText="position:fixed;bottom:12px;right:12px;background:rgba(8,12,20,.95);border:1px solid var(--ac);color:var(--ac);padding:8px 13px;border-radius:22px;font-size:11px;font-weight:bold;z-index:99995;cursor:pointer;box-shadow:0 0 12px var(--glow)";
    pill.textContent=localStorage.getItem("kd_v_on")==="1"?"🎙️ VOICE AI LIVE":"🔇 VOICE OFF";
    pill.onclick=()=>{{
      if(localStorage.getItem("kd_v_on")!=="1"){{localStorage.setItem("kd_v_on","1");location.reload();return;}}
      kdSpeak(`Ji ${{u.name}}, main sun raha hoon. Bataiye kya karna hai?`,startVoiceMic);
    }};
    document.body.appendChild(pill);

    if(localStorage.getItem("kd_v_on")==="1"){{
      const lang=localStorage.getItem("kd_v_lang")||"hi-IN";
      const greet=lang.startsWith("hi")?`Welcome ${{u.name}}, Kalidroid OS mein aapka swagat hai. Bataiye aap kya karna chahte hain?`:`Welcome ${{u.name}} to Kalidroid OS. What would you like to do?`;
      setTimeout(()=>{{kdSpeak(greet,startVoiceMic);startVoiceMic();}},600);
    }}
  }});
}})();
'''
open("public/voice_ai.js", "w").write(code)
print("CLEAN VOICE_AI.JS READY!")
