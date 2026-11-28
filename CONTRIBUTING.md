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


## Pull requests

- Keep each pull request focused on a single change.
- Describe what changed and why.
