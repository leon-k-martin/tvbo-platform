
**GrebogiMap**

Two-dimensional map with chaotic transients and fractal basin boundaries; converges to one of two fixed points depending on initial condition.

type: generic; system: discrete; autonomous: True; modes: 1; state variables: 2; parameters: 3.

**State Equations**

$$
\begin{aligned}
\theta &= \left(\theta + a \sin{\left(2 \theta \right)} - b \sin{\left(4 \theta \right)} - x \sin{\left(\theta \right)}\right) \bmod 2 \pi \\
x &= - J_{0} \cos{\left(\theta \right)}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $\theta$ | 0.2 | differential (order 1) | recorded |
| $x$ | 0 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-----------------------------|
| $a$ | 1.32 | Coefficient a in angle update. |
| $b$ | 0.9 | Coefficient b in angle update. |
| $J_{0}$ | 0.3 | Drive amplitude J0. |

**References**

- Grebogi, C., McDonald, S. W., Ott, E., & Yorke, J. A. (1983). Final state sensitivity: An obstruction to predictability. *Physics Letters A*, *99*(9), 373–375. <https://doi.org/10.1016/0375-9601(83)90945-3>
