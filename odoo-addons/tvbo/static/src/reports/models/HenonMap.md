
**HenonMap**

The Hénon map is a two-dimensional discrete-time dynamical system exhibiting a strange attractor for the default parameters a=1.4, b=0.3. It serves as a simple model for chaotic dynamics in smooth invertible maps.

type: generic; system: discrete; autonomous: True; modes: 1; state variables: 2; parameters: 2.

**State Equations**

$$
\begin{aligned}
x &= 1 + y - a x^{2} \\
y &= b x
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | 0 | differential (order 1) | recorded |
| $y$ | 0 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:------------------------------------|
| $a$ | 1.4 | Quadratic nonlinearity coefficient a. |
| $b$ | 0.3 | Linear contraction coefficient b. |

**References**

- H{\'e}non, M. (1976). A Two-Dimensional Mapping with a Strange Attractor. *Communications in Mathematical Physics*, *50*, 69–77. <https://doi.org/10.1007/978-0-387-21830-4\\_8>
