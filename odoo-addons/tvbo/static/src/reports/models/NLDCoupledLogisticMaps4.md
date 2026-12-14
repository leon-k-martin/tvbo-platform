
**NLDCoupledLogisticMaps4**

Four-dimensional unrolled version of the nonlinear diffusion-like coupled logistic maps with all-to-all coupling. General D requires symbolic indexing not supported by the current parser, hence D=4 explicit form.

type: generic; system: discrete; autonomous: True; modes: 1; state variables: 4; parameters: 2.

**State Equations**

$$
\begin{aligned}
x_{0} &= lam - x_{0}^{2} + k \left(x_{1}^{2} + x_{2}^{2} + x_{3}^{2} - 3 x_{0}^{2}\right) \\
x_{1} &= lam - x_{1}^{2} + k \left(x_{0}^{2} + x_{2}^{2} + x_{3}^{2} - 3 x_{1}^{2}\right) \\
x_{2} &= lam - x_{2}^{2} + k \left(x_{0}^{2} + x_{1}^{2} + x_{3}^{2} - 3 x_{2}^{2}\right) \\
x_{3} &= lam - x_{3}^{2} + k \left(x_{0}^{2} + x_{1}^{2} + x_{2}^{2} - 3 x_{3}^{2}\right)
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x_{0}$ | 0 | differential (order 1) | recorded |
| $x_{1}$ | 0.3333 | differential (order 1) | recorded |
| $x_{2}$ | 0.6667 | differential (order 1) | recorded |
| $x_{3}$ | 1 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-------------------------------|
| $lam$ | 1.2 | Local quadratic map parameter λ. |
| $k$ | 0.08 | All-to-all coupling strength k. |

**References**

- Citation key 'Custom' not found.
