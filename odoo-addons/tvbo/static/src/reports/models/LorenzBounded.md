
**LorenzBounded**

Lorenz system modified by smooth radial confinement factor f = 1 - (||X||^2)/r^2 producing bounded dynamics with altered basin geometry while retaining core stretching and folding mechanisms.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 3; parameters: 4; derived variables: 1.

**State Equations**

$$
\begin{aligned}
\dot{X} &= f \sigma \left(Y - X\right) \\
\dot{Y} &= f \left(- Y + X \left(\rho - Z\right)\right) \\
\dot{Z} &= f \left(X Y - Z \beta\right)
\end{aligned}
$$

where

$$
\begin{aligned}
f &= 1 - \frac{X^{2} + Y^{2} + Z^{2}}{r^{2}}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $X$ | -13.2849 | differential (order 1) | recorded |
| $Y$ | -12.4443 | differential (order 1) | recorded |
| $Z$ | 34.1882 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-------------------------------------------|
| $\beta$ | 2.667 | β parameter from original Lorenz with confinement. |
| $r$ | 64 | Radius of confining potential sphere. |
| $\rho$ | 28 | ρ parameter as in Lorenz. |
| $\sigma$ | 10 | σ parameter as in Lorenz. |

**References**

- Sprott, J. C., & Xiong, A. (2015). Classifying and quantifying basins of attraction. *Chaos: An Interdisciplinary Journal of Nonlinear Science*, *25*(8), 083101. <https://doi.org/10.1063/1.4927643>
