from __future__ import annotations

import logging
from pathlib import Path

from univeriagent.core import Orchestrator, TestIntent
from univeriagent.plugins.dummy import (
    DummyChecker,
    DummyExecutor,
    DummyFeedbackPolicy,
    DummyObserver,
    DummyStimulusGenerator,
)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")

    orchestrator = Orchestrator(
        generator=DummyStimulusGenerator(),
        executor=DummyExecutor(),
        observer=DummyObserver(),
        checker=DummyChecker(),
        feedback_policy=DummyFeedbackPolicy(),
    )

    initial_intent = TestIntent(name="corner_case", metadata={"seed": 0})
    output_dir = Path("artifacts")
    output_dir.mkdir(exist_ok=True)

    orchestrator.run(initial_intent=initial_intent, iterations=6, output_dir=output_dir)


if __name__ == "__main__":
    main()
