import pytest
from core.models import ApprovalStatus,PurchaseRequest
from integrations.outlook import MockOutlook
from integrations.sap_gui import SAPGUIGateway,MockSAPGateway
def test_email_gate():
 x=MockOutlook();d=x.create_draft({'subject':'test'})
 with pytest.raises(PermissionError):x.send(d['id'],ApprovalStatus.pending)
def test_real_sap_disabled():
 with pytest.raises(NotImplementedError):SAPGUIGateway(False).save_po({},ApprovalStatus.approved)
def test_mock_sap():assert MockSAPGateway().save_po({},ApprovalStatus.approved)=='MOCK-NOT-CREATED'
