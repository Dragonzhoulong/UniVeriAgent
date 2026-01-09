from __future__ import annotations

import json
import logging
from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict


@dataclass(frozen=True)
class TestIntent:
    name: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Stimulus:
    content: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ExecutionResult:
    raw_output: Dict[str, Any]


@dataclass(frozen=True)
class Observation:
    signals: Dict[str, Any]


@dataclass(frozen=True)
class CheckResult:
    passed: bool
    details: Dict[str, Any] = field(default_factory=dict)


class StimulusGenerator(ABC):
    @abstractmethod
    def generate(self, intent: TestIntent, iteration: int, work_dir: Path) -> Stimulus:
        raise NotImplementedError


class Executor(ABC):
    @abstractmethod
    def execute(self, stimulus: Stimulus, iteration: int, work_dir: Path) -> ExecutionResult:
        raise NotImplementedError


class Observer(ABC):
    @abstractmethod
    def observe(
        self, execution_result: ExecutionResult, iteration: int, work_dir: Path
    ) -> Observation:
        raise NotImplementedError


class Checker(ABC):
    @abstractmethod
    def check(self, observation: Observation, iteration: int, work_dir: Path) -> CheckResult:
        raise NotImplementedError


class FeedbackPolicy(ABC):
    @abstractmethod
    def next_intent(
        self, previous_intent: TestIntent, check_result: CheckResult, iteration: int
    ) -> TestIntent:
        raise NotImplementedError


class Orchestrator:
    def __init__(
        self,
        generator: StimulusGenerator,
        executor: Executor,
        observer: Observer,
        checker: Checker,
        feedback_policy: FeedbackPolicy,
        logger: logging.Logger | None = None,
    ) -> None:
        self.generator = generator
        self.executor = executor
        self.observer = observer
        self.checker = checker
        self.feedback_policy = feedback_policy
        self.logger = logger or logging.getLogger(__name__)

    def run(self, initial_intent: TestIntent, iterations: int, output_dir: Path) -> None:
        run_dir = self._create_run_dir(output_dir)
        intent = initial_intent
        self.logger.info("Starting run in %s", run_dir)

        for iteration in range(1, iterations + 1):
            iteration_dir = run_dir / f"iter_{iteration:04d}"
            iteration_dir.mkdir(parents=True, exist_ok=True)
            self.logger.info("Iteration %s intent=%s", iteration, intent.name)

            stimulus = self.generator.generate(intent, iteration, iteration_dir)
            self._write_text(iteration_dir / "stimulus.txt", stimulus.content)
            self._write_json(iteration_dir / "stimulus.json", asdict(stimulus))

            execution_result = self.executor.execute(stimulus, iteration, iteration_dir)
            self._write_json(
                iteration_dir / "execution.json", asdict(execution_result)
            )

            observation = self.observer.observe(execution_result, iteration, iteration_dir)
            self._write_json(
                iteration_dir / "observation.json", asdict(observation)
            )

            check_result = self.checker.check(observation, iteration, iteration_dir)
            self._write_json(iteration_dir / "check_result.json", asdict(check_result))

            status = "PASS" if check_result.passed else "FAIL"
            self.logger.info("Iteration %s result=%s", iteration, status)

            intent = self.feedback_policy.next_intent(intent, check_result, iteration)

    def _create_run_dir(self, output_dir: Path) -> Path:
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        run_dir = output_dir / f"run_{timestamp}"
        run_dir.mkdir(parents=True, exist_ok=True)
        return run_dir

    @staticmethod
    def _write_json(path: Path, payload: Dict[str, Any]) -> None:
        path.write_text(json.dumps(payload, indent=2, sort_keys=True))

    @staticmethod
    def _write_text(path: Path, text: str) -> None:
        path.write_text(text)
