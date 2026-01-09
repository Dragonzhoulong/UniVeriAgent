from __future__ import annotations

import random
from dataclasses import asdict
from pathlib import Path

from univeriagent.core import (
    CheckResult,
    Checker,
    ExecutionResult,
    Executor,
    FeedbackPolicy,
    Observation,
    Observer,
    Stimulus,
    StimulusGenerator,
    TestIntent,
)


class DummyStimulusGenerator(StimulusGenerator):
    def generate(self, intent: TestIntent, iteration: int, work_dir: Path) -> Stimulus:
        content = f"stimulus::{intent.name}::iter={iteration}"
        return Stimulus(content=content, metadata={"intent": intent.name})


class DummyExecutor(Executor):
    def execute(self, stimulus: Stimulus, iteration: int, work_dir: Path) -> ExecutionResult:
        mock_value = hash(stimulus.content) % 100
        return ExecutionResult(
            raw_output={
                "stimulus": stimulus.content,
                "mock_value": mock_value,
                "iteration": iteration,
            }
        )


class DummyObserver(Observer):
    def observe(
        self, execution_result: ExecutionResult, iteration: int, work_dir: Path
    ) -> Observation:
        raw_output = execution_result.raw_output
        signals = {
            "observed_value": raw_output["mock_value"],
            "stimulus": raw_output["stimulus"],
        }
        return Observation(signals=signals)


class DummyChecker(Checker):
    def check(self, observation: Observation, iteration: int, work_dir: Path) -> CheckResult:
        passed = (observation.signals["observed_value"] + iteration) % 2 == 1
        details = {
            "rule": "(observed_value + iteration) % 2 == 1",
            "observation": asdict(observation),
        }
        return CheckResult(passed=passed, details=details)


class DummyFeedbackPolicy(FeedbackPolicy):
    def __init__(self, seed: int = 13) -> None:
        self._rng = random.Random(seed)

    def next_intent(
        self, previous_intent: TestIntent, check_result: CheckResult, iteration: int
    ) -> TestIntent:
        if check_result.passed:
            next_name = "corner_case"
        else:
            next_name = "stress_case"
        if self._rng.random() < 0.2:
            next_name = "randomized_case"
        return TestIntent(name=next_name, metadata={"from": previous_intent.name})
