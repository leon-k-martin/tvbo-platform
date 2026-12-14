
**Shinriki**

Shinriki oscillator (stiff chaotic electronic circuit) with exponential nonlinearity. All parameters except R1 fixed to canonical literature values.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 3; parameters: 1; derived variables: 1.

**State Equations**

$$
\begin{aligned}
\dot{v}_{1} &= - 100 Vnl + 6.89655172413793 v_{2} - 6.89655172413793 v_{1} + 100 v_{1} \left(0.144927536231884 - \frac{1}{R_{1}}\right) \\[0.6em]
\dot{v}_{2} &= - 10 v_{3} + 10 Vnl + 0.689655172413793 v_{1} - 0.689655172413793 v_{2} \\[0.6em]
\dot{v}_{3} &= 3.125 v_{2} - 0.3125 v_{3}
\end{aligned}
$$

where

$$
\begin{aligned}
Vnl &= 2.295 \cdot 10^{-5} e^{3.0038 v_{1} - 3.0038 v_{2}} - 2.295 \cdot 10^{-5} e^{3.0038 v_{2} - 3.0038 v_{1}}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $v_{1}$ | -2 | differential (order 1) | recorded |
| $v_{2}$ | 0 | differential (order 1) | recorded |
| $v_{3}$ | 0.2 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-------------------------------------------|
| $R_{1}$ | 22 | Variable resistor R1 controlling nonlinearity. |

