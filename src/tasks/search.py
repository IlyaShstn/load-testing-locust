import random
from locust import TaskSet, tag, task

SEARCH_QUERIES = ["flight", "hotel", "transfer", "car", "tour"]
LIMITS = [10, 20, 50]


@tag("search")
class SearchTasks(TaskSet):
    @task
    def search_items(self):
        query = random.choice(SEARCH_QUERIES)
        limit = random.choice(LIMITS)
        params = {"q": query, "limit": limit}

        with self.client.get(
            "/search",
            params=params,
            name="GET /search",
            catch_response=True,
        ) as resp:
            if resp.status_code != 200:
                resp.failure(f"Search failed: {resp.status_code}")
                return
            data = resp.json()
            if len(data.get("results", [])) != limit:
                resp.failure(f"Expected {limit} results, got {len(data.get('results', []))}")