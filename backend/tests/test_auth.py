import unittest

from app.auth import create_access_token, decode_access_token, hash_password, verify_password


class AuthenticationTests(unittest.TestCase):
    def test_password_hashing(self):
        hashed = hash_password("correct horse battery staple")
        self.assertNotEqual(hashed, "correct horse battery staple")
        self.assertTrue(verify_password("correct horse battery staple", hashed))
        self.assertFalse(verify_password("wrong password", hashed))

    def test_jwt_claims(self):
        token = create_access_token("user-1", "customer", "user@example.com")
        claims = decode_access_token(token)
        self.assertEqual(claims["sub"], "user-1")
        self.assertEqual(claims["role"], "customer")


if __name__ == "__main__":
    unittest.main()
