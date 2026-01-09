# UniVeriAgent
Verification Flow Orchestration Demo
---

# Project Description: Verification Flow Orchestration Demo

## Goal

Build a **minimal, runnable demo** of a **verification flow orchestration framework** that abstracts the *common control flow* of chip verification, independent of any specific architecture semantics.

The goal is **not** to unify ISA semantics or instruction models, but to demonstrate that **verification workflows across different chip projects share a stable control structure** that can be abstracted and reused.

This demo should focus on **orchestration, artifacts, and feedback**, not on deep correctness of any specific architecture.

---

## Scope (Important Constraints)

* Focus on **verification flow abstraction**, not hardware semantics.
* Treat generators, executors, and checkers as **black-box plugins**.
* Do **not** attempt to design a universal instruction or data model.
* Keep the demo **small, readable, and runnable**.
* Python is preferred for fast iteration and clarity.

---

## Core Verification Flow (Must Be Implemented)

The demo must implement the following **fixed verification loop**:

```
TestIntent
→ StimulusGenerator
→ Executor (DUT / Reference)
→ Observer
→ Checker
→ FeedbackPolicy
→ loop
```

This loop is **architecture-agnostic** and must remain unchanged when plugins are swapped.

---

## Required Abstractions

Implement the following core interfaces (or equivalent):

* `TestIntent`: describes *what kind of behavior to test* (high-level intent, not instructions)
* `StimulusGenerator`: generates a test stimulus based on intent
* `Executor`: executes the stimulus and produces raw results
* `Observer`: extracts observable state from execution results
* `Checker`: compares observations and determines pass/fail
* `FeedbackPolicy`: decides the next intent based on previous results
* `Orchestrator`: coordinates the entire flow

Each abstraction should be **minimal** and **loosely coupled**.

---

## Plugin-Based Design

The framework must support **plugin-style substitution** for:

* Different generators
* Different executors (e.g., DUT vs reference)
* Different checking strategies

Plugins may be implemented as simple Python classes.

---

## Demo Requirements

### 1. Minimal Runnable Example

Provide a runnable demo that:

* Starts with an initial `TestIntent`
* Runs the orchestration loop for several iterations
* Prints or logs pass/fail results
* Demonstrates feedback-driven intent changes

Dummy or mock implementations are acceptable for:

* Generators
* Executors
* Observers
* Checkers

Correctness of hardware behavior is **not** required.

---

### 2. Artifact Management

The demo should:

* Create a per-test working directory
* Save artifacts (logs, observations, results) per iteration
* Allow inspection of previous runs

---

### 3. Clear Separation of Core vs Plugins

Code structure should clearly separate:

* **Core orchestration logic** (architecture-agnostic)
* **Plugin implementations** (architecture-specific or dummy)

---

## Example Use Case (For the Demo)

A simple example is sufficient, such as:

* Intent: `"stress_case"` or `"corner_case"`
* Generator produces a string-based “stimulus”
* Executor returns a mock execution result
* Checker randomly or deterministically returns PASS/FAIL
* FeedbackPolicy adjusts intent based on failures

This example exists only to demonstrate **flow abstraction**, not verification depth.

---

## Deliverables

* Python source code (single repo / folder)
* A short README explaining:

  * The verification flow abstraction
  * How to run the demo
  * How to add a new plugin
* A simple entry point (e.g. `python run_demo.py`)

---

## Getting Started

### Run the demo

```bash
python run_demo.py
```

Artifacts are written to `artifacts/run_<timestamp>/iter_<####>/`.

### Core vs plugins

* Core orchestration lives in `univeriagent/core.py`.
* Demo plugin implementations live in `univeriagent/plugins/dummy.py`.

### Add a new plugin

1. Create a new class in `univeriagent/plugins/` that implements one of the abstract
   base classes defined in `univeriagent/core.py` (for example, `StimulusGenerator`).
2. Swap the dummy plugin in `run_demo.py` with your new implementation.

---

## Non-Goals (Explicitly Excluded)

* Universal ISA modeling
* Full RISC-V / CGRA / GPU semantics
* UVM integration
* Performance optimization
* Coverage modeling beyond simple counters

---

## Summary (One Sentence)

This demo illustrates how **chip verification frameworks share a common orchestration structure**, and how that structure can be abstracted independently of architecture-specific semantics using a plugin-based, feedback-driven verification flow.
