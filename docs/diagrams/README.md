# Diagrams

| Diagram | Source | Export | Used in |
|---|---|---|---|
| Scoring chain (the brief's Elif example) | `source/build_figures.py` → `source/chain.pptx` | `chain.png` | report, slides |
| System architecture (production at v0.12.0) | `source/build_figures.py` → `source/architecture.pptx` | `architecture.png` | CSE 321 §2 (`s2-architecture.png`), slides |
| Class diagram (15 domain classes, plus the 6 added since November) | `source/build_figures.py` → `source/classes.pptx` | `classes.png` | CSE 321 §2 (`s2-classes.png`), slides |
| Data model (ER): main tables, keys, one-to-many links; score snapshots apart | `source/build_figures.py` → `source/er.pptx` | `er.png` | CSE 321 §3 (`s3-er.png`) |
| Velocity chart, Sprints 0–10 | `source/build_figures.py` → `source/velocity.pptx` | `velocity.png`, `../process/velocity.png` | CSE 311 §2 (`s2-velocity.png`), slides |
| Branching model | `source/build_figures.py` → `source/branching.pptx` | `branching.png` | CSE 311 §4 (`s4-branching.png`) |
| Class diagram, generated | `graph_models` straight from the code | `classes-generated.dot/.svg/.png` | CSE 321 §2 (`s2-class-diagram.png`): proof the hand-placed one matches the models |

The hand-placed figures are drawn box by box on a grid in PowerPoint, so that no label, line or box
overlaps. Each `.pptx` can be opened and nudged by hand. Before saving, `build_figures.py` checks the
geometry it drew and prints any crossing lines, lines through boxes, labels on lines or overlapping
labels. Rebuild them all with `./scripts/figures.sh` (macOS with PowerPoint; it exports through
PowerPoint so the real Avenir Next and DIN Alternate fonts are used, and copies the PNGs into the
report folders).

The class diagram has two parts. The upper part is the scoring domain. The lower part holds the six
classes added since November, around User, CourseOffering and Term, which are drawn there again in
grey. That way no line crosses another.

Rebuild the generated class diagram with `./scripts/diagrams.sh` (needs Graphviz and a configured,
possibly empty, database).
