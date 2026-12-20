# gardening_trials

Comparable home-gardening and controlled-trial metadata log under identical fields:

- **Systems supported:** `container`, `raised_bed`, `grow_bag`, `terrace_bucket`, `hydroponic`.
- **Amendments & pest notes:** Record homemade compost batches, soil/substrate mixes, and verified external notes with `source_ref` (no unverified claims treated as settled facts).
- **Electrical/electroculture notes:** Log exact setup and safety boundaries; keep a matched control without electrical input.

## Run
```bash
python3 gardening_trials/validate_trials.py

```

Outputs `clean_trials.csv` and `quarantine_trials.csv` with strict row accounting (`Input = Clean + Quarantined`).

```

### Quick Check & Commit

```python
%%bash
cd /content/agri-edu-auditor
python3 gardening_trials/validate_trials.py
git status --short
```
