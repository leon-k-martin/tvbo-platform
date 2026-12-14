
**LorenzDiffusionless**

Diffusionless variant of Lorenz-type flow supporting a pair of linked Malasoma strange attractors with fractal basin boundaries for typical parameter values.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 3; parameters: 1.

**State Equations**

$$
\begin{aligned}
\dot{x} &= y - x \\
\dot{y} &= - x z \\
\dot{z} &= - R + x y
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | 0.1 | differential (order 1) | recorded |
| $y$ | 0.1 | differential (order 1) | recorded |
| $z$ | 0.1 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-------------------------------------------|
| $R$ | 4.7 | Constant parameter R controlling coexistence of attractors. |

**References**

- Sprott, J. C. (2014). Simplest Chaotic Flows with Involutional Symmetries. *International Journal of Bifurcation and Chaos*, *24*, 1450009. <https://doi.org/10.1142/s0218127414500096>
