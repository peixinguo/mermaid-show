# Architecture

## Goal
Turn the repository into a stable runtime for AI coding agents: docs provide context, scripts provide enforcement, and `harness/` stores execution memory.

## Core Principles
- Repository files are the only durable source of truth.
- `AGENTS.md` is a short map, not a giant handbook.
- Constraints should be executable wherever possible.
- Validation runs in a fixed order so failures stop early.
- Repeated failures should become stronger docs, rules, or scripts.

## Layer Model
Define your project layers in `harness/project.yaml`.

Recommended default shape:
- Layer 0: shared types / contracts / constants.
- Layer 1: utilities and infrastructure helpers.
- Layer 2: domain or business logic.
- Layer 3: delivery interfaces such as API, CLI, UI, jobs.

Rule: higher layers may depend on lower layers; lower layers must not depend on higher layers.

## Design Docs
When a subsystem has non-trivial state, protocols, or failure handling, add a focused note under `docs/design-docs/` and link to it from `AGENTS.md` or `PRODUCT_SENSE.md`.
