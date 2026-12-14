
**Roessler**

This three-dimensional continuous system is due to Rössler [^Roessler1976]. It is a system that by design behaves similarly to the Lorenz system and displays a strange attractor. However, it is easier to analyze qualitatively, as for example the attractor is composed of a single manifold. Default values are the same as the original paper.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 3; parameters: 3.

**State Equations**

$$
\begin{aligned}
\dot{x} &= - y - z \\
\dot{y} &= x + a y \\
\dot{z} &= b + z \left(x - c\right)
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags | Description |
|:--------|:------------|:---------------------|:--------|:-------------------------------------------|
| $x$ | 1 | differential (order 1) | recorded | First state variable of the Rössler system. |
| $y$ | -2 | differential (order 1) | recorded | Second state variable. |
| $z$ | 0.1 | differential (order 1) | recorded | Third state variable producing spiral funnel. |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:------------------------------------------|
| $a$ | 0.2 | Linear dissipation parameter in y equation. |
| $b$ | 0.2 | Constant drive term in z equation. |
| $c$ | 5.7 | Z-scaling parameter setting folding scale. |

**References**

- Roessler, O. E. (1976). An Equation for Continuous Chaos. *Physics Letters A*, *57*(5), 397–398. <https://doi.org/10.1016/0375-9601(76)90101-8>
