
**Izhikevich2007Cell**

type: spiking; system: continuous; autonomous: False; modes: 1; state variables: 2; parameters: 9; derived variables: 1; events: 1.

**State Equations**

$$
\begin{aligned}
\dot{v} &= \frac{I_{ext} - u + k \left(v - vr\right) \left(v - vt\right)}{C} \\[0.6em]
\dot{u} &= a \left(- u + b \left(v - vr\right)\right)
\end{aligned}
$$

where

$$
\begin{aligned}
I_{ext} &= \begin{cases} 1000 & \text{for}\: t \geq 0.05 \wedge t < 0.25 \\0 & \text{otherwise} \end{cases}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $v$ | -60 | differential (order 1) | recorded |
| $u$ | 0 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:------------------------|
| $C$ | 100 | Capacitance (pF) |
| $k$ | 0.7 | nS/mV |
| $vr$ | -60 | Resting potential (mV) |
| $vt$ | -40 | Threshold potential (mV) |
| $vpeak$ | 35 | Peak voltage (mV) |
| $a$ | 0.03 | Recovery rate (1/ms) |
| $b$ | -2 | Recovery sensitivity (nS) |
| $c$ | -50 | Reset voltage (mV) |
| $d$ | 100 | Recovery increment (pA) |

**Events**

- *spike*: when $v > vpeak$, $v \leftarrow c,\; u \leftarrow d + u$

