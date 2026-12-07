# Archive Meter — prospective protocol

This protocol and all inputs are sealed before scoring. Source: BOAD arXiv2512.23631v2, Algorithm1 and pinned implementation a32a4f8e0d2130dddb9c7fe7fb068e3d8d50e6fc, tool_gen/tool_evolution_engine.py, choose_subagent_tools. This is an isolated archive-growth accounting study, not an end-to-end BOAD/SWE-bench reproduction. No LLM, API, Docker, benchmark task, judge or generation cost is run or measured.

## Source baseline and assumptions

The paper permits one new sub-agent per round with p=theta/(theta+current archive size). The implementation computes this p once before a loop over K team slots; independent random draws in those slots may each create a new sub-agent. Conditional on the round's starting size, the new count is Binomial(K,p). Probability is not recomputed between slots. The code adds an entry on successful generation; exceptions can leave a slot unfilled. Our primary model assumes every attempted generation succeeds, creates one distinct entry, and no entries are removed. Warmup succeeds or fails without changing the number of archived entries. Initial archive sizes are explicit conditional starting states, not a claim about paper bootstrapping. UCB identities, helpfulness, task performance and any pruning/resumption are outside this growth model.

First implement the published one-draw rule and the source-derived K-draw rule. Validate the latter against actual extracted reviewed choose_subagent_tools function using deterministic random streams and a stub generator/archive, with warmup disabled. Do not import or initialize the full engine. The stub replaces model generation, not the branch being tested. No upstream constructor, script, API or filesystem deletion is executed. Preserve MIT attribution for the isolated method if redistributed.

## Fixed cohort and endpoints

Initial archive n0 in[1,3,6]; rounds T in[10,20,40]; team slots K in[1,3]; theta in[1/2,1,2,4]. This is72configurations. Compute exact final growth distributions for three rules: paper one-draw, implementation K-draw with round-fixed p, and a simple round-index control with one draw p=theta/(theta+n0+t), t=0..T−1. The last control is a resource-accounting comparator, not a proposed equally effective agent-design method.

For every distribution report mass sum, expectation, second moment, and upper-tail probabilities for increment caps[2,4,8,16]. Keep histories of mean growth. Primary baseline endpoint: count of K=3 configurations in which the implementation's probability of more than4 new agents exceeds the paper rule's probability. K=1 equality is a null control. No expected sign is a pass requirement: retain zero/negative/tied outcomes. No statistical sample, seed search or confidence interval: exact finite state probabilities under declared independent-draw assumptions.

## Extension: chance-constrained configuration selection

For each n0,T,K, increment cap C in[2,4,8,16] and risk allowance alpha in[1/20,1/10,1/5], choose among the same four theta candidates using the implementation rule. There are216contexts. Mean-budget control selects the largest theta with E[new]≤C. Risk-budget policy selects the largest theta with P(new>C)≤alpha. If no candidate meets a criterion, return null, not an invented theta0 or guaranteed feasible configuration. Do not assume monotonicity across theta; evaluate all candidates exactly.

Primary extension endpoint: contexts with a nonnull mean-budget choice whose exact overrun probability exceeds alpha; compare with violations for nonnull risk-budget choices. Report null counts, theta disagreements and loss of expected exploration separately. A stricter risk result is a resource guarantee in this model, not a performance or accuracy improvement. All candidates see identical horizon, initial archive, slots, budget and distribution assumptions. No generation dollar cost is assumed. A hard cap could enforce zero overruns but changes the process; it is not substituted here.

## Controls, validation and replay

K=1 implementation equals paper distribution at every round. T=0 all mass at0. Theta0 auxiliary limit has no growth for positive n0. Empty initial archive auxiliary first round: paper creates1, implementation createsK; not part of primary cohort. Exact source branch probes: initial sizes[0,1,3,6], theta cohort, K cohort; all tuples of random values[0,1/4,1/2,3/4,99/100] of lengthK. Verify generated count and p frozen at round start. This is2080 deterministic calls, not Monte Carlo estimates.

Runner uses forward state propagation with rational probabilities and closed-form binomial transitions. Independent checker uses a different backward dynamic program for tail events, a recurrence for first/second moments, and explicit bitstring transition enumeration for code-rule states. Check every selected theta, null choice, denominator, distribution mass, tail and summary. Plant corrupted probability mass, tail, selected theta and missing configuration. Same-environment rerun should be byte-identical; retain raw outputs, times, environment, first failures and deviations. Python standard library; original method extracted only after source review.

## Budget and stopping

One sealed cohort, one source-branch probe set, no model resources or private data. Target local runtime under5minutes; if exceeded, preserve partial outputs and revise prospectively before further scoring. No new evaluation points chosen after outcomes. Exact distributions may be stored as common denominator plus integer numerators, with decimal copies only for plots. All scientific decisions use fractions. Any later browser budget query outside sealed caps/alphas is exploratory application use and does not change primary counts.
