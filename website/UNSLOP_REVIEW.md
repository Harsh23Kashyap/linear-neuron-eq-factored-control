# Unslop review

Method: the signs list from Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), read against 3 QA screenshots: qa/screenshots/desktop-home.png, tablet-text-200.png and phone-text-250.png, from the second QA run (41 of 41 checks passed).

## Signs checked

- Surfaces and color: one off-white sheet, white panels, hairline borders, no gradients, glows or blobs. One teal accent, used for the compiled join, the chosen dots, the claim ids and focus. No change needed.
- Type: headings at weight 500, sentence case, no tracked uppercase, tabular Menlo figures for every value. Found: chosen chart row labels at weight 600. Fixed to 500.
- Icons: none. No emoji.
- Spacing: 4px steps; sections 2rem apart with hairline rules. No change needed.
- Copy: no greetings, no exclamation marks, no hype, labels and buttons without trailing periods. One meta phrase ("The limit sits with the claim") rewritten as "One limit".
- Components: one chart, one series of dots with the accent only on the two chosen models; no badges or pills.
- Hero: asymmetric split, question and finding on the left, the circuit on the right, one primary action. No change needed.
- Motion: only the user-started stepper, 4 steps, stroke color transition only; hidden under reduced motion.

## Found in the enlarged-text screenshots

- At 200% text on tablet the dot plot and the circuit shrank with the column while the page text grew, so their labels were too small to read. Fixed: the dot plot now has a 32rem minimum width and the circuit a 22rem minimum width, each inside a named, focusable scroll region, so their labels grow with the text.
- The fix was confirmed only by the later QA runs passing (41 of 41, overflow and narrow-column checks included). The screenshots were not reopened after the fix because the review was capped at 3 screenshots.
