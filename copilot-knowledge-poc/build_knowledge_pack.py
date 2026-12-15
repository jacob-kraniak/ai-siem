#!/usr/bin/env python3
"""Build the Agent Builder knowledge pack from repository documentation.

Agent Builder embedded knowledge accepts .txt files, up to 20 files per agent.
This script copies the Hyperautomation references and a workflow catalog into
that shape. It does not call Microsoft 365 or a SentinelOne console.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "knowledge"
REFS = ROOT / "plugins/s1-secops-skills/skills/hyperautomation/references"
SKILL = ROOT / "plugins/s1-secops-skills/skills/hyperautomation"


def write(name: str, body: str) -> None:
    path = OUT / name
    path.write_text(body.strip() + "\n", encoding="utf-8")


def copy_doc(name: str, source: Path, title: str) -> None:
    text = source.read_text(encoding="utf-8")
    write(
        name,
        f"{title}\nSource: {source.relative_to(ROOT).as_posix()}\n\n{text}",
    )


def workflow_catalog() -> str:
    lines = [
        "Community and vendor Hyperautomation workflow catalog",
        "Use this catalog when scoping a new workflow. Prefer an existing example",
        "as the starting point, then note the trigger, integrations, and outcome.",
        "",
    ]
    readmes = sorted(
        p
        for p in (ROOT / "workflows").rglob("*")
        if p.is_file() and p.name.lower() == "readme.md"
    )
    for readme in readmes:
        rel = readme.relative_to(ROOT).as_posix()
        lines.append(f"## {rel}")
        excerpt = readme.read_text(encoding="utf-8").strip().splitlines()
        lines.extend(excerpt[:45])
        lines.append("")

    lines.append("## Workflow JSON files present in the repository")
    lines.append(
        "These files are the importable definitions. This knowledge pack does not"
        " include the JSON itself. Name the closest example when scoping a new flow."
    )
    for path in sorted((ROOT / "workflows").rglob("*.json")):
        rel = path.relative_to(ROOT).as_posix()
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            lines.append(f"- {rel} (could not parse)")
            continue
        if isinstance(doc, dict) and "data" in doc and "actions" not in doc:
            doc = doc.get("data") or {}
        name = doc.get("name") if isinstance(doc, dict) else None
        actions = doc.get("actions") if isinstance(doc, dict) else None
        count = len(actions) if isinstance(actions, list) else "unknown"
        types = []
        if isinstance(actions, list):
            for item in actions:
                action = item.get("action") if isinstance(item, dict) else None
                if isinstance(action, dict) and action.get("type"):
                    types.append(action["type"])
        unique = ", ".join(sorted(set(types))) if types else "unknown"
        lines.append(f"- {rel}")
        lines.append(f"  name: {name or path.stem}")
        lines.append(f"  actions: {count}")
        lines.append(f"  action types: {unique}")
    return "\n".join(lines)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.txt"):
        old.unlink()

    write(
        "00-how-to-use-this-knowledge.txt",
        """
Hyperautomation workflow knowledge pack

This pack is for scoping a new SentinelOne Hyperautomation workflow.
It is documentation only. It cannot read a tenant, import a workflow,
publish, activate, or run anything in the SentinelOne console.

When a teammate describes a desired automation, use these files to:
1. Restate the outcome in one or two sentences.
2. Choose the trigger: alert, schedule, webhook, manual, or email.
3. Say whether the flow should run automatically or on demand.
4. List the steps in plain language, including any approval before a
   destructive action such as isolate, disable, block, or quarantine.
5. Name the integrations that must already have a connection in
   Hyperautomation, and the console setup those connections need.
6. Point to the closest community or vendor example in the catalog.
7. Call out design constraints from the validation rules and common mistakes.
8. Separate what the documentation supports from what still has to be
   checked in the tenant: connection names, site scope, and a test run.

Do not invent site IDs, connection IDs, tokens, or tenant-specific values.
Do not claim a workflow was imported or tested.
If the uploaded files do not cover a detail, say that the detail is not
in this knowledge pack.
""",
    )
    copy_doc(
        "01-hyperautomation-skill.txt",
        SKILL / "SKILL.md",
        "Hyperautomation skill instructions",
    )
    copy_doc(
        "02-hyperautomation-overview.txt",
        SKILL / "README.md",
        "Hyperautomation skill overview",
    )
    copy_doc("03-workflow-schema.txt", REFS / "workflow-schema.md", "Workflow JSON schema")
    copy_doc("04-building-blocks.txt", REFS / "building-blocks.md", "Action building blocks")
    copy_doc(
        "05-building-blocks-catalog.txt",
        REFS / "building-blocks-catalog.md",
        "Building blocks catalog",
    )
    copy_doc(
        "06-integration-catalog.txt",
        REFS / "integration-catalog.md",
        "Integration catalog",
    )
    copy_doc(
        "07-functions-reference.txt",
        REFS / "functions-reference.md",
        "Workflow function reference",
    )
    copy_doc(
        "08-validation-and-mistakes.txt",
        REFS / "validation-rules.md",
        "Validation rules",
    )
    # Append common mistakes into the validation file? Keep separate if under 20.
    copy_doc("09-common-mistakes.txt", REFS / "common-mistakes.md", "Common mistakes")
    copy_doc(
        "10-expressions-gotchas.txt",
        REFS / "expressions-gotchas.md",
        "Expression gotchas",
    )
    copy_doc("11-snippets.txt", REFS / "snippets.md", "Reusable snippets")
    copy_doc(
        "12-interaction-forms.txt",
        REFS / "interaction-forms.md",
        "Interaction forms",
    )
    copy_doc(
        "13-autonomous-soc-template.txt",
        REFS / "autonomous-soc-template.md",
        "Autonomous SOC template",
    )
    copy_doc("14-ha-flow-recipes.txt", REFS / "ha-flow-recipes.md", "Hyperautomation flow recipes")
    copy_doc("15-connections.txt", REFS / "connections.md", "Integration connections")
    copy_doc(
        "16-api-lifecycle.txt",
        REFS / "api-integration.md",
        "Import, publish, and lifecycle behavior",
    )

    setup = []
    for rel in (
        "workflows/docs-guides/importing-the-workflows.md",
        "workflows/docs-guides/setting-up-hyperautomation-integrations.md",
        "workflows/community/README.md",
        "workflows/community/Okta/docs/importing-the-workflows.md",
        "workflows/community/Okta/docs/setting-up-hyperautomation-integrations.md",
    ):
        path = ROOT / rel
        if path.is_file():
            setup.append(f"## {rel}\n\n{path.read_text(encoding='utf-8').strip()}\n")
    write("17-console-setup.txt", "Console import and integration setup\n\n" + "\n".join(setup))
    write("18-workflow-catalog.txt", workflow_catalog())

    files = sorted(OUT.glob("*.txt"))
    if len(files) > 20:
        raise SystemExit(f"knowledge pack has {len(files)} files; Agent Builder allows 20")
    print(f"wrote {len(files)} knowledge files to {OUT}")
    for path in files:
        print(f"  {path.name}\t{path.stat().st_size}")


if __name__ == "__main__":
    main()
