# Data and licenses

| Item | Source | License | In this package |
|---|---|---|---|
| Our code (src/, scripts/, tests/, validate/, website/ source) | this study | MIT (LICENSE) | yes |
| "Compiling to linear neurons", arXiv 2511.13769v1 | https://arxiv.org/abs/2511.13769 | CC BY 4.0 | no copy; described and cited, plotted values quoted |
| MNIST (four IDX gzip files) | http://yann.lecun.com/exdb/mnist/ (mirror https://ossci-datasets.s3.amazonaws.com/mnist/) | no license stated on the original page | no; not redistributed. sha256 of each file in FEASIBILITY.md |
| Python dependencies (torch, numpy, pytest and the other pins in environment/uv.lock) | PyPI | each package's own license | no; installed by `uv sync` |
| Site build tools (Vite, TypeScript) | npm | MIT, Apache 2.0 | no; dev dependencies, not shipped in website/dist |
| results/ (accuracies, per-pair outcomes, probes) | produced by this study | MIT, with this package | yes |

No personal data is used.
