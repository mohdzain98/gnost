# 0.9.0 test checklist (rc2)

Local file (gitignored). Tick each box; note anything odd under it. Use a scratch project, not a real one.

## 0. Run rc2 with uvx (no install, no venv)

`gnost` below is a shell function that runs the rc2 build from TestPyPI. Paste it in the terminal you test in:

```bash
cd /Users/mohdzain/Documents/GitHub/gnost
export GNOST_NO_UPDATE_CHECK=1 GNOST_HOME=$PWD/.cache/0.9.0/home GNOST_LEARN_DIR=$PWD/.cache/0.9.0/learn
gnost() { uvx --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ --index-strategy unsafe-best-match --from "gnost==0.9.0rc2" gnost "$@"; }
gnost --version        # expect: gnost 0.9.0rc2 (the first run is slow: it downloads everything once)
```

`--index-strategy unsafe-best-match` lets uv take the dependencies from PyPI and gnost from TestPyPI. The function
only exists in that terminal, so your real `gnost` is untouched, and `GNOST_HOME` and `GNOST_LEARN_DIR` keep your
real `~/.gnost` untouched. Make a scratch project:
`cp -r tests/fixtures/package_app .cache/0.9.0/proj && cd .cache/0.9.0/proj && git init -q`.

- [ ] `gnost --version` says 0.9.0rc2
- [ ] `gnost --help` lists mcp, skill, learn, agent, with an options section for each
- [ ] Other channels (optional): `npx gnost-cli@next --version`, `docker run --rm ghcr.io/mohdzain98/gnost:rc --version`

## 1. Existing commands still work (no regression)

- [ ] `gnost summary .`, `stats .`, `folders .`, `files . --top 3`
- [ ] `gnost onboard . --no-progress` writes `.gnost/` (ONBOARD.md, flow, insights.json); run twice, the files are identical
- [ ] `gnost analyze . -o` prints a score and writes `.gnost/analysis/analysis.html`; `gnost open report`
- [ ] `gnost changes HEAD~1` (needs two commits) prints files, blast radius, risk

## 2. `gnost skill`

- [ ] `gnost skill . --dry-run` lists what it would write, writes nothing
- [ ] `gnost skill .` writes `.claude/skills/gnost-quality/` and `.agents/skills/gnost-quality/` (SKILL.md at most 60 lines + reference); the project skill appears once `onboard` has run
- [ ] Run it again: files are "unchanged", not rewritten
- [ ] `--kind quality`, `--kind project`, `--kind style` (style needs a profile, see 3)
- [ ] `--writer claude-rules` / `cursor` / `agents-md` each write their format; `--writer all` writes every target
- [ ] `--language python` limits the rules to Python
- [ ] A hint about Gemini trusted folders is printed for `agents-skills`
- [ ] `gnost init . --agents` also writes AGENTS.md and the skills
- [ ] `gnost onboard .` refreshes the project skill where it was written

## 3. `gnost learn` and the style skill (Python only)

- [ ] `gnost learn .` prints "Learned N Python files ... counts only"; nothing outside `$GNOST_LEARN_DIR`
- [ ] `gnost learn --list` shows the profile; open the JSON in `$GNOST_LEARN_DIR/profiles/`: counts only, no source text
- [ ] `gnost learn <another folder> --as ref1` keeps a reference profile
- [ ] `gnost skill . --kind style` writes `gnost-style` with only rules at 80% or more of 20 or more cases, each with evidence
- [ ] `gnost skill --kind style --user` writes to your (scratch) home; `--kind all` never writes the style skill
- [ ] `gnost learn --forget NAME` removes the profile
- [ ] After `gnost analyze . -o`, run `gnost learn .` again: profile is weighted by the score

## 4. `gnost agent` and `--agent` (needs Claude Code; Codex and Gemini cannot be tried here)

- [ ] `gnost agent list` shows claude, codex, gemini and which are installed
- [ ] `gnost agent use claude` shows what the agent may do, saves only after "y"; a "n" saves nothing
- [ ] `gnost learn . --agent` shows the file count and size first, then validated patterns; secrets never sent
- [ ] `gnost skill . --agent` rewords a skill; the line count and numbers stay the same
- [ ] `gnost agent off` turns it off; `learn --agent` then refuses
- [ ] A remote address (`gnost learn https://github.com/...`) with `--agent` and no name is refused

## 5. MCP (`gnost mcp`)

- [ ] Register (in the scratch project), then restart Claude Code:
      `claude mcp add gnost --scope project -- uvx --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ --index-strategy unsafe-best-match --from gnost==0.9.0rc2 gnost mcp .`
      Remove it afterwards: `claude mcp remove gnost --scope project`
- [ ] Ask the agent to run `gnost_rules` (python): rules with severity and fix
- [ ] Ask it to run `gnost_check` on a file with a missing docstring: findings, worst first, with the fix
- [ ] `gnost_check` on a path outside the project is refused
- [ ] The other tools still answer (entry points, imports, risky files, what a change touches)

## 6. Maven plugin (optional, needs the rc build)

- [ ] `gnost:skill`, `gnost:learn`, `gnost:agent` run with default settings; `gnost.agent` and `gnost.user` parameters are accepted

## 7. Windows and macOS (CI covers them; spot-check if you have the machine)

- [ ] The `windows-tests` job of the rc2 run passes (the three fixed tests)
- [ ] `verify` jobs pass on every OS

## 8. Docs

- [ ] https://gnost.readthedocs.io (latest): the usage page lists skill, learn, agent; the agents page has "Does it help?"; learn and agent pages read well

## Result

| area | ok | notes |
|---|---|---|
| install | | |
| old commands | | |
| skill | | |
| learn | | |
| agent | | |
| mcp | | |
| docs | | |
