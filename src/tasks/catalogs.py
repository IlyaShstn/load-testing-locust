# src/tasks/catalogs.py
from locust import TaskSet, task


class CatalogTasks(TaskSet):
    @task(3)
    def get_countries(self):
        with self.client.get("/get?catalog=countries", name="GET /catalog/countries", catch_response=True) as resp:
            if resp.status_code != 200:
                resp.failure(f"Unexpected status: {resp.status_code}")

    @task(1)
    def get_currencies(self):
        self.client.get("/get?catalog=currencies", name="GET /catalog/currencies")
