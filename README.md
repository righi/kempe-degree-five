# A planar triangulation in which Kempe changes cannot always free a vertex of degree five

Michael Amor Righi. Preprint, version 3, 17 December 2026 (version 2 and version 1: 16 December 2026). DOI of version 3: [10.5281/zenodo.25365237](https://doi.org/10.5281/zenodo.25365237); all versions: [10.5281/zenodo.25268018](https://doi.org/10.5281/zenodo.25268018); version 2: [10.5281/zenodo.25299597](https://doi.org/10.5281/zenodo.25299597); version 1: [10.5281/zenodo.25268019](https://doi.org/10.5281/zenodo.25268019).

Version 3 cites the concurrent work of S. Ueno (Zenodo, doi:10.5281/zenodo.25260635), whose persistent classes are our bad-only classes, and adds an acknowledgement: Ueno independently verified the class sizes, persistence and boundary-covering data of G_67, G_81 and G_87. No mathematical statement changed. Version 2 adds Corollary 1.4: the examples solve a problem posed by W. T. Tutte (Proc. London Math. Soc. 1948, received 1945); it also corrects a pointer to the companion paper and redraws Figure 1. No other statement changed. The tags `v1` and `v2` keep the earlier versions.

This repository holds the paper, its verification supplement, the files needed to check the results, and the project notes the two documents cite.

## Contents

| Folder | What it holds |
|---|---|
| `paper/` | The paper (`kempe-degree-five.tex`, `.pdf`) and the verification supplement (`kempe-degree-five-supplement.tex`, `.pdf`), the generated tables, the figures with their generators (`figs_p3/`), and `tools/` (the table generator and checking scripts cited in the supplement). |
| `anc/` | The ancillary files: the graphs and colourings, the verifier and its controls, the Lean certificates, the Kempe–Kittell certificates with their replay program, the hand-check certificate and its checker, and the programs for Kittell's operations. `README.txt` gives one line per file and the exact commands; `SHA256SUMS` gives the checksums. |
| `lean/` | `Witness67.lean`, `Witness81.lean`, `Witness87.lean` (Lean 4 core only, no Mathlib). |
| `notes/` | The project notes and audits that the paper and the supplement cite, by sub-folder. These are working documents written by AI systems and are not polished. |

## Checking the main theorem

From `anc/`, with Python 3.8 or later (standard library only) and Lean 4:

```
sh run_all.sh
```

This runs every check for the main theorem (the 87-vertex graph) and returns a nonzero exit code if anything fails. It takes a few minutes. The individual commands, what each prints and what each establishes are listed in `anc/README.txt` and in the paper's section "Verification and reproducibility".

## How this work was produced

The research and the drafting were carried out by AI systems (Claude, Anthropic; ChatGPT, OpenAI) under the direction of the author, who takes responsibility for the paper. No human expert has independently reviewed the proofs. Details are in the paper's section "Authorship and AI contributions" and in the verification supplement.

Copyrighted source papers consulted during the work are not included.

## Licence

Paper, supplement and notes: CC BY 4.0 (`LICENSE-paper.md`). Programs, Lean files and data: MIT (`LICENSE`).
