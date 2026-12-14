
**MagneticPendulum**

Damped planar magnetic pendulum over N fixed magnets forming a symmetric multistable potential. Exhibits fractal basin boundaries and sensitive dependence in final magnet attraction region selection.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 4; parameters: 5; derived variables: 2.

**State Equations**

$$
\begin{aligned}
\dot{x} &= vx \\
\dot{y} &= vy \\
\dot{vx} &= - sum_{\gamma terms x} - \alpha vx - x \omega^{2} \\
\dot{vy} &= - sum_{\gamma terms y} - \alpha vy - y \omega^{2}
\end{aligned}
$$

where

$$
\begin{aligned}
sum_{\gamma terms x} &= \gamma \left(\frac{-1 + x}{\left(d^{2} + y^{2} + \left(-1 + x\right)^{2}\right)^{\frac{3}{2}}} + \frac{\frac{1}{2} + x}{\left(d^{2} + \left(\frac{1}{2} + x\right)^{2} + \left(y + \frac{\sqrt{3}}{2}\right)^{2}\right)^{\frac{3}{2}}} + \frac{\frac{1}{2} + x}{\left(d^{2} + \left(\frac{1}{2} + x\right)^{2} + \left(y - \frac{\sqrt{3}}{2}\right)^{2}\right)^{\frac{3}{2}}}\right) \\[0.6em]
sum_{\gamma terms y} &= \gamma \left(\frac{y}{\left(d^{2} + y^{2} + \left(-1 + x\right)^{2}\right)^{\frac{3}{2}}} + \frac{y + \frac{\sqrt{3}}{2}}{\left(d^{2} + \left(\frac{1}{2} + x\right)^{2} + \left(y + \frac{\sqrt{3}}{2}\right)^{2}\right)^{\frac{3}{2}}} + \frac{y - \frac{\sqrt{3}}{2}}{\left(d^{2} + \left(\frac{1}{2} + x\right)^{2} + \left(y - \frac{\sqrt{3}}{2}\right)^{2}\right)^{\frac{3}{2}}}\right)
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | 0.7804 | differential (order 1) | recorded |
| $y$ | 0.6253 | differential (order 1) | recorded |
| $vx$ | 0 | differential (order 1) | recorded |
| $vy$ | 0 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-------------------------------------------|
| $\gamma$ | 1 | Base magnetic strength γ (if γs not explicitly varied). |
| $d$ | 0.3 | Vertical offset of pendulum from magnet plane. |
| $\alpha$ | 0.2 | Linear damping coefficient α. |
| $\omega$ | 0.5 | Natural frequency ω. |
| $N$ | 3 | Number of magnets equally spaced on unit circle. |

