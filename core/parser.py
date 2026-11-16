import re
from datetime import date
from decimal import Decimal
from core.models import PurchaseRequest,Language
def deterministic_extract(text):
 lang=Language.zh if re.search(r"[\u4e00-\u9fff]",text) else Language.en if re.search(r"\b(create|material|delivery)\b",text,re.I) else Language.de
 m=re.search(r"(?:material(?:nummer|\s*no\.?)?|物料(?:号|编号)?)\s*[:#]?\s*([A-Z0-9-]{3,30})",text,re.I); material=m.group(1) if m else None
 q=re.search(r"(\d+(?:[.,]\d+)?)\s*(stück|stk\.?|pcs?|pieces?|个|件)\b",text,re.I); qty=Decimal(q.group(1).replace(',','.')) if q else None; unit='ST' if q else None
 d=None
 for p,order in [(r"(\d{1,2})\.(\d{1,2})\.(\d{4})",'dmy'),(r"(\d{4})-(\d{1,2})-(\d{1,2})",'ymd')]:
  x=re.search(p,text)
  if x:
   try:d=date(int(x.group(3) if order=='dmy' else x.group(1)),int(x.group(2)),int(x.group(1) if order=='dmy' else x.group(3)))
   except ValueError:pass
   break
 return PurchaseRequest(material_number=material,quantity=qty,unit=unit,delivery_date=d,language=lang)
