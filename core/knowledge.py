import hashlib,re,sqlite3
from pathlib import Path
class KnowledgeStore:
 def __init__(self,path="data/knowledge.db"):
  self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
  with sqlite3.connect(self.path) as c:c.executescript("CREATE TABLE IF NOT EXISTS documents(id TEXT PRIMARY KEY,name TEXT,sha TEXT UNIQUE);CREATE VIRTUAL TABLE IF NOT EXISTS chunks USING fts5(document_id UNINDEXED,name UNINDEXED,idx UNINDEXED,text,tokenize='unicode61');")
 def ingest(self,name,text):
  sha=hashlib.sha256(text.encode()).hexdigest();parts=[text[i:i+1200] for i in range(0,len(text),1050)]
  with sqlite3.connect(self.path) as c:
   if c.execute('select id from documents where sha=?',(sha,)).fetchone():return {"duplicate":True,"chunks":0}
   c.execute('insert into documents values(?,?,?)',(sha[:16],name,sha));c.executemany('insert into chunks values(?,?,?,?)',[(sha[:16],name,i,x) for i,x in enumerate(parts)])
  return {"duplicate":False,"chunks":len(parts)}
 def search(self,q,limit=5):
  terms=re.findall(r'[\w.-]{2,}',q);expr=' OR '.join('"'+x.replace('"','')+'"' for x in terms[:12])
  if not expr:return []
  with sqlite3.connect(self.path) as c:rows=c.execute('select name,idx,text from chunks where chunks match ? limit ?',(expr,limit)).fetchall()
  return [{"citation":f"[{x[0]}#chunk-{x[1]}]","text":x[2]} for x in rows]
