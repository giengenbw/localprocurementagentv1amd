from core.models import ApprovalStatus
def require_approval(status,action):
 if status is not ApprovalStatus.approved:raise PermissionError(f"Explicit approval required for {action}")
