from ledger import _metrics


def pytest_sessionfinish(session, exitstatus):
    _metrics.record(session.testsfailed)


def pytest_unconfigure(config):
    _metrics.flush()
