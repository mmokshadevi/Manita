# Record Clocks

How much of our experience of time and distance can we explain through the records available to an observer?

## First study · Can records make a clock?

Imagine finding two completed diaries. The pages are numbered, but nobody wrote down the date or the time.

Alice tucked a pressed flower into page **4**. Bea drew that flower on one of her pages. Alice first mentions Bea’s drawing on page **16**.

**Can you work out which page Bea drew on?**

If each crossing doubles the page number, the trail is **4 → 8 → 16**. If Bea uses twice as many pages for the same story, the trail can be **4 → 16 → 16**. Alice sees the same two page numbers both times.

The first study treats the two diaries as fixed. It leaves open how an observer comes to distinguish one experience from another and count the steps between them.

## The first result

We test two extra rules. **Steadiness** means the conversion stays the same throughout the history. **Reciprocity** means it works the same way in both directions. Together they make the middle number predictable and give a familiar equation from special relativity when the observer uses the midpoint and half-gap of the outer readings.

The original freedom to skip records also admits other answers. Finding out which assumptions we can weaken is part of the project.

[Explore the two rules, one at a time](ASSUMPTIONS.md) · [Read the illustrated paper](Can%20records%20make%20a%20clock.pdf)

<details>
<summary>The calculation in three lines</summary>

Let the outer entry numbers be $p$ and $q$, and the independently counted middle entry be $n$. All counts start at a shared zero. For positive marks, the two rules give

$$
\frac{n}{p}=\frac{q}{n},\qquad n^2=pq.
$$

Give the midpoint and half-gap the names $T=(p+q)/2$ and $X=(q-p)/2$. Then

$$
n^2=(T-X)(T+X)=T^2-X^2.
$$

For the flower, $T=10$, $X=6$, and $n=8$. Calling $X$ a signal distance in clock units is a modelling choice. A physical theory would also have to identify the records, explain the conversion rule and connect it to measured signals.

</details>

## Evidence and scope

The exact result is conditional. The paper also explores two statistical models in which the longest available sequence of records serves as an ideal clock. Their assumptions differ from those of the diary example.

- [Lean proofs](RecordClocks.lean) cover the integer clock rules, counterexamples, rounding bounds and related algebra.
- [Simulation](count-histories.js) generates fixed record sets and counts compatible histories.
- [Reproduction notes and results](REPRODUCE.md) include a case where short clocks differ appreciably from the limiting prediction.

The argument draws on [Bondi’s clock comparison](https://people.maths.ox.ac.uk/lmason/Sr/sr06.pdf#page=15), [Knuth and Bahreyni’s work on ordered events](https://arxiv.org/abs/1209.0881) and [Bollobás and Brightwell’s work on random partial orders](https://doi.org/10.1090/S0002-9947-1991-0986685-9). The paper gives further sources on page 18.

## Credits

The project began with Mathilde’s intuition that two observers could experience the same sequence of events at different resolutions. She proposed the original model of fixed histories and freely chosen hops. The mathematical exploration, writing, Lean proofs and simulations were developed with help from Astra 6.3 in Codex.

OpenAI’s [Arithmetic Tensor Geometry](https://github.com/openai/math/tree/main/preprints/Arithmetic-tensor-geometry-December-11-2026) and [Anoop Madhusudanan’s relay experiment](https://github.com/amazedsaint/atg-special-relativity) inspired the question about relativity. The diary calculation uses the relationships between records directly.

## Reuse

The code is available under the [BSD Zero Clause licence (0BSD)](LICENSE). The project’s original text, illustrations and numerical data are dedicated to the public domain under [CC0 1.0](CC0.txt). You can copy, adapt, redistribute and use these materials commercially without an attribution requirement. Third-party works and fonts retain their own terms.
