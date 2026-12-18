# Reproducing the first study

Each check runs from the project root. The [illustrated paper](Can%20records%20make%20a%20clock.pdf) explains the examples on pages 1–10 and gives the technical arguments on pages 11–17.

## Check the exact results

Use Lean 4.37.1 with the bundled standard library. The `lean-toolchain` file selects that version when using Elan.

```sh
lean RecordClocks.lean
```

The file contains 35 theorem declarations including auxiliary lemmas. It prints the logical dependencies of selected results. These Lean dependencies are distinct from the physical assumptions in the [diary model](ASSUMPTIONS.md).

| Question | Lean declaration |
| --- | --- |
| What does the reading convention imply? | `midpoint_identity`, `interval_iff`, `symmetric_time` |
| Which regularity rules suffice? | `from_record_rules`, `interval_at_marks` |
| Can the same outer numbers admit different histories? | `same_outer_records` |
| How far can a rounded clock drift? | `bounded_residual`, `ceiling_bound` |
| What if the rule must hold at every single hop? | `mirror_rigidity` |
| Can three observers share a fixed calibration? | `loop_necessary`, `loop_sufficient` |
| Which channel identities hold for integer inputs? | `channel_sign`, `single_row`, `two_rows` |

The probability limit on page 13 is a written proof. The physical interpretation remains a hypothesis.

## Run the numerical experiments

Use Node.js 20 or newer. The script uses the standard library and deterministic seeds. Node.js 24.22.1 produced the saved results. Every run checks the chain algorithms against direct searches on small inputs.

```sh
node count-histories.js --quick
node count-histories.js --quick --calibrate
```

For the full runs, omit `--quick`. The two commands print CSV to standard output. The larger cases can take several minutes.

```sh
node count-histories.js
node count-histories.js --calibrate
```

Compare with [the main run](results/histories.csv) and [the independent calibration](results/calibration.csv). The quick checks use fewer trials.

## Reading the results

Each world is a single fixed collection. A chain is a sequence of mutually compatible records. In the first model the order is defined by two lists. In the second it is defined by the possibility of appending two-channel readings. The clock counts a longest chain, including a final hop to each designated endpoint.

The field `meanN_over_meanT` divides the visitor’s mean count by the reference mean midpoint. The field `skippedRatio` keeps every second step on the visitor’s path and includes the endpoint. The absolute residual averages the size of the difference between $n^2$ and $pq$ divided by $T^2$ over individual worlds. The two standard errors quantify Monte Carlo uncertainty in the residual and the ratio.

In the slower case with a mean of 65,536 records, the ratio was 0.987. The dense limit gives 0.960. Fresh balanced clocks predicted 0.990 at that finite size, consistent with the measured ratio within sampling error. See pages 15–16 for the test and its limitations.

## Rebuild the illustrated paper

The [source](paper/build.py) contains the text, original illustrations and rounded tables for this edition. The full numerical results are in [results](results/). Editing the CSV files alone will leave the printed tables unchanged.

The published build used Python 3.12 and ReportLab 4.4.9. The layout uses locally installed Calibri, Georgia and Cambria fonts. The script looks in the Windows Fonts directory by default. You can point `RECORD_CLOCKS_FONT_DIR` to a directory containing those font files.

```sh
python -m pip install reportlab==4.4.9
python paper/build.py
```

The build replaces the PDF at the repository root. Check the printed page measurements and inspect the resulting pages after editing.
