const express=require("express"),cors=require("cors"),crypto=require("crypto"),fs=require("fs"),os=require("os"),path=require("path"),{exec}=require("child_process"),httpProxy=require("http-proxy");
const app=express(),proxy=httpProxy.createProxyServer({target:"http://127.0.0.1:7681",ws:true});
const ORIGIN="https://kalidroid-live.web.app",ADMINS=["sumitjilowa34@gmail.com","lram25850@gmail.com"],SB_U=process.env.SUPABASE_URL,SB_K=process.env.SUPABASE_KEY,MASTER_HUB=process.env.API_HUB_KEY||"",MASTER_GEM=process.env.GEMINI_API_KEY||"";
app.set("trust proxy",1);
app.use(cors({origin:ORIGIN,credentials:true,methods:["GET","POST","PATCH","DELETE","OPTIONS"],allowedHeaders:["Content-Type","Authorization"]}));
app.options("*",cors({origin:ORIGIN,credentials:true}));
app.use(express.json({limit:"15mb"}));
const BASE_WS="/workspace";if(!fs.existsSync(BASE_WS))fs.mkdirSync(BASE_WS,{mode:0o711});
const sbH=()=>({"apikey":SB_K,"Authorization":"Bearer "+SB_K,"Content-Type":"application/json","Prefer":"resolution=merge-duplicates"});
const getSid=req=>(req.headers.cookie||"").split(";").map(c=>c.trim()).find(c=>c.startsWith("kd_sid="))?.split("=")[1]||"";
const memSess=new Map();

app.post("/api/auth/session",async(req,res)=>{
  try{
    const u=await fetch("https://oauth2.googleapis.com/tokeninfo?id_token="+encodeURIComponent(req.body.idToken||""));
    const d=await u.json();
    if(!u.ok||!d.sub)return res.status(401).json({error:"Invalid Login Token"});
    const sid="KDS_"+crypto.randomBytes(32).toString("hex");
    const maxAge=7*24*60*60*1000;
    const sess={user_uid:d.sub,email:d.email||"",name:d.name||(d.email||"User").split("@")[0],is_admin:ADMINS.includes(d.email||""),expires_at:Date.now()+maxAge};
    memSess.set(sid,sess);
    await fetch("https://kalidroid-live-default-rtdb.firebaseio.com/sessions/"+sid+".json",{method:"PUT",body:JSON.stringify(sess)}).catch(()=>{});
    res.cookie("kd_sid",sid,{httpOnly:true,secure:true,sameSite:"none",maxAge,path:"/"});
    res.json({ok:true});
  }catch(e){res.status(500).json({error:e.message});}
});

app.post("/api/auth/logout",async(req,res)=>{
  const sid=getSid(req);
  if(sid){memSess.delete(sid);await fetch("https://kalidroid-live-default-rtdb.firebaseio.com/sessions/"+sid+".json",{method:"DELETE"}).catch(()=>{});}
  res.clearCookie("kd_sid",{httpOnly:true,secure:true,sameSite:"none",path:"/"});
  res.json({ok:true});
});

app.post("/bot/trigger/:token",async(req,res)=>{
  const r=await(await fetch("https://kalidroid-live-default-rtdb.firebaseio.com/bots.json")).json().catch(()=>({}));
  const bot=Object.values(r||{}).find(b=>b.bot_token===req.params.token);
  if(!bot)return res.status(401).json({error:"Invalid Bot Token"});
  await fetch(SB_U+"/rest/v1/siem_logs",{method:"POST",headers:sbH(),body:JSON.stringify({user_name:"BOT:"+bot.bot_name,role:"BOT",action:req.body.message||"Bot Ping"})}).catch(()=>{});
  res.json({ok:true,bot:bot.bot_name});
});

