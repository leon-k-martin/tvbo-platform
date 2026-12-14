
**IntegrateAndFire**

type: spiking; system: continuous; autonomous: True; modes: 1; state variables: 1; parameters: 4; events: 1.

**State Equations**

$$
\begin{aligned}
\dot{v} &= \frac{leakReversal - v}{\tau}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $v$ | -50 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value |
|:-----------|--------:|
| $leakReversal$ | -50 |
| $\tau$ | 30 |
| $thresh$ | -55 |
| $reset$ | -70 |

**Events**

- *spike*: when $v > thresh$, $v \leftarrow reset$

