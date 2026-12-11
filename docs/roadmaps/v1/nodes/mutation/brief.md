---
id: mutation
title: Mutation tests for the replay
status: todo
priority: should
type: feature
milestone: v1
outline: true
size: S
depends_on:
  - on: gen-lean
    kind: hard
    why: needs the full generated text and history, not the stub
---

# Mutation tests for the replay

## Goal

Break each edit several ways (drop it, swap two, change a byte, change its date) and show the kernel rejects each broken history.
