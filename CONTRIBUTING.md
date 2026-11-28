<!-- cspell: ignore pyproject -->
# Contributing to ISBNWatch

Thanks for your interest in contributing! This guide covers the conventions the project follows.

## Spell checking

The repository is spell checked with [CSpell](https://cspell.org). Configuration lives in `cspell.json`.

### Keep the dictionary small

The shared `words` list in `cspell.json` is intentionally kept short. A word may only be added to it when it appears in **three or more distinct files** that CSpell actually checks. Files listed in `ignorePaths` (or excluded by `.gitignore`) do not count toward the three.

For a word that appears in fewer than three files, ignore it in the file itself with an inline comment, using whatever comment syntax that file supports:

```python
# cspell: ignore Kazimer
```

When a word reaches three files, move it into `cspell.json` and remove the inline comments it replaces. When a word drops below three files, move it back out.


## Dependencies

Pin dependencies in `pyproject.toml` with the compatible release operator (`~=`) and a full version, for example `ruff~=0.17.2`. This allows patch updates (`>=0.17.2, <0.18`) while blocking upgrades that may break things.

The exception is `requires-python`, which stays a lower bound (`>=`). The exact interpreter version is set in `.python-version`.

## Pull requests

- Keep each pull request focused on a single change.
- Describe what changed and why.
