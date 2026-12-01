# Substance

## What an expert learns

On the EQ task of arXiv 2511.13769v1, a factored control with the same two digit networks and a learned head of 114 parameters recovers R = 0.727 (bootstrap 95% [0.660, 0.792]) of the compiled model's gain over the indirect model, and the compiled program adds a further 0.0326 (95% [0.0202, 0.0450]) over 5 seeds.

## Strongest objection

The factored control failed its own mechanism check in 2 of 5 seeds (parity probe 0.507 and 0.702 against a 0.90 floor), so its digit networks do not always encode parity, and R cannot be read as a pure factorization share. Also, our accuracies at the secondary cell are well above the paper's plotted values, so our reimplementation may differ from the authors' in ways that change the size of the gap.

## Auditor verdict

Accept (2026-12-01). All 11 of 11 claims trace to results files and match the site text; the validator (35 of 35) and the clean rerun (40 of 40 identical) back the numbers. The objection above is stated on the site, in FINDINGS.md and in the email, so the result is not oversold. Not parked as thin: the extension is a sealed, powered control with a stated mechanism failure.
