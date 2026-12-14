
**StuartLandauOscillator**

Normal form of supercritical Hopf bifurcation in Cartesian coordinates; radius dynamics decouple giving stable limit cycle of radius sqrt(mu) for mu > 0.

type: phase_oscillator; system: continuous; autonomous: True; modes: 1; state variables: 2; parameters: 3.

**State Equations**

$$
\begin{aligned}
\dot{x} &= x \left(\mu - x^{2} - y^{2}\right) - \omega y - b y \left(x^{2} + y^{2}\right) \\
\dot{y} &= \omega x + y \left(\mu - x^{2} - y^{2}\right) + b x \left(x^{2} + y^{2}\right)
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | 1 | differential (order 1) | recorded |
| $y$ | 0 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:---------------------------------------|
| $\mu$ | 1 | Linear growth (bifurcation) parameter μ. |
| $\omega$ | 1 | Base angular frequency ω. |
| $b$ | 1 | Nonlinear frequency shift coefficient b. |

**References**

- Landau, L. D. (1944). On the problem of turbulence. *Doklady Akademii Nauk SSSR*, *44*(8), 339–349.
