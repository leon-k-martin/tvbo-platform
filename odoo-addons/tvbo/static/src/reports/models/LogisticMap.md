
**LogisticMap**

One-dimensional logistic map x_{n+1} = r x_n (1 - x_n), archetypal model for routes to chaos via period-doubling. Default r=4.0 yields fully developed chaos.

type: generic; system: discrete; autonomous: True; modes: 1; state variables: 1; parameters: 1.

**State Equations**

$$
\begin{aligned}
x &= r x \left(1 - x\right)
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | 0.4 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:----------------------|
| $r$ | 4 | Logistic growth rate r. |

**References**

- Feigenbaum, M. J. (1978). Quantitative Universality for a Class of Nonlinear Transformations. *Journal of Statistical Physics*, *19*, 25–52. <https://doi.org/10.1007/bf01020332>
- May, R. M. (1976). Simple mathematical models with very complicated dynamics. *Nature*, *261*, 459–467. <https://doi.org/10.1201/9780203734636-5>
