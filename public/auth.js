if(!localStorage.getItem("kd_ai_perm"))localStorage.setItem("kd_ai_perm","1");
localStorage.removeItem("kd_tok");
if(!localStorage.getItem("kd_user")&&!location.pathname.endsWith("login.html")&&!location.pathname.endsWith("legal.html"))location.replace("login.html");
async function logout(){await fetch("https://railway-up-production-f9a043db.up.railway.app/api/auth/logout",{method:"POST",credentials:"include"}).catch(()=>{});localStorage.removeItem("kd_user");location.replace("login.html");}
function kdFetch(u,o={}){o.credentials="include";return fetch(u,o);}
