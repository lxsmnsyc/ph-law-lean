---
id: ci
title: GitHub Actions build and test on push
status: todo
priority: later
type: chore
milestone: integrity
outline: true
size: S
added: 2026-12-14
depends_on:
  - on: build-speed
    kind: hard
    why: measure the build on the runner after the memory work
---

# GitHub Actions build and test on push

## Goal

A workflow that runs `lake build`, `uv run pytest -q` and `bash tools/audit.sh` on pushes to main, caching `.lake`.

Parked until the user decides. Facts checked on 2026-12-14 from docs.github.com ("About billing for GitHub Actions", "GitHub-hosted runners" reference):

- Standard GitHub-hosted runners are "free and unlimited on public repositories". The repo is public.
- Public `ubuntu-latest`: 4 CPU, 16 GB RAM, 14 GB SSD.
- Larger runners are billed even on public repos. The cache allowance is 10 GB per repo, and only a raised limit is billed.
- A queued run not picked up within 45 minutes is dropped.
