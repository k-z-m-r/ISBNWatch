# Contributing to ISBNWatch

Thanks for your interest in contributing! This guide covers the conventions the project follows.

## Spell checking

The repository is spell checked with [Typos](https://github.com/crate-ci/typos). It only flags known misspellings, not words it doesn't recognize, so names and jargon need no special handling.

Run it with `make project-typos`. It also runs as a prek hook, so `make project-prek` and every commit check spelling. It reports typos but never fixes them.

If Typos flags a word that is spelled that way on purpose, allow it in `[tool.typos.default.extend-words]` in the root `pyproject.toml` by mapping the word to itself, as in `word = "word"`.

## Docstrings

Write docstrings in [Google style](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings), without types. The type hints already give them.

- Always omit `Raises:` sections.
- Omit `Returns:` when the function returns `None`.

```python
def health_check() -> bool:
    """Report that the service is up.

    Returns:
        Always True.
    """
```

## Pull requests

- Keep each pull request focused on a single change.
- Describe what changed and why.
