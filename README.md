# SYNC Robotics

**SYNC Robotics** is building a conversational operating system for physical robots.

Our mission is simple:

> Make robots as easy to use as talking to another person.

A person should be able to say:

- “Bring me my phone.”
- “Call my daughter.”
- “I need help.”
- “Stop.”

The robot should understand the intent, check safety, plan an action, and communicate clearly when it needs help.

## First product direction

The first product is a friendly home robot for people who want practical help without learning complicated technology. It is designed especially for older adults, families, and people who live alone.

The initial capabilities are intentionally focused:

1. Natural-language interaction
2. Simple reminders and communication
3. Safe navigation in a home environment
4. Emergency escalation
5. Privacy-first operation

## Repository status

This repository contains the first software foundation:

- product vision and design principles
- layered system architecture
- a deterministic home simulator
- an explainable task planner
- a small, testable command-understanding prototype
- automated tests through GitHub Actions

The current prototype is software-only. It does not control hardware, call emergency services, or make medical decisions.

## Run the prototype

Requires Python 3.11 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
python -m sync_core
```

Try commands such as:

```text
bring me the phone
φέρε μου το τηλέφωνο
call my daughter
χρειάζομαι βοήθεια
stop
restart
exit
```

## Run the home simulation

The simulator validates the core idea before hardware exists:

```bash
python - <<'PY'
from sync_core import SyncSimulator

sync = SyncSimulator()
result = sync.handle("φέρε μου το τηλέφωνο")

for message in result.messages:
    print(message)
PY
```

The simulated robot navigates to the bedroom, picks up the phone, returns to the user, and delivers it. Unknown objects fail safely instead of being guessed.

Read [docs/simulation.md](docs/simulation.md) for the model and safety boundary.

## Principles

- **Human first:** technology adapts to the person.
- **Simple by default:** speech and a few physical controls come before apps and menus.
- **Safe by design:** uncertain or high-risk actions require confirmation or escalation.
- **Private by default:** collect only what is needed and prefer local processing.
- **Build in reality:** every feature must work in an actual home, not only in a demo.

## Roadmap

### Phase 1 — Software foundation

- [x] command and intent model
- [x] safety stop and restart behavior
- [x] deterministic home simulation
- [x] explainable task planner
- [x] simulator tests and CI
- [ ] simulator obstacles and room graph
- [ ] confirmation flow for uncertain actions

### Phase 2 — Home simulation

- simulated map and objects
- navigation task planner
- family communication mock
- event and audit log
- voice input adapter

### Phase 3 — Physical prototype

- mobile base
- microphone, speaker, depth camera and obstacle sensors
- remote emergency button
- supervised home pilot

### Phase 4 — Reliable product

- robust perception and navigation
- privacy and security review
- accessibility testing with older adults
- manufacturing and service plan

## Contributing

This is an early-stage research and product repository. Start with the documentation in `docs/` and open an issue before making large architectural changes.

## Status

🚧 Early prototype — not for medical, emergency, or unsupervised use.
