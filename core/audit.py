import hashlib,json,os
from datetime import datetime,timezone
from pathlib import Path
def audit(event,actor="system",details=None):
 p=Path(os.getenv("AUDIT_LOG_PATH","data/audit.jsonl"));p.parent.mkdir(parents=True,exist_ok=True);prev="0"*64
 if p.exists() and p.stat().st_size:prev=json.loads(p.read_text(encoding="utf-8").splitlines()[-1])["hash"]
 row={"timestamp":datetime.now(timezone.utc).isoformat(),"event":event,"actor":actor,"details":details or {},"previous_hash":prev};row["hash"]=hashlib.sha256(json.dumps(row,sort_keys=True,default=str).encode()).hexdigest()
 with p.open('a',encoding='utf-8') as f:f.write(json.dumps(row,ensure_ascii=False)+"\n")
 return row
