# UI spec: compiled parity check, a netlist sheet

## Audience and job

A programming-languages reader (the paper's author first, then a student in the area) who wants to know in two minutes whether the compiled program or the two-network split explains the EQ result, and then check one setting's numbers against their evidence. The job: read the question and the result, pick a setting and two models, see where they sit, read the claims behind the values, and save a record that a checker accepts.

## Direction from the research object

The paper compiles a small program (are two digits the same parity) into the linear layer that joins two digit networks. The object is a circuit: two image inputs, two digit networks, a join, one answer. The page is drawn like a netlist sheet: a plain off-white sheet, hairline wires, labelled blocks, and one teal accent used only for the compiled join (model D). Our control F swaps that block for a learned head, so the same drawing explains both halves.

## Type pairing

Seravek for headings and labels (weights 400 and 500), Charter for body text, Menlo for values and block labels with tabular figures. Fallbacks: system-ui, Georgia, ui-monospace. Sentence case everywhere, no tracked uppercase.

## Palette and contrast

Declared in palette.json, checked by `prt contrast`.

- Light: sheet #f7f6f1, ink #1d2326, muted ink #4a5458, wire #6b7579, accent #106d74.
- Dark: sheet #12181a, ink #e6ebe9, muted ink #a9b4b4, wire #7d8a8c, accent #5cc4c9.
- Accent is used for the compiled join, the selected model in the chart and the focus ring; nothing else is coloured.

## Spacing

4px base; steps 4, 8, 12, 16, 24, 32, 48. Section gap 48, group gap 16, inside a group 8. Measure 68ch for prose.

## Layout archetype

Netlist sheet split: left column carries the question and finding, right column the circuit drawing; below, one application panel (setting, two models, chart, evidence, export) and then the disclosures. Everything collapses to one column under 48rem.

## Signature visualisation

An inline SVG circuit: two digit image inputs, two digit-network blocks, a join block that reads "compiled eq" for D and "learned head" for F, and an answer node. A four-step stepper walks a saved test pair through it.

## Measured chart

One dot plot of mean test accuracy for the four models in the chosen setting, on a full 0 to 1 scale, the two chosen models marked, with the paper's plotted levels as a dashed tick where a claim states them.

## Control states

Buttons and selects: 44px minimum, hairline border, hover darkens the border, pressed shifts the surface one step, focus is a 3px accent outline, disabled is muted ink with no border change. Radio cards for the setting show the selected state with an accent left rule and a check text.

## Motion

Only the stepper moves, only after the visitor presses Play, 4 steps, then it stops. Pause and Reset are always shown; hidden tabs pause it. Under reduced motion the Play button is hidden and the step buttons remain.

## Copy tone

Plain and specific, numbers with their denominators, every heading names the setting its claims come from. No exclamation marks, no hype.

## References used

1. Classic logic-schematic sheets (IEEE 315 block style): decided the hairline wires and labelled rectangular blocks.
2. The paper's own figure of the EQ pipeline (arXiv 2511.13769v1, Section 5.2): decided the four stages of the stepper.
3. Edward Tufte's dot plots in "The Visual Display of Quantitative Information": decided a dot plot on a full scale instead of truncated bars.
4. Unslop signs list (Damir Sokolovsky, CC BY 4.0): decided one accent, no glows, sentence-case labels.
