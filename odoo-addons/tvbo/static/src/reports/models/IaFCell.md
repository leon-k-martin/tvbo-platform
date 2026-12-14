
**IaFCell**

type: spiking; system: continuous; autonomous: False; modes: 1; state variables: 1; parameters: 4; derived variables: 1; events: 1.

**State Equations**

$$
\begin{aligned}
\dot{v} &= I_{ext} + \frac{leakReversal - v}{\tau}
\end{aligned}
$$

where

$$
\begin{aligned}
I_{ext} &= \begin{cases} 0.3 & \text{for}\: t \geq 0.1 \wedge t < 0.2 \\0 & \text{otherwise} \end{cases}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $v$ | -60 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:-----------|--------:|:-----------------------------|
| $\tau$ | 20 | C/gL = 1nF/50nS = 0.02s = 20ms |
| $leakReversal$ | -60 | mV |
| $thresh$ | -55 | mV |
| $reset$ | -62 | mV |

**Events**

- *spike*: when $v > thresh$, $v \leftarrow reset$

