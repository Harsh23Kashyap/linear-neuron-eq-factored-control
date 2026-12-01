# Paper selection

Speed-first rule (Harsh, 1 Dec): at most 2 candidates, take the first that passes the feasibility gate. Candidates came from the arXiv author listing for Zdancewic (export.arxiv.org, queried 2026-12-01, 20 most recent entries). No eligibility preliminary review file exists for this professor in the tracker, so nothing was carried over. He did not name or offer a paper.

## Candidate 1: Compiling to linear neurons

- Venue and year: arXiv 2511.13769v1, 14 Nov 2025 (no venue named on arXiv; ACM format, thanks anonymous reviewers).
- Authors: Joey Velez-Ginorio (University of Pennsylvania), Nada Amin (Harvard University), Konrad Paul Kording (University of Pennsylvania), Steve Zdancewic (University of Pennsylvania). Zdancewic is last author; his home page lists Velez-Ginorio as his PhD student, co-supervised with Kording. Affiliations from the \affiliation fields of the arXiv source.
- Open access: https://arxiv.org/abs/2511.13769 (CC BY 4.0).
- Code: none released. The arXiv source has no repository link; one GitHub repository search for "cajal neurons" on 2026-12-01 returned 5 unrelated repositories. The paper describes the implementation as an embedded language in PyTorch.
- Data: MNIST, public (original page http://yann.lecun.com/exdb/mnist/ and the torchvision mirror; no license file on the original page, so the license is recorded as unstated).
- Feasibility gate:
  - Authorship: pass (UPenn author, his student is first author).
  - Access: pass (arXiv PDF and LaTeX source, CC BY 4.0).
  - Artifact: partial. No released code, but the models in Experiment 2 are fully specified (layer sizes, weight counts, the compiled soft-branching rule, Adam, cross entropy). A reimplementation in PyTorch from pip is small, written by us, with no third-party code to license.
  - Data: pass (MNIST, about 11 MB download).
  - Compute fit: pass. Experiment 2 trains MLPs of about 630,000 weights on 30,000 image pairs for about 5 passes (read off the step axis of the figure); one configuration is seconds to a minute on a laptop CPU.
  - Scale: pass. The paper's grid is 5 seeds x 4 learning rates x 4 batch sizes x 4 models = 320 runs. A subset of 2 learning rates x 2 batch sizes x 3 seeds x 4 models (48 runs) still shows the reported gap and fits under 30 minutes of CPU.
  - Measure: test accuracy (a count over 5,000 pairs), no wall-clock timing.
- Substance scores: scientific value 22/30, centrality 18/25 (his group's current direction, linear types applied to neural networks), headroom 15/20 (the claim "strength of the correctness theorem relates to learning benefit" rests on 1 task family and 4 models), scale invariance 13/15, application and fit 8/10. Total 76/100.
- Result: passes the gate.

## Candidate 2: Optimal Program Synthesis via Abstract Interpretation

- Venue and year: arXiv 2602.14717v1, 16 Feb 2026.
- Authors: Stephen Mell, Steve Zdancewic, Osbert Bastani (all University of Pennsylvania per his home page, which lists Mell as his PhD student co-supervised with Bastani). Affiliation fields not re-read for this candidate because it failed the gate below.
- Open access: https://arxiv.org/abs/2602.14717 (arXiv non-exclusive license).
- Code: no repository link in the arXiv source.
- Data: CRIM13, MABe22 and YTStreams trajectory datasets.
- Feasibility gate: fail. No released code, and the headline evaluation is time to reach and prove the optimal program (seconds, log scale) against an SMT solver, which is a wall-clock timing study the card says to avoid.
- Substance scores: not scored, gate failed.

## Chosen paper

Chosen paper: Compiling to linear neurons (arXiv 2511.13769v1). It is the first candidate and it passes the gate: public data, a CPU-sized PyTorch reimplementation, and an accuracy measure. The reproduced result is Experiment 2 (conditional classification, the "EQ" task), comparing the directly programmed model D and Church-encoded model C with the type-preserving model T and the indirect model I. Main risk: no released code, so any gap from the paper may come from unstated details (see the open questions in READ_COVERAGE.json).
