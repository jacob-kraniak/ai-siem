# Hyperautomation workflow knowledge agent

Proof-of-concept package for a Microsoft 365 Copilot Agent Builder agent that helps the team scope new Hyperautomation workflows from the documentation in this repository.

The agent is a knowledge resource. It does not call the SentinelOne console.

## Contents

- `agent-setup.txt`: Agent Builder fields, upload steps, and billing notes
- `agent-instructions.txt`: instructions to paste into the agent
- `knowledge/`: `.txt` files to upload as embedded knowledge
- `build_knowledge_pack.py`: rebuilds `knowledge/` from the current repository docs

## Rebuild

```bash
python3 copilot-knowledge-poc/build_knowledge_pack.py
```

Then follow `agent-setup.txt` in Agent Builder.

## Limits this pack is built for

- Agent Builder embedded knowledge accepts up to 20 files. This pack writes 19 `.txt` files.
- Embedded knowledge accepts `.txt`. It does not list `.md`.
- Agent instructions are limited to 8,000 characters.
- The agent name is limited to 30 characters.
