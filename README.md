# Archive Meter

An independent budget-risk companion to *BOAD: Discovering Hierarchical Software Engineering Agents via Bandit Optimization*, Xu et al., arXiv 2512.23631v2 (2026).

Website: https://harsh23kashyap.github.io/archive-meter/

Start with budget context 115. Its mean-feasible θ = 1 choice expects fewer than eight new entries but has a 36.96% probability of exceeding eight. The risk-feasible θ = ½ choice has a 2.47% overrun probability and lower expected exploration. Inspect all four candidates, compare the paper and implementation creation rules, and export a certificate. No agent or model runs when the page loads.

## Reproduce

Python standard library only for the scientific study. Run `python3 code/check.py` to validate saved laws and choices and reject four corruptions. Run `python3 code/run.py` to regenerate the sealed cohort. Run `python3 code/source_probe.py` for the isolated reviewed source-branch probes. This last command uses a stub generator/archive and disables warmup; it does not initialize the upstream engine or invoke a model/API.

`study/PROTOCOL.md`, `study/inputs.json` and `study/seal.json` fix the cohort before scoring. `results/study.json` contains all exact laws and decisions. Each law uses one common denominator and integer numerators. The browser loads four relevant case files on demand, checks their hashes, and calculates budget risks and choices using exact integers. `python3 build.py` regenerates these public derivatives and the hashed script from `src/app.js`.

Read `FINDINGS.md` for results, the exploration tradeoff, retained first failure and limits. `QUALITY.md` scopes interface evidence and unverified manual checks. `SOURCES.md` records reading coverage and source details. Original materials are MIT licensed; the upstream excerpt retains its separate MIT notices in `code/UPSTREAM_LICENSE`. No author or university affiliation or endorsement is implied.
