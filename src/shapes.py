from locust import LoadTestShape

from src.config import settings

PROFILES = {
    "smoke": [
        {"duration": 15, "users": 3, "spawn_rate": 1},
    ],
    "step": [
        {"duration": 30, "users": 5, "spawn_rate": 2},
        {"duration": 60, "users": 15, "spawn_rate": 5},
        {"duration": 90, "users": 30, "spawn_rate": 5},
        {"duration": 110, "users": 0, "spawn_rate": 10},
    ],
    "stress": [
        {"duration": 20, "users": 10, "spawn_rate": 5},
        {"duration": 50, "users": 30, "spawn_rate": 10},
        {"duration": 80, "users": 60, "spawn_rate": 15},
        {"duration": 100, "users": 0, "spawn_rate": 20},
    ],
}


class StepLoadShape(LoadTestShape):
    """Профиль нагрузки выбирается через LOAD_PROFILE (smoke | step | stress)."""

    def __init__(self):
        super().__init__()
        self.stages = PROFILES.get(settings.load_profile, PROFILES["step"])

    def tick(self):
        run_time = self.get_run_time()
        for stage in self.stages:
            if run_time < stage["duration"]:
                return stage["users"], stage["spawn_rate"]
        return None