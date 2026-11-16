from fastapi import FastAPI
from pydantic import BaseModel,Field
from agents.procurement_agent import ProcurementAgent
app=FastAPI(title='Local Procurement AI Agent',version='0.8.0');agent=ProcurementAgent()
class Chat(BaseModel):message:str=Field(min_length=1,max_length=10000);use_llm:bool=True
@app.get('/health')
def health():return {'status':'ok','phase':8,'local_only':True}
@app.post('/api/chat')
def chat(x:Chat):return agent.handle(x.message,x.use_llm).model_dump(mode='json')
