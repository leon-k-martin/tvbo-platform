
**PomeauMannevilleMap**

Intermittent map with laminar phases and chaotic bursts; here given in the symmetric piecewise form commonly used in the literature.

type: generic; system: discrete; autonomous: True; modes: 1; state variables: 1; parameters: 1.

**State Equations**

$$
\begin{aligned}
x &= \begin{cases} - 4 x + 3 & \text{for}\: x > 0.5 \\- 4 x - 3 & \text{for}\: x < -0.5 \\x \left(1 + \operatorname{abs}^{z - 1}{\left(2 x \right)}\right) & \text{for}\: \operatorname{abs}{\left(x \right)} \leq 0.5 \\0 & \text{otherwise} \end{cases}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | 0.2 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:------------------------|
| $z$ | 2.5 | Intermittency exponent z. |

**References**

- Manneville, P., & Pomeau, Y. (1980). Intermittency and the Lorenz Model. *Communications in Mathematical Physics*, *74*.
- Meyer, R. et al. (2019). Long-range correlations in intermittent maps. *New Journal of Physics*, *20*.
