from core.approval import require_approval
class MockOutlook:
 def __init__(self):self.drafts=[];self.sent=[]
 def create_draft(self,msg):self.drafts.append(msg);return {'id':str(len(self.drafts)),**msg}
 def send(self,draft_id,approval):require_approval(approval,'external email');self.sent.append(draft_id)
