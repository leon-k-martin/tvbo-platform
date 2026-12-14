
**IzhikevichBurst**

type: spiking; system: continuous; autonomous: False; modes: 1; state variables: 2; parameters: 8; derived variables: 1; events: 1.

**State Equations**

$$
\begin{aligned}
\dot{v} &= 140 + I_{ext} - U + 5 v + 0.04 v^{2} \\
\dot{U} &= a \left(- U + b v\right)
\end{aligned}
$$

where

$$
\begin{aligned}
I_{ext} &= \begin{cases} I_{amp} & \text{for}\: pulse_{delay} \leq t \wedge t < pulse_{delay} + pulse_{duration} \\0 & \text{otherwise} \end{cases}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $v$ | -70 | differential (order 1) | recorded |
| $U$ | -14 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Unit |
|:------------|--------:|:--------|
| $a$ | 0.02 |  |
| $b$ | 0.2 |  |
| $c$ | -50 |  |
| $d$ | 2 |  |
| $thresh$ | 30 |  |
| $I_{amp}$ | 15 |  |
| $pulse_{delay}$ | 22 | $\mathrm{ms}$ |
| $pulse_{duration}$ | 2000 | $\mathrm{ms}$ |

**Events**

- *spike*: when $v > thresh$, $v \leftarrow c,\; U \leftarrow U + d$

