# Archive Meter: bounded findings

In all 36 three-slot configurations, the pinned implementation rule has a higher probability of creating more than four new archive entries than Algorithm 1's one-draw-per-round rule. All 36 one-slot configurations match exactly. This is a source-rule and resource-accounting result, not a reproduction of BOAD's issue-resolution performance.

The protocol fixed 72 configurations: three initial archive sizes, three round budgets, one or three team slots, and four concentration values. Three creation rules yield 216 exact finite-horizon distributions. The implementation computes p = θ / (θ + archive size) once before drawing independently in K slots; its conditional increment is binomial. Algorithm 1 draws once. The round-index control draws once with θ / (θ + initial size + round index). It is a resource comparator, not a proposed equally effective agent-design system.

## Budget selection

Across 216 fixed budget contexts, the mean-based selector makes 144 nonnull choices; 65 exceed the specified overrun-risk allowance. The risk-based selector makes 126 nonnull choices, none exceeding its criterion; it returns no feasible candidate in 90 contexts. The mean-based selector returns no candidate in 72 contexts. The selectors disagree in 65 contexts: 47 select different nonnull configurations, and 18 have a mean choice but no risk-feasible choice.

Each selector takes the largest feasible θ from {½, 1, 2, 4}. Meeting the risk criterion is by construction, checked independently. It is not an empirical success-rate improvement or a new optimization theorem. A lower exploration rate may hurt discovery quality; that tradeoff is not measured.

Default context 115 starts with three entries, runs 20 rounds with three slots, allows at most eight new entries and sets a 5% overrun allowance. The mean-based choice θ = 1 has expected growth 7.9560245160 but overrun probability 36.9597878969%. The risk-based choice θ = ½ has expected growth 5.2139086818 and overrun probability 2.4680578556%. These are exact model-derived probabilities, with rounded numbers shown here. Exported certificates retain the fractions and complete saved laws.

For the same θ = 1, initial size three and 20 rounds, the implementation's expected growth differs from the paper's one-draw rule. The interface exposes both distributions and the round-index control rather than treating the paper and code as interchangeable.

## What was executed and validated

The complete 25-page paper, references, Appendices A.1–A.4 and B, all six tables and Algorithm 1 were read. Relevant pinned code was inspected. Only the reviewed `choose_subagent_tools` method was extracted and run with a stub generator/archive and warmup disabled. All 2,080 deterministic branch probes pass. No full engine initialization, model/API call, Docker task or benchmark harness was executed.

The runner propagates rational probabilities using binomial transitions. A separate backward dynamic program checks 864 exact tail events and 432 exact moments. Normalization and nonnegativity cover all 6,936 stored masses. An additional 80-digit pointwise numerical calculation agrees within absolute 10⁻⁷⁰. All 216 budget choices and four planted corruptions are checked. Same-environment replay is byte-identical. The actual browser helper matches 2,592 exact law/cap/risk checks and all 216 paired choices.

There are 160 auxiliary controls: 72 zero-horizon, 72 zero-concentration limits with positive initial archive, and 16 empty-archive first-round controls. The original runner stopped at Python's 4,300-digit integer serialization ceiling before writing results. The retained correction only raises the ceiling for trusted generated integers. Inputs, probability rules and endpoints were unchanged.

## Limits

The primary model assumes every attempted generation succeeds, creates a distinct entry and causes no removals. Actual generation failures, resumption/pruning, warmup resource costs, UCB-dependent usefulness and task rewards are outside it. Archive entry counts are not token, dollar or runtime measurements. No published BOAD benchmark score is remeasured, and inherited demonstration trajectories are not treated as BOAD outcomes.

The source's logarithmic-growth statement is not validated or refuted by finite-horizon counts here. There is no random sample, seed tuning or statistical confidence interval. The probability statements are exact only under the declared finite model. Custom browser caps or risk levels outside the sealed grid are exploratory budget queries and do not change the primary denominators.
