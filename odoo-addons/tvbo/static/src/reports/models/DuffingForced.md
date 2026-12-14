
**DuffingForced**

Forced Duffing oscillator with linear damping and periodic forcing. Exhibits rich nonlinear dynamics including bifurcations, quasiperiodicity, and chaos depending on forcing amplitude and frequency.

type: generic; system: continuous; autonomous: False; modes: 1; state variables: 2; parameters: 4.

**State Equations**

$$
\begin{aligned}
\dot{x} &= v \\
\dot{v} &= - x^{3} + f \cos{\left(\omega t \right)} - \beta x - d v
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags | Description |
|:--------|:------------|:---------------------|:--------|:-------------------|
| $x$ | 0.1 | differential (order 1) | recorded | Position coordinate. |
| $v$ | 0.25 | differential (order 1) | recorded | Velocity coordinate. |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:----------------------------|
| $\omega$ | 2.2 | Forcing angular frequency ω. |
| $f$ | 27 | Forcing amplitude f. |
| $d$ | 0.2 | Linear damping coefficient d. |
| $\beta$ | 1 | Linear stiffness parameter β. |

**References**

- Duffing, G. (1918). Erzwungene Schwingungen bei veränderlicher Eigenfrequenz und ihre technische Bedeutung. Vieweg+Teubner.
