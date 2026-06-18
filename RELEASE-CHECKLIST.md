# Release Checklist

Use this checklist before tagging and publishing each release.

---

## Pre-Release

- [ ] Working tree is clean (`git status` shows no uncommitted changes)
- [ ] All local branches are pushed (`git push --all`)
- [ ] Version bumped in `setup.py` and `aiguard.py` (they must match)
- [ ] `CHANGELOG.md` or release notes drafted

---

## Testing

### Unit tests

```bash
python -m unittest discover tests -v
```

- [ ] All 9 tests pass (6 simulation + 3 ollama)

### Simulation

```bash
python -m aiguard simulate run                         # basic, 7/7 pass
python -m aiguard simulate run --profile advanced       # advanced, 10/10 pass
```

- [ ] Basic profile passes 7/7
- [ ] Advanced profile passes 10/10

### CLI smoke test

```bash
python -m aiguard version
python -m aiguard help
python -m aiguard report
python -m aiguard scan content "AWS_KEY=AKIA1234567890ABCDEF"
```

- [ ] `version` shows correct version number
- [ ] `help` shows all commands
- [ ] `report` generates HTML without errors
- [ ] `scan content` detects secrets

### Guarded AI runner (requires Ollama)

```bash
ollama pull llama3.1
python -m aiguard ask run "Say hello in French" --no-record
```

- [ ] Safe prompts return a model response
- [ ] Prompts mentioning `.env` or `id_rsa` are blocked
- [ ] Prompts containing secrets (e.g. `DATABASE_PASSWORD=...`) are redacted

---

## Build & Package

- [ ] `python setup.py sdist bdist_wheel` completes without errors
- [ ] `pip install dist/aiguard-*.whl` installs cleanly
- [ ] `aiguard --help` works after pip install

---

## Release

- [ ] Git tag created (`git tag v0.2.0`)
- [ ] Tag pushed (`git push origin v0.2.0`)
- [ ] GitHub Release created with release notes
- [ ] Release includes: source code, `dist/*` wheels, `requirements.txt`

---

## Post-Release

- [ ] Version bumped to next dev version (e.g. `0.3.0-dev`)
- [ ] README examples tested with released version
