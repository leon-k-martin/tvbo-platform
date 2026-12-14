
**TowelMap**

Folded-towel hyperchaotic map with two positive Lyapunov exponents, introduced by Rössler. Named for the towel-like appearance of its attractor projections.

type: generic; system: discrete; autonomous: True; modes: 1; state variables: 3; parameters: 1.

**State Equations**

$$
\begin{aligned}
x &= - \left(1 - 2 z\right) \left(0.0175 + 0.05 y\right) + 3.8 x \left(1 - x\right) \\
y &= \left(1 - 1.9 x\right) \left(-0.1 + 0.1 \left(1 - 2 z\right) \left(0.35 + y\right)\right) \\
z &= b y + 3.78 z \left(1 - z\right)
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | 0.085 | differential (order 1) | recorded |
| $y$ | -0.121 | differential (order 1) | recorded |
| $z$ | 0.075 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:----------------------------------|
| $b$ | 0.2 | Coupling coefficient b in z-update. |

**References**

- R{\"o}ssler, O. E. (1979). An equation for hyperchaos. *Physics Letters A*, *71*(2–3), 155–157. <https://doi.org/10.1016/0375-9601(79)90150-6>
