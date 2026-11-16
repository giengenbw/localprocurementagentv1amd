from core.approval import require_approval
class MockSAPGateway:
 def preview_po(self,req):return {"transaction":"ME21N","data":req.model_dump(mode='json'),"saved":False}
 def save_po(self,preview,approval):require_approval(approval,'SAP save');return 'MOCK-NOT-CREATED'
class SAPGUIGateway:
 def __init__(self,dry_run=True):self.dry_run=dry_run
 def save_po(self,preview,approval):require_approval(approval,'real SAP save');raise NotImplementedError('Real SAP save intentionally disabled')
