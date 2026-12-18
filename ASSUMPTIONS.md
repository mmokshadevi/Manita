# Which rules can we change?

An **axiom** is a starting rule we agree to take for granted inside a model. A **theorem** is something we can prove once we have chosen those rules.

The short diary argument uses **two main assumptions about the observers**. You can try dropping either one.

## The setup

Both books start at a shared zero. Each hop adds one numbered entry. An entry can carry a recognizable trace of another entry. We can identify the first appearance of each trace, in both directions. The return trace identifies the encounter itself, so there is no extra waiting step.

Alice’s page 4 appears somewhere in Bea’s book. That particular page of Bea’s first appears in Alice’s book on page 16. Hide Bea’s page number.

## 1. Steadiness

**Does a rule that worked on page 1 keep working on page 100?**

Suppose page 1 in Alice’s book first appears on page 2 in Bea’s book. Steadiness says that page 2 will appear on 4, page 3 on 6, and page 4 on 8. The same requirement applies to the return rule, which may have its own multiplier.

Try removing steadiness while keeping the directions identical. Use the same rule in both books. Add twice the incoming number, but stop the *amount added* at six.

- At 4, twice the number is 8. The cap allows 6, so we get 10.
- At 10, twice the number is 20. The cap again allows 6, so we get 16.

Now the trail reads **4 → 10 → 16**.

## 2. Reciprocity

**Would the same conversion work if Alice and Bea swapped jobs?**

Suppose both directions use a steady multiplier. Reciprocity says the multipliers agree. This is like using the same clock calibration on both sides.

Try removing reciprocity. Multiply by four on the way out and by one on the way back. The trail reads **4 → 16 → 16**. The two 16s belong to different books.

## What survives?

| Rules in force | Bea’s possible page in the example |
| --- | ---: |
| Both | 8 |
| Reciprocity alone | 10 is possible |
| Steadiness alone | 16 is possible |

Each example preserves the two outer numbers. With either rule removed, 8 remains possible too. What disappears is the guarantee.

## How much can we drop?

Let both books double the numbers on **even pages**. On odd pages, let Alice’s tags appear one page later than the doubling rule would predict. Bea’s tags keep the original rule.

| Incoming page | Alice’s tag appears in Bea’s book | Bea’s tag appears in Alice’s book |
| ---: | ---: | ---: |
| 1 | 3 | 2 |
| 2 | 4 | 4 |
| 3 | 7 | 6 |
| 4 | 8 | 8 |

Both universal rules have been relaxed. The echo starting at 4 still goes to 8 and returns at 16. The echo starting at 1 now goes to 3 and returns at 6. That gives us a way to tell the two models apart.

The proof called [`interval_at_marks`](RecordClocks.lean) establishes the result for general matching blocks. It requires the first and middle numbers to lie on the matched boundaries.

<details>
<summary>Why the number of assumptions depends on what we count</summary>

- **Original picture.** A fixed set of possible histories, ordered local records, a hop count along each path and permission to skip. The algebra uses the numbered histories even if we set aside the philosophical claim that all reality is fixed.
- **Echo setup.** A shared origin, identifiable traces, both first-appearance rules and a direct return. The stronger consistency conditions in `Coherent` ensure that records persist and that no positive echo runs backwards. Some of these conditions are redundant.
- **Two behavioural assumptions.** The short proof uses repeatability under addition and equality of the two first-appearance rules. Exact agreement at selected block boundaries is a weaker alternative.
- **Measurement conventions.** The midpoint is the assigned reference time. Half the gap is separation in clock units. Converting that separation into metres requires a scale. Taking the midpoint can itself be justified by additivity, exchange symmetry and agreement when both labels coincide.
- **Other models.** The simulations separately assume a particular ordering, uniform random sampling and the longest admissible history as an ideal clock. The three-direction model also assumes two complex channels. None of those inputs are required for the simple diary calculation.

The number of available steps, the number actually taken and the number remembered can all differ.

</details>
