
**Izhikevich2007**

Izhikevich 2007 model

type: spiking; system: continuous; autonomous: True; modes: 1; state variables: 2; parameters: 9; events: 1.

**State Equations**

$$
\begin{aligned}
\dot{v} &= \frac{- u + k \left(v - vr\right) \left(v - vt\right)}{C} \\[0.6em]
\dot{u} &= a \left(- u + b \left(v - vr\right)\right)
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $v$ | -60 | differential (order 1) | recorded |
| $u$ | 0 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:---------------------------|
| $C$ | 100 | Capacitance (pF) |
| $k$ | 0.7 | nS/mV |
| $vr$ | -60 | Resting potential (mV) |
| $vt$ | -40 | Instantaneous threshold (mV) |
| $vpeak$ | 35 | Spike cutoff (mV) |
| $a$ | 0.03 | Recovery rate (1/ms) |
| $b$ | -2 | Recovery sensitivity (nS) |
| $c$ | -50 | Reset potential (mV) |
| $d$ | 100 | Recovery reset (pA) |

**Events**

- *spike*: when $v > vpeak$, $v \leftarrow c,\; u \leftarrow d + u$

