
**VanDerPolForced**

The forced van der Pol oscillator features nonlinear (amplitude dependent) damping and sinusoidal forcing. The unforced system has a unique attracting relaxation cycle; with forcing it displays entrainment, quasi-periodicity or chaos depending on parameters.

type: generic; system: continuous; autonomous: False; modes: 1; state variables: 2; parameters: 3.

**State Equations**

$$
\begin{aligned}
\dot{x} &= y \\[0.6em]
\dot{y} &= - x + F \sin{\left(\frac{2 \pi t}{T} \right)} + \mu y \left(1 - x^{2}\right)
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags | Description |
|:--------|:------------|:---------------------|:--------|:-----------------|
| $x$ | 0.5 | differential (order 1) | recorded | Position variable. |
| $y$ | 0 | differential (order 1) | recorded | Velocity variable. |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-----------------------------|
| $\mu$ | 1.5 | Nonlinear damping parameter μ. |
| $F$ | 1.2 | Forcing amplitude F. |
| $T$ | 10 | Forcing period T. |

**References**

- van der Pol, B. (1926). On relaxation-oscillations. *The London, Edinburgh, and Dublin Philosophical Magazine and Journal of Science*, *2*(11), 978–992. <https://doi.org/10.1080/14786442608564127>
