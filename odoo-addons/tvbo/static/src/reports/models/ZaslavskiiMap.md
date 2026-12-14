
**ZaslavskiiMap**

Two-dimensional dissipative map exhibiting chaotic attractors for standard parameter sets; sometimes mischaracterized as the “simplest” strange attractor.

type: generic; system: discrete; autonomous: True; modes: 1; state variables: 2; parameters: 3; derived variables: 1.

**State Equations**

$$
\begin{aligned}
x &= \left(x + \nu \left(1 + \mu y\right) + eps \mu \nu \cos{\left(2 \pi x \right)}\right) \bmod 1 \\
y &= \left(y + eps \cos{\left(2 \pi x \right)}\right) e^{- r}
\end{aligned}
$$

where

$$
\begin{aligned}
\mu &= \frac{1 - e^{- r}}{r}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | 0.1 | differential (order 1) | recorded |
| $y$ | 0.2 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-------------------|
| $eps$ | 5 | Forcing amplitude ε. |
| $\nu$ | 0.2 | Coupling strength ν. |
| $r$ | 2 | Damping parameter r. |

**References**

- Zaslavskii, G. M., Sagdeev, R. Z., Usikov, D. A., & Chernikov, A. A. (1978). The simplest case of a strange attractor. *Physics Letters A*, *69*(3), 145–147. <https://doi.org/10.1016/0375-9601(78)90195-0>
