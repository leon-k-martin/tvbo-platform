
**GuckenheimerHolmes**

Symmetric three-dimensional normal form near a triple zero eigenvalue illustrating mode interactions, heteroclinic cycles, and the onset of complicated dynamics in equivariant bifurcation problems. Tunable linear and quadratic interaction terms produce transitions between steady states, periodic orbits, and chaotic transients.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 3; parameters: 6.

**State Equations**

$$
\begin{aligned}
\dot{x} &= a x + x \left(y^{2} + z^{2}\right) + d y z \\
\dot{y} &= b y + y \left(x^{2} + z^{2}\right) + e x z \\
\dot{z} &= c z + z \left(x^{2} + y^{2}\right) + f x y
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | 0.1 | differential (order 1) | recorded |
| $y$ | 0 | differential (order 1) | recorded |
| $z$ | 0 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-------------------------------------------|
| $a$ | 0.5 | Linear growth/damping parameter in x-equation. |
| $b$ | 0.5 | Linear growth/damping parameter in y-equation. |
| $c$ | 0.5 | Linear growth/damping parameter in z-equation. |
| $d$ | 1 | Nonlinear coupling parameter for x. |
| $e$ | 1 | Nonlinear coupling parameter for y. |
| $f$ | 1 | Nonlinear coupling parameter for z. |

**References**

- Guckenheimer, J., & Holmes, P. (1983). Nonlinear Oscillations, Dynamical Systems, and Bifurcations of Vector Fields. Springer. <https://doi.org/10.1007/978-1-4612-1140-2>
