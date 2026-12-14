
**ThomasCyclical**

Thomas' cyclically symmetric attractor: a smooth three-dimensional system with rotational symmetry across cyclic permutations (x,y,z). Reduces to the labyrinth system when b = 0. Displays a strange attractor with intertwined scroll-like lobes.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 3; parameters: 1.

**State Equations**

$$
\begin{aligned}
\dot{x} &= - b x + \sin{\left(y \right)} \\
\dot{y} &= - b y + \sin{\left(z \right)} \\
\dot{z} &= - b z + \sin{\left(x \right)}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | 1 | differential (order 1) | recorded |
| $y$ | 0 | differential (order 1) | recorded |
| $z$ | 0 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:--------------------------|
| $b$ | 0.2 | Linear damping parameter b. |

**References**

- Thomas, R. (1999). Deterministic chaos seen in terms of feedback circuits: Analysis, synthesis, \\& biological applications. *International Journal of Bifurcation and Chaos*, *9*(10), 1889–1905. <https://doi.org/10.1142/s0218127499001383>
