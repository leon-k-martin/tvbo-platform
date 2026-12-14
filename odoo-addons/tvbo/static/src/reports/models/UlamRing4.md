
**UlamRing4**

Four unidirectionally coupled quadratic maps on a ring using the classic Ulam map f(x)=2 - x^2 as local dynamics; higher N can be constructed analogously.

type: generic; system: discrete; autonomous: True; modes: 1; state variables: 4; parameters: 1.

**State Equations**

$$
\begin{aligned}
x_{0} &= 2 - \left(eps x_{3} + x_{0} \left(1 - eps\right)\right)^{2} \\
x_{1} &= 2 - \left(eps x_{0} + x_{1} \left(1 - eps\right)\right)^{2} \\
x_{2} &= 2 - \left(eps x_{1} + x_{2} \left(1 - eps\right)\right)^{2} \\
x_{3} &= 2 - \left(eps x_{2} + x_{3} \left(1 - eps\right)\right)^{2}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x_{0}$ | 0.5403 | differential (order 1) | recorded |
| $x_{1}$ | 0.8415 | differential (order 1) | recorded |
| $x_{2}$ | -0.4161 | differential (order 1) | recorded |
| $x_{3}$ | -0.99 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:------------------------------------------|
| $eps$ | 0.6 | Unidirectional coupling ε on a 4-node ring. |

**References**

- Ulam, S. (1960). Ulam coupled map on a ring.
