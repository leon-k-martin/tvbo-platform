
**RiddledBasins**

Time-periodically forced four-dimensional system exhibiting riddled basins of attraction: arbitrarily small neighborhoods contain points converging to distinct attractors, illustrating extreme sensitivity in basin structure.

type: generic; system: continuous; autonomous: False; modes: 1; state variables: 4; parameters: 6.

**State Equations**

$$
\begin{aligned}
\dot{x} &= vx \\
\dot{y} &= vy \\
\dot{vx} &= - y^{2} - \gamma vx + 4 x \left(1 - x^{2}\right) + f_{0} x_{0} \sin{\left(\omega t \right)} \\
\dot{vy} &= - \gamma vy - 2 y \left(x + \bar{x}\right) + f_{0} y_{0} \sin{\left(\omega t \right)}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | 0.5 | differential (order 1) | recorded |
| $y$ | 0.6 | differential (order 1) | recorded |
| $vx$ | 0 | differential (order 1) | recorded |
| $vy$ | 0 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:--------------------------------|
| $\gamma$ | 0.05 | Damping coefficient γ. |
| $\bar{x}$ | 1.9 | Shift parameter x̄. |
| $f_{0}$ | 2.3 | Forcing amplitude f₀. |
| $\omega$ | 3.5 | Forcing angular frequency ω. |
| $x_{0}$ | 1 | Forcing x-projection coefficient. |
| $y_{0}$ | 0 | Forcing y-projection coefficient. |

**References**

- Ott, E., Alexander, J. C., Kan, I., Sommerer, J. C., & Yorke, J. A. (1994). The transition to chaotic attractors with riddled basins. *Physica D: Nonlinear Phenomena*, *76*(4), 384–410. <https://doi.org/10.1016/0167-2789(94)90047-7>
