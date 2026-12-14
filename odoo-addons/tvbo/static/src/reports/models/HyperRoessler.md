
**HyperRoessler**

Four-dimensional hyperchaotic extension of the Rössler system introducing an additional variable that yields a second positive Lyapunov exponent over wide parameter ranges while preserving the spiral-type attractor structure.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 4; parameters: 4.

**State Equations**

$$
\begin{aligned}
\dot{x} &= - y - z \\
\dot{y} &= w + x + a y \\
\dot{z} &= b + z \left(x - c\right) \\
\dot{w} &= w y - d z
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | -1 | differential (order 1) | recorded |
| $y$ | 0 | differential (order 1) | recorded |
| $z$ | 0.5 | differential (order 1) | recorded |
| $w$ | 0.1 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-----------------------------------------|
| $a$ | 0.25 | Parameter a. |
| $b$ | 3 | Parameter b. |
| $c$ | 0.5 | Parameter c. |
| $d$ | 0.05 | Parameter d for fourth dimension coupling. |

**References**

- Stankevich, N. V. (2012). Hyperchaotic dynamics in a Rössler-like system.
