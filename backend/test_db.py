import unittest
from unittest.mock import MagicMock, patch

from services.audit_service import log_execution


class AuditTests(unittest.TestCase):

    @patch("services.audit_service.SessionLocal")
    def test_logs_execution(self, session_local):
        session = MagicMock()
        session_local.return_value = session

        log_execution(
            command="az group list",
            status="SUCCESS",
            stdout="[]",
            stderr=""
        )

        session.add.assert_called_once()
        session.commit.assert_called_once()
        session.close.assert_called_once()