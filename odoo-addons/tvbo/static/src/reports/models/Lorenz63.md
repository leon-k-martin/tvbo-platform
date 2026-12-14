
**Lorenz63**

The famous three dimensional system due to Lorenz [^Lorenz1963], shown to exhibit so-called "deterministic nonperiodic flow". It was originally invented to study a simplified form of atmospheric convection.

Currently, it is most famous for its strange attractor (occuring at the default parameters), which resembles a butterfly. For the same reason it is also associated with the term "butterfly effect" (a term which Lorenz himself disliked) even though the effect applies generally to dynamical systems. Default values are the ones used in the original paper.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 3; parameters: 3.

**State Equations**

$$
\begin{aligned}
\dot{X} &= \sigma \left(Y - X\right) \\
\dot{Y} &= - Y + X \left(\rho - Z\right) \\
\dot{Z} &= X Y - Z \beta
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags | Description |
|:--------|:------------|:---------------------|:--------|:-------------------------------------------|
| $X$ | 0 | differential (order 1) | recorded | State variable X (convective intensity component). |
| $Y$ | 10 | differential (order 1) | recorded | State variable Y (temperature difference component 1). |
| $Z$ | 0 | differential (order 1) | recorded | State variable Z (temperature difference component 2). |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-------------------------------------------|
| $\sigma$ | 10 | Prandtl number (σ) controlling rate of convection. |
| $\rho$ | 28 | Rayleigh number (ρ) scaled parameter driving convection. |
| $\beta$ | 2.6667 | Geometric factor (β = 8/3) related to aspect ratio. |

**References**

- Lorenz, E. N. (1963). Deterministic Nonperiodic Flow. *Journal of the Atmospheric Sciences*, *20*, 130–141. <https://doi.org/10.1175/1520-0469(1963)020<0130:DNF>2.0.CO;2>
