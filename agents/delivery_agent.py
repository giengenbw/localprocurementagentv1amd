from dataclasses import dataclass
from datetime import date
@dataclass(frozen=True)
class DeliveryAssessment:status:str;difference_days:int|None;days_overdue:int;requires_reminder:bool
def assess_delivery(requested,confirmed,confirmation_received,today=None):
 today=today or date.today()
 if not confirmation_received or confirmed is None:return DeliveryAssessment('missing_confirmation',None,max((today-requested).days,0),True)
 diff=(requested-confirmed).days; overdue=max((today-confirmed).days,0)
 if overdue:return DeliveryAssessment('overdue',diff,overdue,True)
 if diff<0:return DeliveryAssessment('confirmed_late',diff,0,True)
 return DeliveryAssessment('on_time',diff,0,False)
