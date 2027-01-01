from locust import HttpUser, between, events

from src.config import settings
from src.shapes import StepLoadShape  # noqa: F401 - Locust автоматически находит LoadTestShape при импорте
from src.tasks.catalogs import CatalogTasks
from src.tasks.search import SearchTasks


class ApiUser(HttpUser):
    host = settings.target_host
    wait_time = between(0.5, 2.0)
    tasks = {CatalogTasks: 2, SearchTasks: 3}


@events.quitting.add_listener
def check_sla(environment, **kwargs):
    stats = environment.runner.stats if environment.runner else None
    if not stats or stats.total.num_requests == 0:
        return

    total = stats.total
    error_rate = total.num_failures / total.num_requests
    p95 = total.get_response_time_percentile(0.95) or 0.0

    failed = False
    if error_rate >= settings.max_error_rate:
        print(f"SLA FAILED: error rate {error_rate:.2%} >= {settings.max_error_rate:.2%}")
        failed = True
    if p95 > settings.p95_threshold_ms:
        print(f"SLA FAILED: p95 {p95:.1f}ms > {settings.p95_threshold_ms:.1f}ms")
        failed = True

    if failed:
        environment.process_exit_code = 1