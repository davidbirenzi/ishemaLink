from locust import HttpUser, task, between
import random

class IshemaLinkUser(HttpUser):
    wait_time = between(1, 3)
    
    def on_start(self):
        response = self.client.post("/api/auth/login/", json={
            "username": "agent1",
            "password": "testpass123"
        })
        if response.status_code == 200:
            self.token = response.json().get('token')
        else:
            self.token = "test-token"
    
    @task(3)
    def create_shipment(self):
        headers = {"Authorization": f"Token {self.token}"}
        self.client.post("/api/shipments/create/", json={
            "shipment_type": "DOMESTIC",
            "origin_district": random.choice(["Kigali", "Musanze", "Huye"]),
            "origin_sector": "Kimironko",
            "destination_district": random.choice(["Kigali", "Rubavu", "Huye"]),
            "destination_sector": "Muhoza",
            "cargo_type": random.choice(["FOOD", "ELECTRONICS", "GENERAL"]),
            "cargo_weight": random.randint(100, 1000),
            "cargo_value": random.randint(50000, 500000)
        }, headers=headers)
    
    @task(2)
    def check_dashboard(self):
        headers = {"Authorization": f"Token {self.token}"}
        self.client.get("/api/admin/dashboard/summary/", headers=headers)
    
    @task(1)
    def view_analytics(self):
        headers = {"Authorization": f"Token {self.token}"}
        self.client.get("/api/analytics/routes/top/", headers=headers)