// Dual Auth: Accepts 7-Day HttpOnly Cookie OR Live Firebase Bearer Token
app.use("/api",async(req,res,next)=>{
  try{
    const sid=getSid(req);
    if(sid){
      let sess=memSess.get(sid);
      if(!sess){const r=await(await fetch("https://kalidroid-live-default-rtdb.firebaseio.com/sessions/"+sid+".json")).json().catch(()=>null);if(r&&r.user_uid){sess=r;memSess.set(sid,sess);}}
      if(sess&&sess.expires_at>Date.now()){
        req.uid=sess.user_uid;req.email=sess.email;req.name=sess.name;req.isAdmin=sess.is_admin;
        req.userWs=path.join(BASE_WS,req.uid);if(!fs.existsSync(req.userWs))fs.mkdirSync(req.userWs,{mode:0o700});
        return next();
      }
    }
    const a=req.headers.authorization||"";
    if(a.startsWith("Bearer ")&&a.length>20){
      const u=await fetch("https://oauth2.googleapis.com/tokeninfo?id_token="+encodeURIComponent(a.slice(7)));
      const d=await u.json();
      if(u.ok&&d.sub){
        req.uid=d.sub;req.email=d.email||"";req.name=d.name||req.email.split("@")[0];req.isAdmin=ADMINS.includes(req.email);
        req.userWs=path.join(BASE_WS,req.uid);if(!fs.existsSync(req.userWs))fs.mkdirSync(req.userWs,{mode:0o700});
        return next();
      }
    }
    return res.status(401).json({error:"Please login again"});
  }catch(e){res.status(500).json({error:e.message});}
});
app.use("/preview/:uid",(req,res,next)=>{express.static(path.join(BASE_WS,path.basename(req.params.uid)))(req,res,next);});
app.post("/api/vault",async(req,res)=>{await fetch("https://kalidroid-live-default-rtdb.firebaseio.com/vault/"+req.uid+"/"+(req.body.key_name||"API_HUB_KEY")+".json",{method:"PUT",body:JSON.stringify(req.body.val)});res.json({saved:true});});
app.get("/api/vault/status",async(req,res)=>{const r=await(await fetch("https://kalidroid-live-default-rtdb.firebaseio.com/vault/"+req.uid+".json")).json().catch(()=>null);res.json({hasKey:!!r||!!MASTER_HUB||!!MASTER_GEM,isMaster:!r&&(!!MASTER_HUB||!!MASTER_GEM)});});

async function runUnifiedAI(uid,provider,model,messages,temperature=0.7){
  const map=(await(await fetch("https://kalidroid-live-default-rtdb.firebaseio.com/vault/"+uid+".json")).json().catch(()=>null))||{};
  const hubKey=map.API_HUB_KEY||MASTER_HUB,gemKey=map.GEMINI_KEY||MASTER_GEM;
  if(hubKey){
    const hr=await fetch("https://xgpt10.cloud.run/api/v1/chat/completions",{method:"POST",headers:{"Authorization":"Bearer "+hubKey,"Content-Type":"application/json"},body:JSON.stringify({provider,model,messages,temperature,stream:false})});
    const raw=await hr.text();try{return {status:hr.status,data:JSON.parse(raw)};}catch(e){return {status:502,data:{error:"Hub: "+raw.slice(0,120)}};}
  }
  if(gemKey){
    const prompt=messages.map(m=>m.role+": "+m.content).join("\n");
    const gm=model.startsWith("gemini-")?model:"gemini-2.5-flash";
    const gr=await fetch("https://generativelanguage.googleapis.com/v1beta/models/"+encodeURIComponent(gm)+":generateContent?key="+encodeURIComponent(gemKey),{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({contents:[{parts:[{text:prompt}]}],generationConfig:{temperature}})});
    const gd=await gr.json();
    const txt=gd.candidates?.[0]?.content?.parts?.[0]?.text||gd.error?.message||"No reply";
    return {status:gr.status,data:{choices:[{message:{role:"assistant",content:txt}}]}};
  }
  return {status:400,data:{error:"Save API Hub Key or Gemini Key first!"}};
}

app.post("/api/v1/chat/completions",async(req,res)=>{
  try{
    const {provider="gemini",model="gemini-3.8-flash",messages=[],temperature=0.7,stream=false}=req.body;
    if(stream){
      const map=(await(await fetch("https://kalidroid-live-default-rtdb.firebaseio.com/vault/"+req.uid+".json")).json().catch(()=>null))||{};
      const hubKey=map.API_HUB_KEY||MASTER_HUB;
      if(hubKey){
        const hr=await fetch("https://xgpt10.cloud.run/api/v1/chat/completions",{method:"POST",headers:{"Authorization":"Bearer "+hubKey,"Content-Type":"application/json"},body:JSON.stringify({provider,model,messages,temperature,stream:true})});
        res.setHeader("Content-Type","text/event-stream");res.setHeader("Cache-Control","no-cache");
        const reader=hr.body.getReader();while(true){const {done,value}=await reader.read();if(done)break;res.write(value);}return res.end();
      }
    }
    const out=await runUnifiedAI(req.uid,provider,model,messages,temperature);
    res.status(out.status).json(out.data);
  }catch(e){res.status(500).json({error:e.message});}
});

