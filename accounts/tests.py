from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient




class HealthCheckTests(TestCase):
    def test_health_returns_ok(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_health_works_with_unknown_host(self):
        # Simulates the load balancer calling the container by its private IP
        response = self.client.get("/api/health/", HTTP_HOST="10.0.1.25")
        self.assertEqual(response.status_code, 200)



class SignupTests(TestCase):
    def test_signup_creates_user(self):
        response = self.client.post("/api/signup/", {"username": "sameer", "password": "Piano123!"})
        self.assertEqual(response.status_code, 201)
        self.assertTrue(User.objects.filter(username="sameer").exists())

    def test_signup_rejects_duplicate_username(self):
        User.objects.create_user(username="sameer", password="Piano123!")
        response = self.client.post("/api/signup/", {"username": "sameer", "password": "other"})
        self.assertEqual(response.status_code, 400)


class PracticeLogTests(TestCase):
    def setUp(self):
        User.objects.create_user(username="sameer", password="Piano123!")
        self.client = APIClient()
        response = self.client.post("/api/login/", {"username": "sameer", "password": "Piano123!"})
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")

    def test_login_required(self):
        response = APIClient().get("/api/logs/")
        self.assertEqual(response.status_code, 401)

    def test_create_and_list_log(self):
        response = self.client.post(
            "/api/logs/", {"date": "2026-11-01", "piece_name": "Fur Elise", "duration": 30}
        )
        self.assertEqual(response.status_code, 201)

        response = self.client.get("/api/logs/")
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["piece_name"], "Fur Elise")

class CreateUserTests(TestCase):
    def test_signup_requires_username_and_password(self):
        response = self.client.post("/api/signup/", {"username": "sameer"})
        self.assertEqual(response.status_code, 400)
        response = self.client.post("/api/signup/", {"password": "Piano123!"})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(User.objects.count(), 0)

    def test_password_is_stored_hashed(self):
        self.client.post("/api/signup/", {"username": "sameer", "password": "Piano123!"})
        user = User.objects.get(username="sameer")
        self.assertNotEqual(user.password, "Piano123!")
        self.assertTrue(user.check_password("Piano123!"))

class LoginTests(TestCase):
    def setUp(self):
        User.objects.create_user(username="sameer", password="Piano123!")

    def test_login_returns_tokens(self):
        response = self.client.post("/api/login/", {"username": "sameer", "password": "Piano123!"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_login_wrong_password(self):
        response = self.client.post("/api/login/", {"username": "sameer", "password": "wrong"})
        self.assertEqual(response.status_code, 401)

    def test_login_unknown_user(self):
        response = self.client.post("/api/login/", {"username": "nobody", "password": "Piano123!"})
        self.assertEqual(response.status_code, 401)

    def test_refresh_token_gives_new_access_token(self):
        login = self.client.post("/api/login/", {"username": "sameer", "password": "Piano123!"})
        response = self.client.post("/api/token/refresh/", {"refresh": login.data["refresh"]})
        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)

    def test_signup_then_login(self):
        self.client.post("/api/signup/", {"username": "newuser", "password": "Scales456!"})
        response = self.client.post("/api/login/", {"username": "newuser", "password": "Scales456!"})
        self.assertEqual(response.status_code, 200)