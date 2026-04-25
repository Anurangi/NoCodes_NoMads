import os


class Settings:
    def __init__(self) -> None:
        self.approval_threshold = int(os.environ.get("DECIDE_APPROVAL_THRESHOLD", "70"))
        self.auto_approve_enabled = os.environ.get("DECIDE_AUTO_APPROVE_ENABLED", "true").lower() in {"1", "true", "yes"}
        self.default_approver_role = os.environ.get("DECIDE_APPROVER_ROLE", "ops_lead")


settings = Settings()
