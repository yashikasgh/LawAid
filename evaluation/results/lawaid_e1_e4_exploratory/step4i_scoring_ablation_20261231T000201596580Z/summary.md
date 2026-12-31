# Step 4I exploratory scoring replay

Eight cases. B–D share the exact saved Step 4H candidate lists. D reproduced all saved top-20 rankings and scores. A reuses Step 4C E2; its top-20 section order matches the saved dense list.

| Pair | Mean Jaccard 5 | Mean Jaccard 10 | Mean Jaccard 20 |
|---|---:|---:|---:|
| A–B | 0.158 | 0.336 | 0.478 |
| A–C | 0.227 | 0.377 | 0.485 |
| A–D | 0.517 | 0.620 | 0.765 |
| B–C | 0.804 | 0.845 | 0.976 |
| B–D | 0.440 | 0.592 | 0.636 |
| C–D | 0.537 | 0.654 | 0.636 |

Overlaps describe ranking changes only. A–B changes both candidate availability and fusion scoring. B–C isolates diminishing weights, C–D isolates the dense bonus. Replay timings are single-pass in-memory scoring or baseline selection. Historical retrieval timings have different scopes and cannot establish comparative latency. No relevance metrics were computed. Official benchmark BLOCKED.
