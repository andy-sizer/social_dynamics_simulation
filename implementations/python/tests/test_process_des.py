"""Contract tests for generator-process discrete-event simulation."""

import pytest

from social_dynamics_simulation.scheduling.engines.process_des import Environment


def test_process_suspends_and_resumes_after_timeouts():
    env = Environment()
    trace = []

    def worker():
        trace.append(("start", env.now))
        yield env.timeout(2)
        trace.append(("after-2", env.now))
        yield env.timeout(3)
        trace.append(("after-5", env.now))
        return "complete"

    process = env.process(worker())
    assert env.run(until=1) == 1
    assert trace == [("start", 0)]
    assert process.alive is True
    assert env.now == 1
    assert env.run(until=5) == 2
    assert trace == [("start", 0), ("after-2", 2), ("after-5", 5)]
    assert process.alive is False
    assert process.value == "complete"


def test_processes_with_same_timeouts_resume_in_insertion_order():
    env = Environment()
    trace = []

    def worker(name):
        trace.append((name, "start"))
        yield env.timeout(2)
        trace.append((name, "resume"))

    env.process(worker("first"))
    env.process(worker("second"))
    env.run()
    assert trace == [
        ("first", "start"),
        ("second", "start"),
        ("first", "resume"),
        ("second", "resume"),
    ]


def test_process_can_wait_for_event_and_receive_value():
    env = Environment()
    event = env.event()
    trace = []

    def waiter():
        trace.append("waiting")
        result = yield event
        trace.append(("received", result))

    process = env.process(waiter())
    assert env.run(until=2) == 1
    assert process.alive is True
    event.succeed("signal")
    assert env.run() == 1
    assert trace == ["waiting", ("received", "signal")]
    assert process.alive is False


def test_waiting_on_already_triggered_event_resumes_at_current_time():
    env = Environment()
    event = env.event()
    event.succeed(42)
    trace = []

    def waiter():
        result = yield event
        trace.append((env.now, result))

    env.process(waiter())
    env.run()
    assert trace == [(0, 42)]


def test_event_is_single_fire():
    env = Environment()
    event = env.event()
    event.succeed()
    with pytest.raises(RuntimeError, match="already been triggered"):
        event.succeed()


def test_zero_timeout_resumes_at_same_model_time():
    env = Environment()
    trace = []

    def worker():
        trace.append("before")
        yield env.timeout(0)
        trace.append("after")

    env.process(worker())
    assert env.run() == 2
    assert trace == ["before", "after"]
    assert env.now == 0


@pytest.mark.parametrize("delay", [-1, True, float("inf"), float("nan"), "1"])
def test_invalid_timeout_delays_are_rejected(delay):
    with pytest.raises(ValueError):
        Environment().timeout(delay)


def test_process_must_be_a_generator():
    with pytest.raises(ValueError, match="requires a generator"):
        Environment().process([])


def test_unsupported_yield_fails_environment():
    env = Environment()

    def invalid():
        yield "not an event"

    env.process(invalid())
    with pytest.raises(TypeError, match="must yield"):
        env.run()
    assert env.failed is True


def test_event_from_another_environment_is_rejected():
    env = Environment()
    other_event = Environment().event()

    def invalid():
        yield other_event

    env.process(invalid())
    with pytest.raises(ValueError, match="another environment"):
        env.run()


def test_process_failure_is_fail_stop():
    env = Environment()

    def fail():
        raise LookupError("process failed")
        yield

    env.process(fail())
    with pytest.raises(LookupError, match="process failed"):
        env.run()
    assert env.failed is True
    with pytest.raises(RuntimeError, match="after process failure"):
        env.run()


def test_run_horizon_cannot_move_backwards():
    env = Environment()
    env.run(until=3)
    with pytest.raises(ValueError, match="earlier than current time"):
        env.run(until=2)


def test_live_waiter_is_quiescent_not_complete_when_queue_is_empty():
    env = Environment()
    event = env.event()

    def waiter():
        yield event

    process = env.process(waiter())
    assert env.run_before(1) == 1
    assert process.alive
    assert env.active_process_count == 1
    assert env.pending_event_count == 0
    assert env.is_quiescent
    assert not env.is_complete


def test_environment_reports_completion_after_all_processes_terminate():
    env = Environment()

    def worker():
        yield env.timeout(1)

    env.process(worker())
    assert not env.is_complete
    env.run()
    assert env.active_process_count == 0
    assert env.is_complete
    assert not env.is_quiescent


def test_close_closes_live_generators_and_is_idempotent():
    env = Environment()
    finalized = []

    def worker():
        try:
            yield env.event()
        finally:
            finalized.append("closed")

    process = env.process(worker())
    env.run_before(1)
    assert process.alive
    env.close()
    env.close()
    assert finalized == ["closed"]
    assert not process.alive
    with pytest.raises(RuntimeError, match="environment is closed"):
        env.run()


def test_external_thread_cannot_trigger_process_environment_event():
    from threading import Thread

    env = Environment()
    event = env.event()
    failures = []

    def waiter():
        yield event

    env.process(waiter())
    env.run_before(1)

    def trigger():
        try:
            event.succeed("external")
        except RuntimeError as exc:
            failures.append(str(exc))

    thread = Thread(target=trigger)
    thread.start()
    thread.join(2)
    assert not thread.is_alive()
    assert failures == [
        "process environment operations are confined to the creating thread"
    ]
    assert event.triggered is False


def test_close_can_retry_generator_that_temporarily_refuses_closure():
    env = Environment()

    def stubborn():
        try:
            yield env.event()
        finally:
            yield env.timeout(1)

    process = env.process(stubborn())
    env.run_before(1)
    with pytest.raises(RuntimeError, match="process generators failed to close"):
        env.close()
    assert process.alive
    env.close()
    assert not process.alive


def test_close_releases_process_generators_in_reverse_creation_order():
    env = Environment()
    closed = []

    def worker(name):
        try:
            yield env.event()
        finally:
            closed.append(name)

    env.process(worker("first"))
    env.process(worker("second"))
    env.run_before(1)
    env.close()
    assert closed == ["second", "first"]
