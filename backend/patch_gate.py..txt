m = open("main.py", encoding="utf-8").read()
if "access_gate" in m:
    print("ALREADY DONE")
    raise SystemExit

m += '''

import os as _os

from fastapi import Request
from fastapi.responses import JSONResponse


@app.middleware("http")
async def access_gate(request: Request, call_next):
    code = _os.getenv("ACCESS_CODE")
    open_paths = ("/health", "/docs", "/openapi.json")
    if code and request.method != "OPTIONS" and request.url.path not in open_paths:
        if request.headers.get("x-access-code") != code:
            return JSONResponse(
                {"detail": "Access code galat ya missing"},
                status_code=401,
                headers={"Access-Control-Allow-Origin": "*"},
            )
    return await call_next(request)
'''
open("main.py", "w", encoding="utf-8").write(m)
print("patched" if "access_gate" in m else "NO CHANGE")