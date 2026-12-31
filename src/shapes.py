from locust import LoadTestShape


class StepLoadShape(LoadTestShape):
    """Ступенчатый профиль: прогрев -> пик -> спад."""

    stages = [
        {"duration": 30, "users": 5, "spawn_rate": 2},
        {"duration": 60, "users": 15, "spawn_rate": 5},
        {"duration": 90, "users": 30, "spawn_rate": 5},
        {"duration": 110, "users": 0, "spawn_rate": 10},
    ]

    def tick(self):
        run_time = self.get_run_time()
        for stage in self.stages:
            if run_time < stage["duration"]:
                return stage["users"], stage["spawn_rate"]
        return None
