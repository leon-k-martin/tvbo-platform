
**Spring**

A mass $m$ on a spring with stiffness $k$ — a simple linear dynamical system. Two state variables $(x, v)$, two parameters $(k, m)$, perpetual oscillation at $\omega = \sqrt{k/m}$.


system: continuous; autonomous: True; modes: 1; state variables: 2; parameters: 2; derived parameters: 1.

**State Equations**

$$
\begin{aligned}
\dot{x} &= v \\
\dot{v} &= - x \omega^{2}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Unit | Equation | Flags | Description |
|:--------|:------------|:--------|:---------------------|:--------|:----------------------------|
| $x$ | 2 | $\mathrm{m}$ | differential (order 1) | recorded | Displacement from equilibrium |
| $v$ | 0 | $\frac{\mathrm{m}}{\mathrm{s}}$ | differential (order 1) | recorded | Velocity |

**Parameters**

| Parameter | Value | Unit | Description |
|:--------|--------:|:--------|:---------------------------|
| $k$ | 0.0001 | $\frac{\mathrm{N}}{\mathrm{m}}$ | Spring stiffness constant |
| $m$ | 1 | $\mathrm{kg}$ | Mass of the oscillating body |

**Derived Parameters**

$$
\begin{aligned}
\omega &= \sqrt{\frac{k}{m}}
\end{aligned}
$$

