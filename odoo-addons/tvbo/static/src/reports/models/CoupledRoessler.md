
**CoupledRoessler**

Pair of diffusively coupled Rössler oscillators used to study phase and generalized synchronization, lag synchronization and coupling asymmetry effects.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 6; parameters: 7.

**State Equations**

$$
\begin{aligned}
\dot{x}_{1} &= - z_{1} - \omega_{1} y_{1} \\
\dot{y}_{1} &= a y_{1} + k_{1} \left(y_{2} - y_{1}\right) + \omega_{1} x_{1} \\
\dot{z}_{1} &= b + z_{1} \left(x_{1} - c\right) \\
\dot{x}_{2} &= - z_{2} - \omega_{2} y_{2} \\
\dot{y}_{2} &= a y_{2} + k_{2} \left(y_{1} - y_{2}\right) + \omega_{2} x_{2} \\
\dot{z}_{2} &= b + z_{2} \left(x_{2} - c\right)
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x_{1}$ | 1 | differential (order 1) | recorded |
| $y_{1}$ | -2 | differential (order 1) | recorded |
| $z_{1}$ | 0 | differential (order 1) | recorded |
| $x_{2}$ | 0.11 | differential (order 1) | recorded |
| $y_{2}$ | 0.2 | differential (order 1) | recorded |
| $z_{2}$ | 0.1 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-----------------------------------------|
| $\omega_{1}$ | 0.18 | Frequency scaling of first oscillator. |
| $\omega_{2}$ | 0.22 | Frequency scaling of second oscillator. |
| $a$ | 0.2 | Linear term coefficient a. |
| $b$ | 0.2 | Drive parameter b. |
| $c$ | 5.7 | Folding parameter c. |
| $k_{1}$ | 0.115 | Diffusive coupling from oscillator 2 to 1. |
| $k_{2}$ | 0 | Diffusive coupling from oscillator 1 to 2. |

