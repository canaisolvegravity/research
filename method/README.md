# Research method and evidence standards

The channel documents an AI-assisted inquiry into gravity, not an announcement
that gravity has been solved. A computation can be exactly correct without
establishing that its assumptions describe nature.

## Evidence labels

| Label | What it means | What it does not mean |
| --- | --- | --- |
| Established physics | Supported by the relevant established theoretical and/or empirical literature; cite the source and domain of validity. | That a new extension has been verified. |
| Mathematical result under assumptions | A derivation or exact calculation within an explicitly specified setup. | That the setup is physically realized. |
| Teaching example | A constructed illustration of a reasoning principle; assumptions and outputs are fully specified. | A research discovery, physical model, or measured effect. |
| Hypothesis | A proposed explanation or prediction, with its assumptions and potential falsifiers stated. | An established result. |
| Experimental evidence | Measurements with documented method, error/uncertainty, provenance and limitations. | A unique explanation or independent confirmation by default. |

AI-assisted drafting, coding and internal checks are not independent external
validation. A scientific claim needs appropriate sources, provenance, assumptions,
a comparison against alternatives, and stated limitations. Negative results
and counterexamples are useful and should be retained when cleared for release.

## Run the signed-switch example

From the repository root, using Python 3.9 or later (no third-party dependencies):

```sh
python examples/signed_switch.py
python -m unittest discover -s tests -v
```

Read the [demonstration code](../examples/signed_switch.py) and
[regression tests](../tests/test_signed_switch.py).

### What is constructed?

Input X, context S and output Y each take values -1 or +1. The synthetic
rule is Y = S × X. Each pair (X,S) has equal weight in the balanced case.
There are no measured data, random draws, noise, physical units or gravitational
variables.

| Context | Y if X = -1 | Y if X = +1 |
| --- | ---: | ---: |
| S = -1 | +1 | -1 |
| S = +1 | -1 | +1 |

Define D as P(Y=+1 given X=+1) minus P(Y=+1 given X=-1). The same definition
within a context gives the conditional D. Since Y is a binary sign,
D is also half the difference of conditional means of Y.

In the balanced switch, D is zero after pooling, but -1 in the negative
context and +1 in the positive context. In this specific construction the
pooled binary X and Y are independent, but they are not independent conditional
on S. The cancellation relies on equal context weights at each input.

### Controls and expected exact outputs

| Case | Pooled D | D at S=-1 | D at S=+1 | Purpose |
| --- | ---: | ---: | ---: | --- |
| Balanced switch | 0 | -1 | +1 | Demonstrate cancellation |
| Independent outcome | 0 | 0 | 0 | Negative control: no input dependence in any context |
| Irrelevant label | 0 | 0 | 0 | Negative control: replace true context with an exactly balanced unrelated label |
| Fixed sign | +1 | +1 | +1 | Positive comparison: dependence remains visible after pooling |
| Imbalanced switch (3:1 in favor of S=+1) | +1/2 | -1 | +1 | Sensitivity: unequal weights spoil cancellation |

The irrelevant-label control does not erase the true switch mechanism:
it discards knowledge of the true context. It duplicates rows so the pooled
input/output distribution is unchanged while the reported label is unrelated
to the true context. Both negative controls are constructed, not empirical
tests of a theory.

The code uses exact rational arithmetic and exhaustive enumeration; expected
values must match exactly (zero numerical tolerance). Repeated rows and integer
weights represent a discrete probability distribution, not sample counts from a
physical experiment. No random seed or p-value is appropriate here.

### Interpretation and limits

An aggregate null does not, in general, establish absence of conditional
effects. The example illustrates that logical distinction. It does not establish
hidden gravitational sectors, violations of universal coupling, emergent
gravity, a physically accessible switch, causality in observational data, or
a measurable deviation from general relativity. It offers no physical prediction.
Testing a real theory would require defining measurable quantities, a physical
mechanism, alternative predictions, and an experiment with uncertainties and
controls.

[Episode guide](../episodes/README.md) · [Correction policy](../CORRECTIONS.md) ·
[Companion home](../README.md)
