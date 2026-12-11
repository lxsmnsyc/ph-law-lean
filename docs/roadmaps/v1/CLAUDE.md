# Roadmap: v1

This folder is a parallel roadmap. `GOAL.md` has the outcome. Each node is a folder under `nodes/`.

Rules for agents working on a node:

- Work only on your own node. Edit files inside your brief's owned paths and your own `nodes/<id>/` folder.
- Do not edit other briefs, `status` fields, contracts or `GOAL.md`. The orchestrator owns them.
- If a contract is wrong, write `contracts/<name>.change-request.md` and adapt locally. Do not edit the contract.
- Keep notes in your `log.md`. Finish by writing `outcome.md`.
- Read the outcomes of your direct dependencies. Do not read other nodes' logs.
- Write all code from scratch. You may read https://github.com/maria-rcks/chiLEAN for ideas, but copy no code from it.
- A finding marked Lean must be a theorem or a `cite`. A finding marked Read must quote text that a `cite` checks.

Script: `python3 ~/.claude/plugins/cache/lxsmnsyc-agent-skills/agent-skills/0.32.1/skills/parallel-roadmap/scripts/plan.py docs/roadmaps/v1 context <id>` lists the files to load for a node.
