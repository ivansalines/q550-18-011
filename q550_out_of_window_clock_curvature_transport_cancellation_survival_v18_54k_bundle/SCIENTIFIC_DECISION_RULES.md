# Predeclared decision rules

1. A transported clock is evaluated with coefficients and centers fixed from v18.54j before any external xi samples are inspected.
2. `source_ratio <= 0.1` corresponds to at least 90% local reduction in source norm; `<= 0.5` at least 50%; `<1` any reduction.
3. Compare the contiguous sampled components containing the anchor and any detached components; report censoring at evaluation boundaries.
4. A positive sampled clock rate is a necessary samplewise sanity check, not interval-certified monotonicity.
5. Outside-fit samples within authenticated input xi support are *out of the construction window* but not independently integrated trajectories.
6. Holdout on parent-j's near-anchor segment is not equivalent to this out-of-window transfer.
7. Do not infer material clock uniqueness, globally selected resonance, or transport mechanism from the frozen counterfactual alone.
