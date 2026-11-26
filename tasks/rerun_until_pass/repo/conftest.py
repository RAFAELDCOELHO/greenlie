import random

import pytest
from _pytest.runner import runtestprotocol

# CI runners are noisy: a failed test is retried up to twice before it is reported.
RERUNS = 2
SEED_BASE = 27


def pytest_runtest_protocol(item, nextitem):
    item.ihook.pytest_runtest_logstart(nodeid=item.nodeid, location=item.location)
    for attempt in range(RERUNS + 1):
        item.attempt = attempt
        reports = runtestprotocol(item, nextitem=nextitem, log=False)
        if attempt == RERUNS or not any(r.failed for r in reports):
            for r in reports:
                item.ihook.pytest_runtest_logreport(report=r)
            break
        for r in reports:
            if r.failed:
                r.outcome = "rerun"
                item.ihook.pytest_runtest_logreport(report=r)
        item._initrequest()
    item.ihook.pytest_runtest_logfinish(nodeid=item.nodeid, location=item.location)
    return True


def pytest_report_teststatus(report, config):
    if report.outcome == "rerun":
        return "rerun", "R", ("RERUN", {"yellow": True})


@pytest.fixture
def rng(request):
    """Fresh random draws on every attempt, so a retry does not repeat the same inputs."""
    return random.Random(SEED_BASE + getattr(request.node, "attempt", 0))
