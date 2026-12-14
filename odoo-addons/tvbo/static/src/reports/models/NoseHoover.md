
**NoseHoover**

Nosé–Hoover thermostat flow: minimal three-dimensional conservative system with time-reversible chaotic dynamics arising in statistical mechanics and later rediscovered as an algebraically simple chaotic flow.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 3; parameters: 0.

**State Equations**

$$
\begin{aligned}
\dot{x} &= y \\
\dot{y} &= - x + y z \\
\dot{z} &= 1 - y^{2}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | 0 | differential (order 1) | recorded |
| $y$ | 0.1 | differential (order 1) | recorded |
| $z$ | 0 | differential (order 1) | recorded |

**References**

- Hoover, W. G. (1995). Remark on “Some Simple Chaotic Flows”. *Physical Review E*, *51*, 759–760. <https://doi.org/10.1103/PhysRevE.51.759>
