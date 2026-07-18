# Contributing

Contributions should make `oss-ready`'s repository evidence more accurate,
bounded, or useful to a first-time maintainer.

## Before opening a pull request

1. Open an issue for changes to the evidence contract, verdict rules, or public
   command model.
2. Keep runtime helpers compatible with Python 3.10 and the standard library.
3. Add a failing behavior test before changing helper behavior.
4. Run:

   ```bash
   python3 -m unittest discover -s tests -v
   ```

5. When Skill Creator is installed, run:

   ```bash
   python3 -m venv .venv
   .venv/bin/python -m pip install 'PyYAML==6.0.3'
   .venv/bin/python \
     "$HOME/.codex/skills/.system/skill-creator/scripts/quick_validate.py" .
   ```

Pull requests should state the visitor problem, evidence, change, and validation.
Do not add badges, screenshots, graphs, or public claims without a current source
and a named maintainer.
