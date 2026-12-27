# Skills for AI Agents

A collection of reusable skills. Each skill lives in its own folder with instructions, documentation, and usage examples.

[Russian documentation](README.ru.md)

## Skills

| Skill | Description |
| --- | --- |
| [CEO Review](ceo-review/README.md) | Tough, constructive reviews of ideas, results, and reports from a CEO's perspective: business value, strategy, risks, scalability, and clarity. |
| [Shantaev Design](shantaevdesign/README.md) | Presentations and Word reports in one minimalist Apple-inspired style: ready-made building blocks, samples, PDF export, and a visual check. For any AI agent, macOS and Windows. Instructions in Russian. |

## Install a skill

Copy the skill folder to the place where your AI agent keeps its skills. For Claude Code, that is `~/.claude/skills`.

In Codex, you can use `$skill-installer`:

```text
$skill-installer install ceo-review from https://github.com/ShantaevEB/skills/tree/main/ceo-review
```

Or use the installer from your local Codex installation, specifying the skill folder:

```sh
python3 ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --repo ShantaevEB/skills --ref main --path ceo-review
```

The installer does not overwrite an existing skill with the same name.

## Repository structure

```text
README.md             Skill catalog and installation guide
README.ru.md          Russian documentation
ceo-review/
  README.md           Description, installation, and examples
  SKILL.md            Skill instructions
  agents/openai.yaml  Display name and description in the Codex UI
shantaevdesign/
  README.md           Description, requirements, installation, and examples
  SKILL.md            Skill instructions (in Russian)
  preview/            Sample images for the README
  scripts/            Building blocks, samples, and PDF export
```

## Add a skill

Create a separate folder with a short name in `lowercase-with-hyphens` format. The required file is `SKILL.md`, with `name` and `description` in its YAML frontmatter and instructions for the agent in the body.

Add a README covering the skill's purpose, installation, and an example invocation, then add it to the table above. Include `agents/` metadata, scripts, references, and assets only as needed.
