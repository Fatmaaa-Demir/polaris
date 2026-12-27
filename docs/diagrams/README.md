# Diagrams

| Diagram | Source | Export | Used in |
|---|---|---|---|
| Scoring chain (the brief's Elif example) | `source/build_figures.py` → `source/chain.pptx` | `chain.png` | report, slides |
| System architecture | `architecture.mmd` | `architecture.png` | CSE 321 §2, README |
| Class diagram (15 core classes) | `source/build_figures.py` → `source/classes.pptx` | `classes.png` | CSE 321 §2, slides |
| Velocity chart | `source/build_figures.py` → `source/velocity.pptx` | `../process/velocity.png` | CSE 311 §2, slides |
| Class diagram, generated | `graph_models` straight from the code | `classes-generated.dot/.svg/.png` | proof the hand-placed one matches the models |
| ER diagram | `er.mmd` (spec §5.1) | `er.svg/.png` | CSE 321 §3 |

The scoring chain, class diagram, and velocity chart are hand-placed PowerPoint
figures. Rebuild them with `./scripts/figures.sh` on macOS with PowerPoint; it
exports through PowerPoint so the real Avenir Next and DIN Alternate fonts are
used. The current system architecture is maintained in `architecture.mmd` and
exported by `scripts/diagrams.sh`. The legacy PowerPoint architecture source is
not used for the maintained architecture export.

Rebuild the generated class diagram, architecture, and ER diagram with
`./scripts/diagrams.sh`.
