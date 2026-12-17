# Changelog

All notable changes to ComicIt are listed here. Versions follow [Semantic Versioning](https://semver.org).

## [1.1.0] - 2026-12-17

### Added
- `comicit.py`: a command-line tool at the top of the repository. It works from a downloaded ZIP with Python 3.9 or newer and nothing to install: `new` starts a script, `draw` draws it, `cast` draws the characters, `scan` collects facts about a codebase and `readme` puts a comic in a README
- `PROMPT.md`: the whole skill in one file, for ChatGPT, Gemini, Copilot or any other AI chat, with notes on what to do when the chat can't run commands. `tools/build_prompt.py` builds it from the skill files, and the tests fail if it falls out of date
- Install steps for every agent that reads `SKILL.md`: one `npx skills add` command, a table of skills folders, and a ZIP for the Claude apps
- Tests for the command-line tool and the prompt

## [1.0.0] - 2026-12-11

First full release. See the [release notes](https://github.com/jainiltailor/comicit/releases/tag/v1.0.0).
