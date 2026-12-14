
**AdaptiveExponentialIF**

type: spiking; system: continuous; autonomous: True; modes: 1; state variables: 2; parameters: 11; events: 1.

**State Equations**

$$
\begin{aligned}
\dot{v} &= \frac{I_{ext} - w - gL \left(v - EL\right) + delT gL e^{\frac{v - VT}{delT}}}{C} \\[0.6em]
\dot{w} &= \frac{- w + a \left(v - EL\right)}{tauw}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $v$ | -70.6 | differential (order 1) | recorded |
| $w$ | 0 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value |
|:--------|--------:|
| $C$ | 281 |
| $gL$ | 30 |
| $EL$ | -70.6 |
| $VT$ | -50.4 |
| $thresh$ | -40.4 |
| $reset$ | -48.5 |
| $delT$ | 2 |
| $tauw$ | 40 |
| $a$ | 4 |
| $b$ | 0.08 |
| $I_{ext}$ | 0.8 |

**Events**

- *spike*: when $v > thresh$, $v \leftarrow reset,\; w \leftarrow b + w$

