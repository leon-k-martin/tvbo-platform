
**SprottDissipativeConservative**

Mixed dissipative/conservative three-dimensional system where initial condition choice yields either quasi-periodic torus motion or chaotic attractor behavior.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 3; parameters: 3.

**State Equations**

$$
\begin{aligned}
\dot{x} &= y + x z + a x y \\
\dot{y} &= 1 - 2 x^{2} + b y z \\
\dot{z} &= - x^{2} - y^{2} + c x
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | 1 | differential (order 1) | recorded |
| $y$ | 0 | differential (order 1) | recorded |
| $z$ | 0 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:---------------------------------------|
| $a$ | 2 | Nonlinear mixed term coefficient a. |
| $b$ | 1 | yz coupling coefficient b. |
| $c$ | 1 | Linear term coefficient c in z equation. |

**References**

- Sprott, J. C. (2014). Physics Letters A. *Physics Letters A*, *378*.
