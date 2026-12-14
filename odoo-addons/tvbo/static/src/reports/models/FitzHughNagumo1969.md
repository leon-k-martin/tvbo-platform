
**FitzHughNagumo1969**

type: spiking; system: continuous; autonomous: True; modes: 1; state variables: 2; parameters: 4.

**State Equations**

$$
\begin{aligned}
\dot{V} &= I + V - W - \frac{V^{3}}{3} \\[0.6em]
\dot{W} &= \phi \left(V + a - W b\right)
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $V$ | 0 | differential (order 1) | recorded |
| $W$ | 0 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value |
|:--------|--------:|
| $a$ | 0.7 |
| $b$ | 0.08 |
| $I$ | 1 |
| $\phi$ | 0.08 |

