s = chr(47)
API = "https:" + s + s + "railway-up-production-f9a043db." + "up.railway.app"
W = "www." + "gstatic.com"
A = f"https:{s}{s}{W}{s}firebasejs{s}10.12.2{s}firebase-app.js"
B = f"https:{s}{s}{W}{s}firebasejs{s}10.12.2{s}firebase-auth.js"
C = f"https:{s}{s}{W}{s}firebasejs{s}10.12.2{s}firebase-database.js"

html = f'''<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no"><title>Kalidroid Login</title><script src="cfg.js"></script><style>*{{box-sizing:border-box}}body{{margin:0;background:#04070b;color:#e6edf3;font-family:monospace;padding:16px;display:flex;justify-content:center;align-items:center;min-height:100vh}}.card{{max-width:410px;width:100%;background:#0b1118;border:1px solid #00ff88;padding:22px;border-radius:12px;box-shadow:0 0 25px rgba(0,255,136,.2)}}h2{{color:#00ff88;margin-top:0;text-align:center}}input,button{{width:100%;padding:12px;margin:6px 0;border-radius:6px;font-family:monospace}}input{{background:#04070b;border:1px solid #333;color:#00ff88}}button{{background:#00ff88;color:#000;border:none;font-weight:bold;cursor:pointer}}.sec{{background:#111922;color:#00ff88;border:1px solid #00ff88}}.gbtn{{background:#fff;color:#000;border:2px solid #00ff88;margin-top:8px}}</style></head><body><div class="card"><h2>KALIDROID SIEM OS</h2><input id="nm" placeholder="Display Name (for new account)"><input id="em" type="email" placeholder="Developer Email"><input id="pw" type="password" placeholder="Password (min 6 chars)"><button id="btnIn">DEVELOPER LOGIN</button><button id="btnUp" class="sec">CREATE NEW ACCOUNT</button><button id="btnRst" style="background:transparent;color:#8b949e;border:1px solid #333;font-size:11px">FORGOT / RESET PASSWORD</button><hr style="border-color:#222;margin:12px 0"><button id="gb" class="gbtn">ADMIN GOOGLE SIGN-IN</button><p id="err" style="color:#ff5555;font-size:12px;text-align:center"></p><p style="font-size:11px;text-align:center"><a href="legal.html" style="color:#00ff88">Privacy, Terms & License</a></p></div>
<script type="module">
import{{initializeApp}}from"{A}";import{{getAuth,signInWithEmailAndPassword,createUserWithEmailAndPassword,sendPasswordResetEmail,updateProfile,signInWithPopup,signOut,GoogleAuthProvider}}from"{B}";import{{getDatabase,ref,get,set,update}}from"{C}";
const app=initializeApp(window.FB_CFG),auth=getAuth(app),db=getDatabase(app),ADM=["sumitjilowa34@gmail.com","lram25850@gmail.com"];
async function go(u){{
  err.style.color="#00ff88";err.textContent="Starting 7-Day Session...";
  const adm=ADM.includes(u.email),t=await u.getIdToken(),name=u.displayName||nm.value.trim()||u.email.split("@")[0];
  try{{const r=ref(db,"users/"+u.uid),sn=await get(r),now=Date.now();if(!sn.exists())await set(r,{{uid:u.uid,name,email:u.email,role:adm?"SUPER ADMIN":"Developer",joinedAt:now,lastLogin:now}});else await update(r,{{lastLogin:now}});}}catch(e){{}}
  await fetch("{API}/api/auth/session",{{method:"POST",credentials:"include",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{idToken:t}})}}).catch(()=>{{}});
  localStorage.setItem("kd_user",JSON.stringify({{uid:u.uid,name,email:u.email,role:adm?"SUPER ADMIN":"Developer",tok:t}}));
  window.location.href="index.html";
}}
btnIn.onclick=async()=>{{err.style.color="#ff5555";err.textContent="Logging in...";try{{const r=await signInWithEmailAndPassword(auth,em.value.trim(),pw.value);await go(r.user);}}catch(e){{err.textContent=e.code==="auth/invalid-credential"?"Wrong password or account not created yet! Tap CREATE NEW ACCOUNT below.":e.message;}}}};
btnUp.onclick=async()=>{{err.style.color="#ff5555";err.textContent="Creating account...";try{{const r=await createUserWithEmailAndPassword(auth,em.value.trim(),pw.value);if(nm.value.trim())await updateProfile(r.user,{{displayName:nm.value.trim()}});await go(r.user);}}catch(e){{err.textContent=e.message;}}}};
btnRst.onclick=async()=>{{if(!em.value.trim())return err.textContent="Enter your email above first!";try{{await sendPasswordResetEmail(auth,em.value.trim());err.style.color="#00ff88";err.textContent="Password reset email sent to "+em.value.trim();}}catch(e){{err.textContent=e.message;}}}};
gb.onclick=async()=>{{err.style.color="#ff5555";err.textContent="Connecting Google...";try{{const r=await signInWithPopup(auth,new GoogleAuthProvider());if(!ADM.includes(r.user.email)){{await signOut(auth);err.textContent="Admin Gmail Only!";return;}}await go(r.user);}}catch(e){{err.textContent=e.message;}}}};
</script></body></html>'''
open("public/login.html", "w").write(html)
print("LOGIN WITH RESET READY!")
