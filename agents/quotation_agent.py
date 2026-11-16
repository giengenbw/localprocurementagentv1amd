from decimal import Decimal
def compare_quotes(rows):
 if not rows:return []
 if len({x['currency'] for x in rows})>1:raise ValueError('Currency conversion required')
 low=min(Decimal(str(x['unit_price'])) for x in rows);out=[]
 for x in rows:
  p=Decimal(str(x['unit_price']));q=Decimal(str(x['quantity']));out.append({**x,'total':p*q,'deviation_pct':(p-low)/low*100 if low else Decimal(0)})
 return sorted(out,key=lambda x:x['unit_price'])
