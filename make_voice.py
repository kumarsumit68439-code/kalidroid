s = chr(47)
API = "https:" + s + s + "railway-up-production-f9a043db." + "up.railway.app"

code = f'''(function(){{
  const API="{API}";
  if(localStorage.getItem("kd_v_on")===null)localStorage.setItem("kd_v_on","1");
  if(!localStorage.getItem("kd_v_lang"))localStorage.setItem("kd_v_lang","hi-IN");

  let rec=null,speaking=false,actLog=[];
  window.kdTrack=msg=>{{actLog.push(new Date().toLocaleTimeString()+": "+msg);if(actLog.length>8)actLog.shift();}};
  document.addEventListener("click",e=>{{if(e.target.tagName==="BUTTON")kdTrack("Clicked "+e.target.textContent.trim().slice(0,25));}});

  window.kdSpeak=(txt,cb)=>{{
    if(localStorage.getItem("kd_v_on")!=="1")return;
    try{{
      speechSynthesis.cancel();
      const u=new SpeechSynthesisUtterance(txt.replace(/```[\\s\(\S\)]*?```/g,"").slice(0,280));
      u.lang=localStorage.getItem("kd_v_lang")||"hi-IN";
      const vName=localStorage.getItem("kd_v_name");
      const vs=speechSynthesis.getVoices();
      if(vName){{const f=vs.find(v=>v.name===vName);if(f)u.voice=f;}}
      u.onstart=()=>{{speaking=true;}};
      u.onend=()=>{{speaking=false;if(cb)cb();}};
      speechSynthesis.speak(u);
    }}catch(e){{}}
  }};

  function startListen(){{
    const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
    if(!SR||localStorage.getItem("kd_v_on")!=="1")return;
    rec=new SR();
    rec.lang=localStorage.getItem("kd_v_lang")||"hi-IN";
    rec.continuous=true;
    rec.interimResults=false;
    rec.onspeechstart=()=>{{if(speaking){{speechSynthesis.cancel();speaking=false;}}}};
    rec.onresult=async e=>{{
      const q=e.results[e.results.length-1][0].transcript.trim();
      if(!q)return;
      kdTrack("Voice said: "+q);
      const u=JSON.parse(localStorage.getItem("kd_user")||"{{}}");
      const lang=localStorage.getItem("kd_v_lang")||"hi-IN";
      const ctx=`User: ${{u.name}} (${{u.role}}). Current Page: ${{location.pathname}}. Recent Activity: ${{actLog.join(" | ")}}. Reply briefly in language ${{lang}} as Kalidroid Voice Copilot.`;
      try{{
        const r=await kdFetch(API+"/api/ai",{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{model:"gemini-2.5-flash",prompt:ctx+"\\nUser spoke: "+q}})}});
        const d=await r.json();
        const ans=d.candidates?.[0]?.content?.parts?.[0]?.text||"";
        if(ans)kdSpeak(ans);
      }}catch(err){{}}
    }};
    rec.onend=()=>{{if(localStorage.getItem("kd_v_on")==="1")try{{rec.start();}}catch(e){{}}}};
    try{{rec.start();}}catch(e){{}}
  }}

  window.addEventListener("DOMContentLoaded",()=>{{
    const u=JSON.parse(localStorage.getItem("kd_user")||"{{}}");
    if(!u.uid||location.pathname.endsWith("login.html"))return;
    const pill=document.createElement("div");
    pill.style.cssText="position:fixed;bottom:10px;right:10px;background:rgba(8,12,20,.92);border:1px solid var(--ac);color:var(--ac);padding:6px 10px;border-radius:20px;font-size:11px;z-index:99995;cursor:pointer";
    pill.textContent=localStorage.getItem("kd_v_on")==="1"?"🎙️ AI VOICE LIVE":"🔇 AI VOICE OFF";
    pill.onclick=()=>{{const n=localStorage.getItem("kd_v_on")==="1"?"0":"1";localStorage.setItem("kd_v_on",n);location.reload();}};
    document.body.appendChild(pill);

    if(localStorage.getItem("kd_v_on")==="1"){{
      if(!sessionStorage.getItem("kd_welcomed")){{
        sessionStorage.setItem("kd_welcomed","1");
        const lang=localStorage.getItem("kd_v_lang")||"hi-IN";
        const greet=lang.startsWith("hi")?`Welcome ${{u.name}}, Kalidroid OS mein aapka swagat hai. Bataiye aap kya karna chahte hain?`:`Welcome ${{u.name}} to Kalidroid OS. What would you like to do today?`;
        setTimeout(()=>kdSpeak(greet,startListen),800);
      }}else{{
        setTimeout(startListen,1000);
      }}
    }}
  }});
}})();
'''
open("public/voice_ai.js", "w").write(code)
print("FULL-DUPLEX VOICE AI ENGINE READY!")
