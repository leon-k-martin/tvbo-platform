
**HH_Tissue_Q10**

type: spiking; system: continuous; autonomous: False; modes: 1; state variables: 4; parameters: 11; derived variables: 8.

**State Equations**

$$
\begin{aligned}
\dot{v} &= \frac{1000 I_{ext} - g_{L} \left(v - E_{L}\right) - g_{K} n^{4} \left(v - E_{K}\right) - g_{Na} h m^{3} \left(v - E_{Na}\right)}{C} \\[0.6em]
\dot{m} &= Q_{10} \left(\alpha_{m} \left(1 - m\right) - \beta_{m} m\right) \\[0.6em]
\dot{h} &= Q_{10} \left(\alpha_{h} \left(1 - h\right) - \beta_{h} h\right) \\[0.6em]
\dot{n} &= Q_{10} \left(\alpha_{n} \left(1 - n\right) - \beta_{n} n\right)
\end{aligned}
$$

where

$$
\begin{aligned}
I_{ext} &= I_{amp} \\[0.6em]
Q_{10} &= \begin{cases} Q_{10 early} & \text{for}\: switch_{time} > t \\Q_{10 late} & \text{otherwise} \end{cases} \\[0.6em]
\alpha_{h} &= 0.00271419454822054 e^{- 0.05 v} \\[0.6em]
\alpha_{m} &= \begin{cases} 1 & \text{for}\: v = -40 \\\frac{4 + 0.1 v}{1 - 0.0183156388887342 e^{- 0.1 v}} & \text{otherwise} \end{cases} \\[0.6em]
\alpha_{n} &= \begin{cases} 0.1 & \text{for}\: v = -55 \\\frac{0.55 + 0.01 v}{1 - 0.00408677143846407 e^{- 0.1 v}} & \text{otherwise} \end{cases} \\[0.6em]
\beta_{h} &= \frac{1}{1 + 0.0301973834223185 e^{- 0.1 v}} \\[0.6em]
\beta_{m} &= 0.108087223804836 e^{- 0.0555555555555556 v} \\[0.6em]
\beta_{n} &= 0.055468413760135 e^{- 0.0125 v}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $v$ | -65 | differential (order 1) | recorded |
| $m$ | 0.0529 | differential (order 1) | recorded |
| $h$ | 0.5961 | differential (order 1) | recorded |
| $n$ | 0.3177 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Unit | Description |
|:---------|--------:|:--------|:--------------------------|
| $C$ | 10 |  |  |
| $g_{Na}$ | 1200 |  |  |
| $g_{K}$ | 360 |  |  |
| $g_{L}$ | 3 |  |  |
| $E_{Na}$ | 50 |  |  |
| $E_{K}$ | -77 |  |  |
| $E_{L}$ | -54.3 |  |  |
| $I_{amp}$ | 0.08 |  |  |
| $Q_{10 early}$ | 0.3333 |  | Q10 at 22C: 3^(-1) |
| $Q_{10 late}$ | 0.1724 |  | Q10 at 16C: 3^(-1.6) |
| $switch_{time}$ | 500 | $\mathrm{ms}$ | Temperature switch at 500ms |

