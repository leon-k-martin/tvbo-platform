
**Lorenz84**

Low-order atmospheric circulation model exhibiting multistability and fractal basin boundaries with coexisting attractors under standard parameter set.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 3; parameters: 4.

**State Equations**

$$
\begin{aligned}
\dot{x} &= - y^{2} - z^{2} + F a - a x \\
\dot{y} &= G - y + x y - b x z \\
\dot{z} &= - z + x z + b x y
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
|:--------|--------:|:--------------------------|
| $F$ | 6.846 | Baroclinic forcing F. |
| $G$ | 1.287 | Annual cycle modulation G. |
| $a$ | 0.25 | Linear damping parameter a. |
| $b$ | 4 | Coupling parameter b. |

**References**

- Freire, J. G. et al. (2008). Multistability, phase diagrams, and intransitivity in the Lorenz-84 low-order atmospheric circulation model. *Chaos*, *18*, 033121. <https://doi.org/10.1063/1.2953589>
