if(!localStorage.getItem("kd_ai_perm"))localStorage.setItem("kd_ai_perm","1");
if(!localStorage.getItem("kd_user")&&!location.pathname.endsWith("login.html")&&!location.pathname.endsWith("legal.html"))location.replace("login.html");
function logout(){localStorage.removeItem("kd_user");localStorage.removeItem("kd_tok");location.replace("login.html");}
let _ap=null;
function getLiveTok(){
  if(!_ap)_ap=import("https://www.gstatic.com/firebasejs/10.12.2/firebase-app.js").then(async({initializeApp})=>{const{getAuth,onAuthStateChanged}=await import("https://www.gstatic.com/firebasejs/10.12.2/firebase-auth.js");const a=getAuth(initializeApp(window.FB_CFG));return new Promise(r=>onAuthStateChanged(a,async u=>r(u?await u.getIdToken():localStorage.getItem("kd_tok"))));}).catch(()=>localStorage.getItem("kd_tok"));
  return _ap;
}
async function kdFetch(u,o={}){const t=await getLiveTok();if(t)localStorage.setItem("kd_tok",t);o.headers={...(o.headers||{}),"Authorization":"Bearer "+(t||"")};return fetch(u,o);}
