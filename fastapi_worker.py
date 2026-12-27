from fastapi import FastAPI
import secrets, hashlib
app = FastAPI()
@app.post("/gen-bot")
def gen_bot(data: dict):
    cid = "KD_CID_" + secrets.token_hex(8)
    sec = "KD_SEC_" + secrets.token_urlsafe(24)
    tok = "KDBOT." + cid + "." + secrets.token_urlsafe(32)
    return {"client_id": cid, "client_secret": sec, "bot_token": tok}
