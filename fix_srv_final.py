s = chr(47)
origin = "https:" + s + s + "kalidroid-live." + "web.app"
g_tok = "https:" + s + s + "oauth2." + "googleapis.com" + s + "tokeninfo?id_token="
g_ai = "https:" + s + s + "generativelanguage." + "googleapis.com" + s + "v1beta" + s + "models" + s

code = f'''const express=require("express"),cors=require("cors"),fs=require("fs"),os=require("os"),path=require("path"),{{exec}}=require("child_process"),httpProxy=require("http-proxy");
const app=express(),proxy=httpProxy.createProxyServer({{target:"http://127.0.0.1:7681",ws:true}});
const ORIGIN="{origin}",ADMINS=["sumitjilowa34@gmail.com","lram25850@gmail.com"],SB_U=process.env.SUPABASE_URL,SB_K=process.env.SUPABASE_KEY;
app.use(cors({{origin:ORIGIN,credentials:true,methods:["GET","POST","DELETE","OPTIONS"],allowedHeaders:["Content-Type","Authorization"]}}));
app.options("*",cors({{origin:ORIGIN,credentials:true}}));
app.use(express.json({{limit:"15mb"}}));
const BASE_WS="/workspace";if(!fs.existsSync(BASE_WS))fs.mkdirSync(BASE_WS,{{mode:0o711}});
const sbH=()=>({{"apikey":SB_K,"Authorization":"Bearer "+SB_K,"Content-Type":"application/json","Prefer":"resolution=merge-duplicates"}});

app.use("/api",async(req,res,next)=>{{
  try{{
    const a=req.headers.authorization||"";
    if(!a.startsWith("Bearer "))return res.status(401).json({{error:"Login required"}});
    const t=a.slice(7);
    const u=await fetch("{g_tok}"+t);
    const d=await u.json();
    if(!u.ok||!d.sub)return res.status(401).json({{error:"Session expired. Please Logout and Login again."}});
    req.uid=d.sub;req.email=d.email||"";req.isAdmin=ADMINS.includes(req.email);
    req.userWs=path.join(BASE_WS,req.uid);
    if(!fs.existsSync(req.userWs))fs.mkdirSync(req.userWs,{{mode:0o700}});
    next();
  }}catch(e){{res.status(500).json({{error:"Auth check failed: "+e.message}});}}
}});

app.use("/preview/:uid",(req,res,next)=>{{express.static(path.join(BASE_WS,path.basename(req.params.uid)))(req,res,next);}});

app.post("/api/vault",async(req,res)=>{{
  try{{
    await fetch(SB_U+"/rest/v1/secure_vault",{{method:"POST",headers:sbH(),body:JSON.stringify({{user_uid:req.uid,key_name:"GEMINI_KEY",key_val:req.body.val}})}});
    res.json({{saved:true}});
  }}catch(e){{res.status(500).json({{error:e.message}});}}
}});

app.get("/api/vault/status",async(req,res)=>{{
  try{{
    const r=await(await fetch(SB_U+"/rest/v1/secure_vault?user_uid=eq."+req.uid+"&key_name=eq.GEMINI_KEY&select=key_name",{{headers:sbH()}})).json();
    res.json({{hasKey:Array.isArray(r)&&r.length>0}});
  }}catch(e){{res.json({{hasKey:false}});}}
}});

app.post("/api/ai",async(req,res)=>{{
  try{{
    const r=await(await fetch(SB_U+"/rest/v1/secure_vault?user_uid=eq."+req.uid+"&key_name=eq.GEMINI_KEY&select=key_val",{{headers:sbH()}})).json();
    if(!Array.isArray(r)||!r.length)return res.status(400).json({{error:"Please paste & save your personal Gemini API Key first!"}});
    const url="{g_ai}"+encodeURIComponent(req.body.model)+":generateContent?key="+encodeURIComponent(r[0].key_val);
    const gr=await fetch(url,{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{contents:[{{parts:[{{text:req.body.prompt}}]}}]}})}});
    const raw=await gr.text();
    try{{res.status(gr.status).json(JSON.parse(raw));}}catch(pe){{res.status(502).json({{error:"Upstream non-JSON ("+gr.status+"): "+raw.slice(0,120)}});}}
  }}catch(e){{res.status(500).json({{error:"AI Proxy Error: "+e.message}});}}
}});

app.post("/api/chats",async(req,res)=>{{await fetch(SB_U+"/rest/v1/ai_chats",{{method:"POST",headers:sbH(),body:JSON.stringify({{...req.body,user_uid:req.uid}})}}).catch(()=>{{}});res.json({{ok:true}});}});
app.get("/api/chats",async(req,res)=>{{const r=await fetch(SB_U+"/rest/v1/ai_chats?user_uid=eq."+req.uid+"&select=*&order=id.desc&limit=30",{{headers:sbH()}});res.json(await r.json());}});
app.get("/api/files",async(req,res)=>{{const r=await(await fetch(SB_U+"/rest/v1/workspace_files?user_uid=eq."+req.uid+"&select=file_name",{{headers:sbH()}})).json();res.json(Array.isArray(r)?r.map(x=>x.file_name):[]);}});
app.get("/api/file",async(req,res)=>{{const n=path.basename(req.query.name);const r=await(await fetch(SB_U+"/rest/v1/workspace_files?user_uid=eq."+req.uid+"&file_name=eq."+encodeURIComponent(n),{{headers:sbH()}})).json();res.json({{content:r[0]?.content||""}});}});
app.post("/api/file",async(req,res)=>{{const n=path.basename(req.body.name);fs.writeFileSync(path.join(req.userWs,n),req.body.content,{{mode:0o600}});await fetch(SB_U+"/rest/v1/workspace_files",{{method:"POST",headers:sbH(),body:JSON.stringify({{user_uid:req.uid,file_name:n,content:req.body.content,updated_by:req.email}})}});res.json({{ok:true}});}});
app.delete("/api/file",async(req,res)=>{{const n=path.basename(req.query.name);try{{fs.unlinkSync(path.join(req.userWs,n));}}catch(e){{}}await fetch(SB_U+"/rest/v1/workspace_files?user_uid=eq."+req.uid+"&file_name=eq."+encodeURIComponent(n),{{method:"DELETE",headers:sbH()}});res.json({{deleted:true}});}});
app.post("/api/exec",(req,res)=>exec(req.body.cmd,{{cwd:req.userWs,timeout:10000}},(e,out,err)=>res.json({{out:out||err||e?.message||"Done"}})));
app.post("/api/log",async(req,res)=>{{await fetch(SB_U+"/rest/v1/siem_logs",{{method:"POST",headers:sbH(),body:JSON.stringify({{user_name:req.email,role:req.isAdmin?"ADMIN":"DEV",action:req.body.action}})}}).catch(()=>{{}});res.json({{ok:true}});}});
app.get("/api/logs",async(req,res)=>{{const q=req.isAdmin?"":"user_name=eq."+encodeURIComponent(req.email)+"&";const r=await fetch(SB_U+"/rest/v1/siem_logs?"+q+"select=*&order=id.desc&limit=15",{{headers:sbH()}});res.json(await r.json());}});
app.get("/api/sysinfo",(req,res)=>{{res.json({{hostname:"ISOLATED-NODE",cpus:os.cpus().length,load:os.loadavg()[0].toFixed(2),totalMem:(os.totalmem()/1073741824).toFixed(2),freeMem:(os.freemem()/1073741824).toFixed(2),temp:"41.0 °C",localIp:"Isolated",extIp:"Protected"}});}});
const dlBuf=Buffer.alloc(1024*1024,"A");app.get("/api/ping",(req,res)=>res.send("1"));app.get("/api/download",(req,res)=>res.send(dlBuf));
app.post("/api/fetch",async(req,res)=>{{try{{const r=await fetch(req.body.url,{{method:req.body.method||"GET"}});res.json({{status:r.status,data:await r.text()}});}}catch(e){{res.status(500).json({{error:e.message}});}}}});
app.use("/api",(req,res)=>res.status(404).json({{error:"API endpoint not found"}}));
app.use("/",(req,res)=>proxy.web(req,res));
const srv=app.listen(8080,"0.0.0.0",()=>console.log("All systems live on 8080"));
srv.on("upgrade",(r,s,h)=>proxy.ws(r,s,h));
'''
open("server.js", "w").write(code)
print("FINAL SERVER.JS READY!")
