
**TentMap**

Piecewise-linear tent map on [0,1]. At μ=2 it is conjugate to the logistic map with r=4.

type: generic; system: discrete; autonomous: True; modes: 1; state variables: 1; parameters: 1.

**State Equations**

$$
\begin{aligned}
x &= \begin{cases} \mu x & \text{for}\: x < 0.5 \\\mu \left(1 - x\right) & \text{otherwise} \end{cases}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | 0.25 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-------------------------|
| $\mu$ | 2 | Slope parameter μ ∈ [0,2]. |

**References**

- Ott, E. (2002). Chaos in Dynamical Systems. Cambridge University Press. <https://doi.org/10.1017/cbo9780511803260>
