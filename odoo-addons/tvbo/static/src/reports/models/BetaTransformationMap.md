
**BetaTransformationMap**

The β-transformation (generalized Bernoulli map): x_{n+1} = (β x_n) mod 1. For β=2 it is the dyadic map with symbolic dynamics given by binary shift.

type: generic; system: discrete; autonomous: True; modes: 1; state variables: 1; parameters: 1.

**State Equations**

$$
\begin{aligned}
x &= \beta x \bmod 1
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | 0.25 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-------------------------------------------|
| $\beta$ | 2 | Expansion factor β; Lyapunov exponent ln(β). |

**References**

- Ott, E. (2002). Chaos in Dynamical Systems. Cambridge University Press. <https://doi.org/10.1017/cbo9780511803260>
