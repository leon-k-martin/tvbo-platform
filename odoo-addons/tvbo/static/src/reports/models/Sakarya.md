
**Sakarya**

Four-wing strange attractor born via merging of bistable attractors; exhibits robust chaos and symmetry-related lobe structure transitions under parameter variation.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 3; parameters: 3.

**State Equations**

$$
\begin{aligned}
\dot{x} &= y + a x + y z \\
\dot{y} &= y z - x z \\
\dot{z} &= b - z - m x y
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | -2.8976 | differential (order 1) | recorded |
| $y$ | 3.8878 | differential (order 1) | recorded |
| $z$ | 3.0747 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:--------------------------------|
| $a$ | 1 | Linear growth coefficient a. |
| $b$ | 1 | Constant drive term b. |
| $m$ | 1 | Nonlinear coupling coefficient m. |

**References**

- Li, C. et al. (2015). A novel four-wing strange attractor born in bistability. *IEICE Electronics Express*, *12*(4). <https://doi.org/10.1587/elex.12.20141116>
