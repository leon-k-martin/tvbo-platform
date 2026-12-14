
**MorrisLecar**

Two-variable conductance-based neuron model capturing excitability via fast calcium and slower potassium dynamics; a simplification of Hodgkin-Huxley retaining rich bifurcation structure.

type: spiking; system: continuous; autonomous: True; modes: 1; state variables: 2; parameters: 12; derived variables: 2.

**State Equations**

$$
\begin{aligned}
\dot{V} &= I - gL \left(V - VL\right) - M gCa \left(V - VCa\right) - N gK \left(V - VK\right) \\[0.6em]
\dot{N} &= \frac{G - N}{\tau}
\end{aligned}
$$

where

$$
\begin{aligned}
G &= 0.5 + 0.5 \tanh{\left(\frac{V - V_{3}}{V_{4}} \right)} \\[0.6em]
M &= 0.5 + 0.5 \tanh{\left(\frac{V - V_{1}}{V_{2}} \right)}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $V$ | 0.1 | differential (order 1) | recorded |
| $N$ | 0.1 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:----------------------------|
| $I$ | 0.15 | Applied current I. |
| $V_{3}$ | 0.1 | Half-activation parameter V3. |
| $V_{1}$ | 0 | Half-activation parameter V1. |
| $V_{2}$ | 0.15 | Slope factor V2. |
| $V_{4}$ | 0.1 | Slope factor V4. |
| $VCa$ | 1 | Calcium reversal potential. |
| $VL$ | -0.5 | Leak reversal potential. |
| $VK$ | -0.7 | Potassium reversal potential. |
| $gCa$ | 1.2 | Calcium conductance. |
| $gK$ | 2 | Potassium conductance. |
| $gL$ | 0.5 | Leak conductance. |
| $\tau$ | 3 | Recovery time constant τ. |

**References**

- Morris, C., & Lecar, H. (1981). Voltage oscillations in the barnacle giant muscle fiber. *Biophysical Journal*. <https://doi.org/10.1016/s0006-3495(81)84782-0>
