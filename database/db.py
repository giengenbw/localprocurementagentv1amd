import os
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
def engine():
 url=os.getenv('DATABASE_URL','sqlite:///./data/procurement.db');path=url.removeprefix('sqlite:///')
 if url.startswith('sqlite:///'):Path(path).parent.mkdir(parents=True,exist_ok=True)
 return create_engine(url,connect_args={'check_same_thread':False} if url.startswith('sqlite') else {})
SessionLocal=sessionmaker(bind=engine(),expire_on_commit=False)
