from locust import TaskSet, tag, task


@tag("catalog")
class CatalogTasks(TaskSet):
    @task(3)
    def get_countries(self):
        with self.client.get(
            "/catalog/countries",
            name="GET /catalog/countries",
            catch_response=True,
        ) as resp:
            if resp.status_code != 200:
                resp.failure(f"Unexpected status: {resp.status_code}")
                return
            data = resp.json()
            if not data.get("items"):
                resp.failure("Empty countries list")

    @task(1)
    def get_currencies(self):
        with self.client.get(
            "/catalog/currencies",
            name="GET /catalog/currencies",
            catch_response=True,
        ) as resp:
            if resp.status_code != 200:
                resp.failure(f"Unexpected status: {resp.status_code}")
                return
            data = resp.json()
            if not data.get("items"):
                resp.failure("Empty currencies list")