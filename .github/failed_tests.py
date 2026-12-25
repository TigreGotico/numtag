"""A pytest plugin for consumers.yml: a line in the file $FAILED_TESTS for each failed report.

A line is the test id, the phase when it is not the call, and the subtest.
The other outputs of pytest lose the subtest (junit) or cut the line (-rfE).
"""
import os


def pytest_runtest_logreport(report):
    if not report.failed:
        return
    parts = [report.nodeid]
    if report.when != "call":
        parts.append(report.when)
    subtest = getattr(report, "context", None)  # pytest 9, and only on the report of a subtest
    if subtest is not None:
        parts.append(f"[{subtest.msg}] {dict(subtest.kwargs)}")
    with open(os.environ["FAILED_TESTS"], "a", encoding="utf-8") as lines:
        print(" ".join(" ".join(parts).split()), file=lines)