app.post("/api/ai",async(req,res)=>{
  const out=await runUnifiedAI(req.uid,req.body.provider||"gemini",req.body.model||"gemini-3.8-flash",[{role:"user",content:req.body.prompt}],0.7);
  const txt=out.data.choices?.[0]?.message?.content||out.data.error?.message||out.data.error||JSON.stringify(out.data);
  res.json({candidates:[{content:{parts:[{text:txt}]}}]});
});

// Bots (100% Working via Node Crypto + Realtime Cloud Store)
app.post("/api/bots",async(req,res)=>{
  const bot_id="BOT-"+Date.now();
  const client_id="KD_CID_"+crypto.randomBytes(8).toString("hex");
  const client_secret="KD_SEC_"+crypto.randomBytes(24).toString("hex");
  const bot_token="KDBOT."+client_id+"."+crypto.randomBytes(24).toString("hex");
  const bot={bot_id,owner_uid:req.uid,owner_name:req.name,bot_name:req.body.name||"Bot",client_id,client_secret,bot_token,webhook_url:req.body.webhook||"",status:"ACTIVE",created_at:Date.now()};
  await fetch("https://kalidroid-live-default-rtdb.firebaseio.com/bots/"+bot_id+".json",{method:"PUT",body:JSON.stringify(bot)});
  res.json({ok:true,bot_id,client_id});
});
app.get("/api/bots",async(req,res)=>{
  const r=await(await fetch("https://kalidroid-live-default-rtdb.firebaseio.com/bots.json")).json().catch(()=>({}));
  const list=Object.values(r||{}).filter(b=>b.owner_uid===req.uid).map(({client_secret,...rest})=>rest);
  res.json(list);
});
app.delete("/api/bots/:id",async(req,res)=>{
  const r=await(await fetch("https://kalidroid-live-default-rtdb.firebaseio.com/bots/"+encodeURIComponent(req.params.id)+".json")).json().catch(()=>null);
  if(r&&r.owner_uid===req.uid)await fetch("https://kalidroid-live-default-rtdb.firebaseio.com/bots/"+encodeURIComponent(req.params.id)+".json",{method:"DELETE"});
  res.json({deleted:true});
});

// AI Agents Studio & Global Published Hub (100% Working)
app.post("/api/agents",async(req,res)=>{
  const agent_id="AG-"+Date.now();
  const ag={agent_id,owner_uid:req.uid,owner_name:req.name,agent_name:req.body.name||"Agent",instructions:req.body.instructions||"",perms:req.body.perms||[],is_published:false,created_at:Date.now()};
  await fetch("https://kalidroid-live-default-rtdb.firebaseio.com/agents/"+agent_id+".json",{method:"PUT",body:JSON.stringify(ag)});
  res.json({ok:true,agent:ag});
});
app.get("/api/agents/mine",async(req,res)=>{
  const r=await(await fetch("https://kalidroid-live-default-rtdb.firebaseio.com/agents.json")).json().catch(()=>({}));
  res.json(Object.values(r||{}).filter(a=>a.owner_uid===req.uid));
});
app.get("/api/agents/public",async(req,res)=>{
  const r=await(await fetch("https://kalidroid-live-default-rtdb.firebaseio.com/agents.json")).json().catch(()=>({}));
  res.json(Object.values(r||{}).filter(a=>a.is_published===true));
});
app.patch("/api/agents/:id/publish",async(req,res)=>{
  const r=await(await fetch("https://kalidroid-live-default-rtdb.firebaseio.com/agents/"+encodeURIComponent(req.params.id)+".json")).json().catch(()=>null);
  if(r&&r.owner_uid===req.uid)await fetch("https://kalidroid-live-default-rtdb.firebaseio.com/agents/"+encodeURIComponent(req.params.id)+".json",{method:"PATCH",body:JSON.stringify({is_published:!!req.body.publish})});
  res.json({ok:true});
});
app.delete("/api/agents/:id",async(req,res)=>{
  const r=await(await fetch("https://kalidroid-live-default-rtdb.firebaseio.com/agents/"+encodeURIComponent(req.params.id)+".json")).json().catch(()=>null);
  if(r&&r.owner_uid===req.uid)await fetch("https://kalidroid-live-default-rtdb.firebaseio.com/agents/"+encodeURIComponent(req.params.id)+".json",{method:"DELETE"});
  res.json({deleted:true});
});
app.post("/api/agent/chat",async(req,res)=>{
  const ag=await(await fetch("https://kalidroid-live-default-rtdb.firebaseio.com/agents/"+encodeURIComponent(req.body.agent_id)+".json")).json().catch(()=>null);
  if(!ag)return res.status(404).json({error:"Agent not found"});
  if(!ag.is_published&&ag.owner_uid!==req.uid)return res.status(403).json({error:"Private Agent"});
  const out=await runUnifiedAI(req.uid,req.body.provider||"gemini",req.body.model||"gemini-3.8-flash",[{role:"system",content:`You are ${ag.agent_name}. Instructions: ${ag.instructions}. Perms: ${JSON.stringify(ag.perms)}`},{role:"user",content:req.body.prompt}],0.7);
  const txt=out.data.choices?.[0]?.message?.content||out.data.error||"";
  res.json({candidates:[{content:{parts:[{text:txt}]}}]});
});

