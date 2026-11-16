from core.llm import LocalLLMClient
from core.parser import deterministic_extract
from core.workflow import build_plan
class ProcurementAgent:
 def __init__(self):self.llm=LocalLLMClient()
 def handle(self,text,use_llm=True):
  try:req=self.llm.extract_purchase_request(text) if use_llm else deterministic_extract(text)
  except Exception:req=deterministic_extract(text)
  return build_plan(req)
