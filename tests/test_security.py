import hashlib
import hmac
import unittest

from backend.app.security import verify_gitlab_token, verify_hmac_signature


class SecurityTest(unittest.TestCase):
    def test_hmac_verification(self) -> None:
        body = b'{"issue":"PAY-101"}'
        signature = hmac.new(b"secret", body, hashlib.sha256).hexdigest()
        self.assertTrue(verify_hmac_signature(body, f"sha256={signature}", "secret"))
        self.assertFalse(verify_hmac_signature(body, "bad", "secret"))

    def test_gitlab_token_verification(self) -> None:
        self.assertTrue(verify_gitlab_token("secret", "secret"))
        self.assertFalse(verify_gitlab_token("", "secret"))


if __name__ == "__main__":
    unittest.main()