app.post("/api/chats",async(req,res)=>{await fetch("https://kalidroid-live-default-rtdb.firebaseio.com/ai_chats/"+req.uid+".json",{method:"POST",body:JSON.stringify({...req.body,ts:Date.now()})}).catch(()=>{});res.json({ok:true});});
app.get("/api/chats",async(req,res)=>{const r=await(await fetch("https://kalidroid-live-default-rtdb.firebaseio.com/ai_chats/"+req.uid+".json")).json().catch(()=>({}));res.json(Object.values(r||{}).reverse().slice(0,30));});
app.get("/api/files",async(req,res)=>{res.json(fs.readdirSync(req.userWs));});
app.get("/api/file",async(req,res)=>{const p=path.join(req.userWs,path.basename(req.query.name));res.json({content:fs.existsSync(p)?fs.readFileSync(p,"utf8"):""});});
app.post("/api/file",async(req,res)=>{fs.writeFileSync(path.join(req.userWs,path.basename(req.body.name)),req.body.content,{mode:0o600});res.json({ok:true});});
app.delete("/api/file",async(req,res)=>{try{fs.unlinkSync(path.join(req.userWs,path.basename(req.query.name)));}catch(e){}res.json({deleted:true});});
app.post("/api/exec",(req,res)=>exec(req.body.cmd,{cwd:req.userWs,timeout:10000},(e,out,err)=>res.json({out:out||err||e?.message||"Done"})));
app.post("/api/log",async(req,res)=>{await fetch(SB_U+"/rest/v1/siem_logs",{method:"POST",headers:sbH(),body:JSON.stringify({user_name:req.email,role:req.isAdmin?"ADMIN":"DEV",action:req.body.action})}).catch(()=>{});res.json({ok:true});});
app.get("/api/logs",async(req,res)=>{const q=req.isAdmin?"":"user_name=eq."+encodeURIComponent(req.email)+"&";const r=await fetch(SB_U+"/rest/v1/siem_logs?"+q+"select=*&order=id.desc&limit=15",{headers:sbH()});res.json(await r.json());});
app.get("/api/sysinfo",(req,res)=>{res.json({hostname:"ISOLATED-NODE",cpus:os.cpus().length,load:os.loadavg()[0].toFixed(2),totalMem:(os.totalmem()/1073741824).toFixed(2),freeMem:(os.freemem()/1073741824).toFixed(2),temp:"Container Sensor",localIp:"Private",extIp:"Protected"});});
const dlBuf=Buffer.alloc(1024*1024,"A");app.get("/api/ping",(req,res)=>res.send("1"));app.get("/api/download",(req,res)=>res.send(dlBuf));
app.post("/api/fetch",async(req,res)=>{try{const r=await fetch(req.body.url,{method:req.body.method||"GET"});res.json({status:r.status,data:await r.text()});}catch(e){res.status(500).json({error:e.message});}});
app.use("/",(req,res)=>proxy.web(req,res));
const srv=app.listen(8080,"0.0.0.0",()=>console.log("All-In-One Server Live on 8080"));
srv.on("upgrade",(r,s,h)=>proxy.ws(r,s,h));
