s = chr(47)
origin = "https:" + s + s + "kalidroid-live." + "web.app"
g_tok = "https:" + s + s + "oauth2." + "googleapis.com" + s + "tokeninfo?id_token="
rtdb = "https:" + s + s + "kalidroid-live-default-rtdb." + "firebaseio.com" + s + "sessions" + s
hub_url = "https:" + s + s + "xgpt10.cloud.run" + s + "api" + s + "v1" + s + "chat" + s + "completions"
g_ai = "https:" + s + s + "generativelanguage." + "googleapis.com" + s + "v1beta" + s + "models" + s

p1 = f'''const express=require("express"),cors=require("cors"),crypto=require("crypto"),fs=require("fs"),os=require("os"),path=require("path"),{{exec}}=require("child_process"),httpProxy=require("http-proxy");
const app=express(),proxy=httpProxy.createProxyServer({{target:"http://127.0.0.1:7681",ws:true}});
const ORIGIN="{origin}",ADMINS=["sumitjilowa34@gmail.com","lram25850@gmail.com"],SB_U=process.env.SUPABASE_URL,SB_K=process.env.SUPABASE_KEY,MASTER_HUB=process.env.API_HUB_KEY||"",MASTER_GEM=process.env.GEMINI_API_KEY||"";
app.set("trust proxy",1);
app.use(cors({{origin:ORIGIN,credentials:true,methods:["GET","POST","PATCH","DELETE","OPTIONS"],allowedHeaders:["Content-Type","Authorization"]}}));
app.options("*",cors({{origin:ORIGIN,credentials:true}}));
app.use(express.json({{limit:"15mb"}}));
const BASE_WS="/workspace";if(!fs.existsSync(BASE_WS))fs.mkdirSync(BASE_WS,{{mode:0o711}});
const sbH=()=>({{"apikey":SB_K,"Authorization":"Bearer "+SB_K,"Content-Type":"application/json","Prefer":"resolution=merge-duplicates"}});
const getSid=req=>(req.headers.cookie||"").split(";").map(c=>c.trim()).find(c=>c.startsWith("kd_sid="))?.split("=")[1]||"";
const memSess=new Map();

// Create 7-Day Invisible HttpOnly Cookie Session on Login
app.post("/api/auth/session",async(req,res)=>{{
  try{{
    const u=await fetch("{g_tok}"+encodeURIComponent(req.body.idToken||""));
    const d=await u.json();
    if(!u.ok||!d.sub)return res.status(401).json({{error:"Invalid Login Token"}});
    const sid="KDS_"+crypto.randomBytes(32).toString("hex");
    const maxAge=7*24*60*60*1000;
    const sess={{user_uid:d.sub,email:d.email||"",name:d.name||(d.email||"User").split("@")[0],is_admin:ADMINS.includes(d.email||""),expires_at:Date.now()+maxAge}};
    memSess.set(sid,sess);
    await fetch("{rtdb}"+sid+".json",{{method:"PUT",body:JSON.stringify(sess)}}).catch(()=>{{}});
    res.cookie("kd_sid",sid,{{httpOnly:true,secure:true,sameSite:"none",maxAge,path:"/"}});
    res.json({{ok:true,user:{{uid:sess.user_uid,email:sess.email,name:sess.name,role:sess.is_admin?"SUPER ADMIN":"Developer"}}}});
  }}catch(e){{res.status(500).json({{error:e.message}});}}
}});

app.post("/api/auth/logout",async(req,res)=>{{
  const sid=getSid(req);
  if(sid){{memSess.delete(sid);await fetch("{rtdb}"+sid+".json",{{method:"DELETE"}}).catch(()=>{{}});}}
  res.clearCookie("kd_sid",{{httpOnly:true,secure:true,sameSite:"none",path:"/"}});
  res.json({{ok:true}});
}});

app.post("/bot/trigger/:token",async(req,res)=>{{
  const r=await(await fetch(SB_U+"/rest/v1/kd_bots?bot_token=eq."+encodeURIComponent(req.params.token),{{headers:sbH()}})).json();
  if(!Array.isArray(r)||!r.length)return res.status(401).json({{error:"Invalid Bot Token"}});
  await fetch(SB_U+"/rest/v1/siem_logs",{{method:"POST",headers:sbH(),body:JSON.stringify({{user_name:"BOT:"+r[0].bot_name,role:"BOT",action:req.body.message||"Bot Ping"}})}});
  res.json({{ok:true,bot:r[0].bot_name}});
}});

// Verify 7-Day Cookie on every /api/* request
app.use("/api",async(req,res,next)=>{{
  try{{
    const sid=getSid(req);
    if(!sid)return res.status(401).json({{error:"Please login to start 7-day session"}});
    let sess=memSess.get(sid);
    if(!sess){{const r=await(await fetch("{rtdb}"+sid+".json")).json();if(r&&r.user_uid){{sess=r;memSess.set(sid,sess);}}}}
    if(!sess||sess.expires_at<Date.now())return res.status(401).json({{error:"7-day session ended. Please login again."}});
    req.uid=sess.user_uid;req.email=sess.email;req.name=sess.name;req.isAdmin=sess.is_admin;
    req.userWs=path.join(BASE_WS,req.uid);if(!fs.existsSync(req.userWs))fs.mkdirSync(req.userWs,{{mode:0o700}});
    next();
  }}catch(e){{res.status(500).json({{error:e.message}});}}
}});
'''
p2 = f'''app.use("/preview/:uid",(req,res,next)=>{{express.static(path.join(BASE_WS,path.basename(req.params.uid)))(req,res,next);}});
app.post("/api/vault",async(req,res)=>{{await fetch(SB_U+"/rest/v1/secure_vault",{{method:"POST",headers:sbH(),body:JSON.stringify({{user_uid:req.uid,key_name:req.body.key_name||"API_HUB_KEY",key_val:req.body.val}})}});res.json({{saved:true}});}});
app.get("/api/vault/status",async(req,res)=>{{const r=await(await fetch(SB_U+"/rest/v1/secure_vault?user_uid=eq."+req.uid+"&select=key_name",{{headers:sbH()}})).json();res.json({{hasKey:(Array.isArray(r)&&r.length>0)||!!MASTER_HUB||!!MASTER_GEM,isMaster:(!Array.isArray(r)||!r.length)&&(!!MASTER_HUB||!!MASTER_GEM)}});}});

async function runUnifiedAI(uid,provider,model,messages,temperature=0.7){{
  const v=await(await fetch(SB_U+"/rest/v1/secure_vault?user_uid=eq."+uid+"&select=key_name,key_val",{{headers:sbH()}})).json();
  const map=Object.fromEntries((Array.isArray(v)?v:[]).map(x=>[x.key_name,x.key_val]));
  const hubKey=map.API_HUB_KEY||MASTER_HUB,gemKey=map.GEMINI_KEY||MASTER_GEM;
  if(hubKey){{
    const hr=await fetch("{hub_url}",{{method:"POST",headers:{{"Authorization":"Bearer "+hubKey,"Content-Type":"application/json"}},body:JSON.stringify({{provider,model,messages,temperature,stream:false}})}});
    const raw=await hr.text();try{{return {{status:hr.status,data:JSON.parse(raw)}};}}catch(e){{return {{status:502,data:{{error:"Hub: "+raw.slice(0,120)}}}};}}
  }}
  if(gemKey){{
    const prompt=messages.map(m=>m.role+": "+m.content).join("\\n");
    const gm=model.startsWith("gemini-")?model:"gemini-2.5-flash";
    const gr=await fetch("{g_ai}"+encodeURIComponent(gm)+":generateContent?key="+encodeURIComponent(gemKey),{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{contents:[{{parts:[{{text:prompt}}]}}],generationConfig:{{temperature}}}})}});
    const gd=await gr.json();
    const txt=gd.candidates?.[0]?.content?.parts?.[0]?.text||gd.error?.message||"No reply";
    return {{status:gr.status,data:{{choices:[{{message:{{role:"assistant",content:txt}}}}]}}}};
  }}
  return {{status:400,data:{{error:"Save API Hub Key or Gemini Key first!"}}}};
}}

app.post("/api/v1/chat/completions",async(req,res)=>{{
  try{{
    const {{provider="gemini",model="gemini-3.8-flash",messages=[],temperature=0.7,stream=false}}=req.body;
    if(stream){{
      const v=await(await fetch(SB_U+"/rest/v1/secure_vault?user_uid=eq."+req.uid+"&select=key_name,key_val",{{headers:sbH()}})).json();
      const map=Object.fromEntries((Array.isArray(v)?v:[]).map(x=>[x.key_name,x.key_val]));
      const hubKey=map.API_HUB_KEY||MASTER_HUB;
      if(hubKey){{
        const hr=await fetch("{hub_url}",{{method:"POST",headers:{{"Authorization":"Bearer "+hubKey,"Content-Type":"application/json"}},body:JSON.stringify({{provider,model,messages,temperature,stream:true}})}});
        res.setHeader("Content-Type","text/event-stream");res.setHeader("Cache-Control","no-cache");
        const reader=hr.body.getReader();while(true){{const {{done,value}}=await reader.read();if(done)break;res.write(value);}}return res.end();
      }}
    }}
    const out=await runUnifiedAI(req.uid,provider,model,messages,temperature);
    res.status(out.status).json(out.data);
  }}catch(e){{res.status(500).json({{error:e.message}});}}
}});

app.post("/api/ai",async(req,res)=>{{
  const out=await runUnifiedAI(req.uid,req.body.provider||"gemini",req.body.model||"gemini-3.8-flash",[{{role:"user",content:req.body.prompt}}],0.7);
  const txt=out.data.choices?.[0]?.message?.content||out.data.error?.message||out.data.error||JSON.stringify(out.data);
  res.json({{candidates:[{{content:{{parts:[{{text:txt}}]}}}}]}});
}});

app.post("/api/bots",async(req,res)=>{{const creds=await(await fetch("http://127.0.0",{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{}})}})).json();const bot={{bot_id:"BOT-"+Date.now(),owner_uid:req.uid,owner_name:req.name,bot_name:req.body.name,client_id:creds.client_id,client_secret:creds.client_secret,bot_token:creds.bot_token,webhook_url:req.body.webhook||""}};await fetch(SB_U+"/rest/v1/kd_bots",{{method:"POST",headers:sbH(),body:JSON.stringify(bot)}});res.json({{ok:true}});}});
app.get("/api/bots",async(req,res)=>{{const r=await(await fetch(SB_U+"/rest/v1/kd_bots?owner_uid=eq."+req.uid+"&select=bot_id,bot_name,client_id,bot_token,webhook_url,status,created_at",{{headers:sbH()}})).json();res.json(Array.isArray(r)?r:[]);}});
app.delete("/api/bots/:id",async(req,res)=>{{await fetch(SB_U+"/rest/v1/kd_bots?bot_id=eq."+encodeURIComponent(req.params.id)+"&owner_uid=eq."+req.uid,{{method:"DELETE",headers:sbH()}});res.json({{deleted:true}});}});
app.post("/api/agents",async(req,res)=>{{const ag={{agent_id:"AG-"+Date.now(),owner_uid:req.uid,owner_name:req.name,agent_name:req.body.name,instructions:req.body.instructions,perms:req.body.perms||[],is_published:false}};await fetch(SB_U+"/rest/v1/kd_agents",{{method:"POST",headers:sbH(),body:JSON.stringify(ag)}});res.json({{ok:true}});}});
app.get("/api/agents/mine",async(req,res)=>{{const r=await(await fetch(SB_U+"/rest/v1/kd_agents?owner_uid=eq."+req.uid+"&order=created_at.desc",{{headers:sbH()}})).json();res.json(Array.isArray(r)?r:[]);}});
app.get("/api/agents/public",async(req,res)=>{{const r=await(await fetch(SB_U+"/rest/v1/kd_agents?is_published=eq.true&order=created_at.desc",{{headers:sbH()}})).json();res.json(Array.isArray(r)?r:[]);}});
app.patch("/api/agents/:id/publish",async(req,res)=>{{await fetch(SB_U+"/rest/v1/kd_agents?agent_id=eq."+encodeURIComponent(req.params.id)+"&owner_uid=eq."+req.uid,{{method:"PATCH",headers:sbH(),body:JSON.stringify({{is_published:req.body.publish}})}});res.json({{ok:true}});}});
app.delete("/api/agents/:id",async(req,res)=>{{await fetch(SB_U+"/rest/v1/kd_agents?agent_id=eq."+encodeURIComponent(req.params.id)+"&owner_uid=eq."+req.uid,{{method:"DELETE",headers:sbH()}});res.json({{deleted:true}});}});
app.post("/api/agent/chat",async(req,res)=>{{const r=await(await fetch(SB_U+"/rest/v1/kd_agents?agent_id=eq."+encodeURIComponent(req.body.agent_id),{{headers:sbH()}})).json();if(!Array.isArray(r)||!r.length)return res.status(404).json({{error:"Agent not found"}});const ag=r[0];if(!ag.is_published&&ag.owner_uid!==req.uid)return res.status(403).json({{error:"Private"}});const out=await runUnifiedAI(req.uid,req.body.provider||"gemini",req.body.model||"gemini-3.8-flash",[{{role:"system",content:`You are ${{ag.agent_name}}. Instructions: ${{ag.instructions}}. Perms: ${{JSON.stringify(ag.perms)}}`}},{{role:"user",content:req.body.prompt}}],0.7);const txt=out.data.choices?.[0]?.message?.content||out.data.error||"";res.json({{candidates:[{{content:{{parts:[{{text:txt}}]}}}}]}});}});
app.post("/api/chats",async(req,res)=>{{await fetch(SB_U+"/rest/v1/ai_chats",{{method:"POST",headers:sbH(),body:JSON.stringify({{...req.body,user_uid:req.uid}})}}).catch(()=>{{}});res.json({{ok:true}});}});
app.get("/api/chats",async(req,res)=>{{const r=await fetch(SB_U+"/rest/v1/ai_chats?user_uid=eq."+req.uid+"&select=*&order=id.desc&limit=30",{{headers:sbH()}});res.json(await r.json());}});
app.get("/api/files",async(req,res)=>{{const r=await(await fetch(SB_U+"/rest/v1/workspace_files?user_uid=eq."+req.uid+"&select=file_name",{{headers:sbH()}})).json();res.json(Array.isArray(r)?r.map(x=>x.file_name):[]);}});
app.get("/api/file",async(req,res)=>{{const n=path.basename(req.query.name);const r=await(await fetch(SB_U+"/rest/v1/workspace_files?user_uid=eq."+req.uid+"&file_name=eq."+encodeURIComponent(n),{{headers:sbH()}})).json();res.json({{content:r[0]?.content||""}});}});
app.post("/api/file",async(req,res)=>{{const n=path.basename(req.body.name);fs.writeFileSync(path.join(req.userWs,n),req.body.content,{{mode:0o600}});await fetch(SB_U+"/rest/v1/workspace_files",{{method:"POST",headers:sbH(),body:JSON.stringify({{user_uid:req.uid,file_name:n,content:req.body.content,updated_by:req.email}})}});res.json({{ok:true}});}});
app.delete("/api/file",async(req,res)=>{{const n=path.basename(req.query.name);try{{fs.unlinkSync(path.join(req.userWs,n));}}catch(e){{}}await fetch(SB_U+"/rest/v1/workspace_files?user_uid=eq."+req.uid+"&file_name=eq."+encodeURIComponent(n),{{method:"DELETE",headers:sbH()}});res.json({{deleted:true}});}});
app.post("/api/exec",(req,res)=>exec(req.body.cmd,{{cwd:req.userWs,timeout:10000}},(e,out,err)=>res.json({{out:out||err||e?.message||"Done"}})));
app.post("/api/log",async(req,res)=>{{await fetch(SB_U+"/rest/v1/siem_logs",{{method:"POST",headers:sbH(),body:JSON.stringify({{user_name:req.email,role:req.isAdmin?"ADMIN":"DEV",action:req.body.action}})}}).catch(()=>{{}});res.json({{ok:true}});}});
app.get("/api/logs",async(req,res)=>{{const q=req.isAdmin?"":"user_name=eq."+encodeURIComponent(req.email)+"&";const r=await fetch(SB_U+"/rest/v1/siem_logs?"+q+"select=*&order=id.desc&limit=15",{{headers:sbH()}});res.json(await r.json());}});
app.get("/api/sysinfo",(req,res)=>{{res.json({{hostname:"ISOLATED-NODE",cpus:os.cpus().length,load:os.loadavg()[0].toFixed(2),totalMem:(os.totalmem()/1073741824).toFixed(2),freeMem:(os.freemem()/1073741824).toFixed(2),temp:"Container Sensor",localIp:"Private",extIp:"Protected"}});}});
const dlBuf=Buffer.alloc(1024*1024,"A");app.get("/api/ping",(req,res)=>res.send("1"));app.get("/api/download",(req,res)=>res.send(dlBuf));
app.post("/api/fetch",async(req,res)=>{{try{{const r=await fetch(req.body.url,{{method:req.body.method||"GET"}});res.json({{status:r.status,data:await r.text()}});}}catch(e){{res.status(500).json({{error:e.message}});}}}});
app.use("/",(req,res)=>proxy.web(req,res));
const srv=app.listen(8080,"0.0.0.0",()=>console.log("7-Day HttpOnly Cookie Server on 8080"));
srv.on("upgrade",(r,s,h)=>proxy.ws(r,s,h));
'''
open("server.js", "w").write(p1 + p2)
print("7-DAY INVISIBLE COOKIE SERVER READY!")
