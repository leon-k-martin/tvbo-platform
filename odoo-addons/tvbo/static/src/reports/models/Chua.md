
**Chua**

This is a 3D continuous system that exhibits chaos.

Chua designed an electronic circuit with the expressed goal of exhibiting chaotic motion, and this system is obtained by rescaling the circuit units to simplify the form of the equation. [^Chua1992]

The parameters are a, b, m0, and m1. Setting a = 15.6, m0 = -8/7 and m1 = -5/7, and varying the parameter b from b = 25 to b = 51, one observes a classic period-doubling bifurcation route to chaos. [^Chua2007]

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 3; parameters: 4; derived variables: 1.

**State Equations**

$$
\begin{aligned}
\dot{x} &= a \left(y - h_{x} - x\right) \\
\dot{y} &= x + z - y \\
\dot{z} &= - b y
\end{aligned}
$$

where

$$
\begin{aligned}
h_{x} &= m_{1} x + \left(- \operatorname{abs}{\left(-1 + x \right)} + \operatorname{abs}{\left(1 + x \right)}\right) \left(0.5 m_{0} - 0.5 m_{1}\right)
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags | Description |
|:--------|:------------|:---------------------|:--------|:-------------------------------------------|
| $x$ | 0.7 | differential (order 1) | recorded | First state variable (capacitor voltage x). |
| $y$ | 0 | differential (order 1) | recorded | Second state variable (capacitor voltage y). |
| $z$ | 0 | differential (order 1) | recorded | Third state variable (inductor current proxy). |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-------------------------------------------|
| $a$ | 15.6 | Parameter a scaling the active conductance term. |
| $b$ | 25.58 | Parameter b scaling the third state equation term. |
| $m_{0}$ | -1.1429 | Inner slope of Chua's piecewise-linear element. |
| $m_{1}$ | -0.7143 | Outer slope of Chua's piecewise-linear element. |

**References**

- Chua, L. O. (1992). The Genesis of Chua's Circuit. *Archiv für Elektronik und Übertragungstechnik*, *46*, 250–257.
