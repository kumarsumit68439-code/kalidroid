s = chr(47)
origin = "https:" + s + s + "kalidroid-live." + "web.app"
g_tok = "https:" + s + s + "oauth2." + "googleapis.com" + s + "tokeninfo?id_token="
g_ai = "https:" + s + s + "generativelanguage." + "googleapis.com" + s + "v1beta" + s + "models" + s

code = f'''const express=require("express"),cors=require("cors"),fs=require("fs"),os=require("os"),path=require("path"),{{exec}}=require("child_process"),httpProxy=require("http-proxy");
const app=express(),proxy=httpProxy.createProxyServer({{target:"http://127.0.0.1:7681",ws:true}});
const ORIGIN="{origin}",ADMINS=["sumitjilowa34@gmail.com","lram25850@gmail.com"],SB_U=process.env.SUPABASE_URL,SB_K=process.env.SUPABASE_KEY,MASTER_AI=process.env.GEMINI_API_KEY||"";
app.use(cors({{origin:ORIGIN,credentials:true,methods:["GET","POST","PATCH","DELETE","OPTIONS"],allowedHeaders:["Content-Type","Authorization"]}}));
app.options("*",cors({{origin:ORIGIN,credentials:true}}));
app.use(express.json({{limit:"15mb"}}));
const BASE_WS="/workspace";if(!fs.existsSync(BASE_WS))fs.mkdirSync(BASE_WS,{{mode:0o711}});
const sbH=()=>({{"apikey":SB_K,"Authorization":"Bearer "+SB_K,"Content-Type":"application/json","Prefer":"resolution=merge-duplicates"}});

// Public Bot Webhook Endpoint (For VPS / Docker / Discord / Telegram style triggers)
app.post("/bot/trigger/:token",async(req,res)=>{{
  const r=await(await fetch(SB_U+"/rest/v1/kd_bots?bot_token=eq."+encodeURIComponent(req.params.token),{{headers:sbH()}})).json();
  if(!Array.isArray(r)||!r.length)return res.status(401).json({{error:"Invalid Bot Token"}});
  const bot=r[0];
  await fetch(SB_U+"/rest/v1/siem_logs",{{method:"POST",headers:sbH(),body:JSON.stringify({{user_name:"BOT:"+bot.bot_name,role:"BOT",action:req.body.message||"Automated Bot Ping"}})}});
  res.json({{ok:true,bot:bot.bot_name,notified:true}});
}});

app.use("/api",async(req,res,next)=>{{
  try{{
    const a=req.headers.authorization||"";
    if(!a.startsWith("Bearer "))return res.status(401).json({{error:"Login required"}});
    const u=await fetch("{g_tok}"+a.slice(7));
    const d=await u.json();
    if(!u.ok||!d.sub)return res.status(401).json({{error:"Token invalid"}});
    req.uid=d.sub;req.email=d.email||"";req.name=d.name||req.email.split("@")[0];req.isAdmin=ADMINS.includes(req.email);
    req.userWs=path.join(BASE_WS,req.uid);if(!fs.existsSync(req.userWs))fs.mkdirSync(req.userWs,{{mode:0o700}});
    next();
  }}catch(e){{res.status(500).json({{error:e.message}});}}
}});

app.use("/preview/:uid",(req,res,next)=>{{express.static(path.join(BASE_WS,path.basename(req.params.uid)))(req,res,next);}});

// Vault (Uses personal key if saved, otherwise Railway MASTER_AI key automatically)
app.post("/api/vault",async(req,res)=>{{await fetch(SB_U+"/rest/v1/secure_vault",{{method:"POST",headers:sbH(),body:JSON.stringify({{user_uid:req.uid,key_name:"GEMINI_KEY",key_val:req.body.val}})}});res.json({{saved:true}});}});
app.get("/api/vault/status",async(req,res)=>{{const r=await(await fetch(SB_U+"/rest/v1/secure_vault?user_uid=eq."+req.uid+"&key_name=eq.GEMINI_KEY&select=key_name",{{headers:sbH()}})).json();res.json({{hasKey:(Array.isArray(r)&&r.length>0)||!!MASTER_AI,isMaster:!r?.length&&!!MASTER_AI}});}});

async function callGemini(uid,model,prompt){{
  const r=await(await fetch(SB_U+"/rest/v1/secure_vault?user_uid=eq."+uid+"&key_name=eq.GEMINI_KEY&select=key_val",{{headers:sbH()}})).json();
  const key=(Array.isArray(r)&&r.length)?r[0].key_val:MASTER_AI;
  if(!key)return {{error:"No Gemini API key configured on server or vault"}};
  const gr=await fetch("{g_ai}"+encodeURIComponent(model)+":generateContent?key="+encodeURIComponent(key),{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{contents:[{{parts:[{{text:prompt}}]}}]}})}});
  const raw=await gr.text();try{{return JSON.parse(raw);}}catch(e){{return {{error:"Upstream "+gr.status}};}}
}}

app.post("/api/ai",async(req,res)=>{{res.json(await callGemini(req.uid,req.body.model,req.body.prompt));}});

// Bots Endpoints (FastAPI credential generator + Supabase storage)
app.post("/api/bots",async(req,res)=>{{
  const creds=await(await fetch("http://127.0.0",{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{}})}})).json();
  const bot={{bot_id:"BOT-"+Date.now(),owner_uid:req.uid,owner_name:req.name,bot_name:req.body.name,client_id:creds.client_id,client_secret:creds.client_secret,bot_token:creds.bot_token,webhook_url:req.body.webhook||""}};
  await fetch(SB_U+"/rest/v1/kd_bots",{{method:"POST",headers:sbH(),body:JSON.stringify(bot)}});
  res.json({{ok:true,bot_id:bot.bot_id,client_id:bot.client_id}});
}});
app.get("/api/bots",async(req,res)=>{{
  const r=await(await fetch(SB_U+"/rest/v1/kd_bots?owner_uid=eq."+req.uid+"&select=bot_id,bot_name,client_id,bot_token,webhook_url,status,created_at",{{headers:sbH()}})).json();
  res.json(Array.isArray(r)?r:[]);
}});
app.delete("/api/bots/:id",async(req,res)=>{{await fetch(SB_U+"/rest/v1/kd_bots?bot_id=eq."+encodeURIComponent(req.params.id)+"&owner_uid=eq."+req.uid,{{method:"DELETE",headers:sbH()}});res.json({{deleted:true}});}});

// Custom AI Agents Studio + Global Publish Hub
app.post("/api/agents",async(req,res)=>{{
  const ag={{agent_id:"AG-"+Date.now(),owner_uid:req.uid,owner_name:req.name,agent_name:req.body.name,instructions:req.body.instructions,perms:req.body.perms||[],is_published:false}};
  await fetch(SB_U+"/rest/v1/kd_agents",{{method:"POST",headers:sbH(),body:JSON.stringify(ag)}});
  res.json({{ok:true,agent:ag}});
}});
app.get("/api/agents/mine",async(req,res)=>{{const r=await(await fetch(SB_U+"/rest/v1/kd_agents?owner_uid=eq."+req.uid+"&order=created_at.desc",{{headers:sbH()}})).json();res.json(Array.isArray(r)?r:[]);}});
app.get("/api/agents/public",async(req,res)=>{{const r=await(await fetch(SB_U+"/rest/v1/kd_agents?is_published=eq.true&order=created_at.desc",{{headers:sbH()}})).json();res.json(Array.isArray(r)?r:[]);}});
app.patch("/api/agents/:id/publish",async(req,res)=>{{await fetch(SB_U+"/rest/v1/kd_agents?agent_id=eq."+encodeURIComponent(req.params.id)+"&owner_uid=eq."+req.uid,{{method:"PATCH",headers:sbH(),body:JSON.stringify({{is_published:req.body.publish}})}});res.json({{ok:true}});}});
app.delete("/api/agents/:id",async(req,res)=>{{await fetch(SB_U+"/rest/v1/kd_agents?agent_id=eq."+encodeURIComponent(req.params.id)+"&owner_uid=eq."+req.uid,{{method:"DELETE",headers:sbH()}});res.json({{deleted:true}});}});
app.post("/api/agent/chat",async(req,res)=>{{
  const r=await(await fetch(SB_U+"/rest/v1/kd_agents?agent_id=eq."+encodeURIComponent(req.body.agent_id),{{headers:sbH()}})).json();
  if(!Array.isArray(r)||!r.length)return res.status(404).json({{error:"Agent not found"}});
  const ag=r[0];if(!ag.is_published&&ag.owner_uid!==req.uid)return res.status(403).json({{error:"Private Agent"}});
  const sys=`You are Custom AI Agent "${{ag.agent_name}}" created by ${{ag.owner_name}}. Instructions: ${{ag.instructions}}. Allowed Permissions: ${{JSON.stringify(ag.perms)}}. If an allowed action is requested, output JSON array \`\`\`json[{{"action":"write|read|delete|exec|open|close","target":"file_or_page","data":"code_or_cmd"}}]\`\`\`.`;
  res.json(await callGemini(req.uid,req.body.model||"gemini-2.5-flash",sys+"\\nUser: "+req.body.prompt));
}});

// Existing Workspace, Chats & SIEM Routes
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
const srv=app.listen(8080,"0.0.0.0",()=>console.log("Hybrid Express+FastAPI on 8080"));
srv.on("upgrade",(r,s,h)=>proxy.ws(r,s,h));
'''
open("server.js", "w").write(code)
print("HYBRID SERVER.JS READY!")
