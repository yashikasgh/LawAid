# Step 4G E4 score correction recommendation

The existing fusion uses the minimum distance across dense and lexical sources as if it were a semantic distance. In the saved run, the keyword floor supplied the bonus for 158 of 160 final sections. This changes rankings and makes the bonus partly a lexical prior. A constant bonus can cancel between equally affected sections while favoring them over candidates with smaller bonuses. The post-hoc sensitivity CSV shows changes in both ordering and membership.

## Smallest correction

In the research-only `fuse_channels` wrapper, collect measured distances from the dense channel by section. Keep `dense_distance` and `dense_similarity` null when a section has no dense candidate. Preserve lexical distance and score under separate names. Apply a semantic bonus only when a measured dense value exists, and only after validating the distance transform’s unit-vector assumptions. For missing dense values, use an explicit zero bonus with a missingness flag. Keep weighted RRF and channel ranks unchanged. If a lexical prior is desired, define and report it as a separate channel component with a documented weight.

The existing reranker selects the minimum across all source distances. The wrapper must therefore derive the semantic component from dense candidates directly or provide a research-only reranking interface with source-aware distance selection. Preserve historical Step 4F outputs and label them as using mixed-source distance bonuses.

## Proposed synthetic regression tests

- A section with dense distance 0.8 and keyword proxy 0.12 retains dense distance 0.8 and its semantic bonus derives from 0.8.
- A keyword-only section has null dense distance and similarity and zero semantic bonus.
- A dense-only section preserves the measured distance and receives the configured bonus.
- A title-only section does not receive a semantic bonus from the title heuristic.
- Disabling the bonus preserves weighted RRF scores and uses a deterministic tie rule.
- Missing or nonfinite dense distances fail validation or are explicitly marked missing. Channel source metadata survives duplicate-section aggregation.

No correction was applied or executed in Step 4G. A new versioned exploratory E4 run is needed to validate the corrected implementation and its artifacts after these changes. The saved candidates support post-hoc sensitivity analysis now. A rerun is unnecessary for that analysis. Official benchmark status remains BLOCKED.
