from datetime import date
from decimal import Decimal
import pytest
from core.parser import deterministic_extract
from core.workflow import build_plan
from core.runtime import HardwareProfile,select_model
from agents.quotation_agent import compare_quotes
from agents.delivery_agent import assess_delivery
def test_parse():
 r=deterministic_extract('Material 123456, 10 Stück, Liefertermin 15.12.2026');assert r.material_number=='123456' and r.quantity==10 and str(r.delivery_date)=='2026-12-15'
def test_missing():assert 'material_number' in build_plan(deterministic_extract('Bestellung')).missing_fields
def test_model():
 m=select_model(HardwareProfile(15.28,325.37,.5,6));assert m.name.startswith('Qwen3-1.7B') and m.threads==6 and m.context==4096
def test_quote():assert compare_quotes([{'currency':'EUR','unit_price':'10','quantity':'2'}])[0]['total']==Decimal('20')
def test_delivery():assert assess_delivery(date(2026,1,1),date(2026,1,3),True,date(2025,12,1)).difference_days==-2
