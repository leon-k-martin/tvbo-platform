
**ForcedPendulum**

Driven damped pendulum showing classic routes to chaos (period doubling and intermittency) and rich phase locking structure in parameter space.

type: generic; system: continuous; autonomous: False; modes: 1; state variables: 2; parameters: 3.

**State Equations**

$$
\begin{aligned}
\dot{x} &= v \\
\dot{v} &= - \sin{\left(x \right)} + f \cos{\left(\omega t \right)} - d v
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | 0.1 | differential (order 1) | recorded |
| $v$ | 0.25 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:----------------------------|
| $\omega$ | 2.2 | Driving angular frequency ω. |
| $f$ | 27 | Driving amplitude f. |
| $d$ | 0.2 | Linear damping coefficient d. |

