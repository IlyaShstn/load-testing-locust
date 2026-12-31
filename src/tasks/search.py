# src/tasks/search.py
from locust import TaskSet, task


class SearchTasks(TaskSet):
    @task
    def search_items(self):
        params = {"q": "flight", "limit": 20}
        with self.client.get("/get", params=params, name="GET /search", catch_response=True) as resp:
            if resp.status_code != 200:
                resp.failure(f"Search failed: {resp.status_code}")
