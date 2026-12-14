
**Antidots**

Hamiltonian antidot lattice (periodic Sinai-like billiard) with smooth circular repulsive potentials and perpendicular magnetic field. Models guiding center dynamics and magnetotransport phenomena in mesoscopic systems. Smooth radial repulsion implemented as a quartic polynomial potential inside radius (d0/2 + c) matching the original implementation (Datseris 2019); outside region force is zero.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 4; parameters: 3; derived variables: 5.

**State Equations**

$$
\begin{aligned}
\dot{x} &= vx \\
\dot{y} &= vy \\
\dot{vx} &= - Ux + 2 B vy \sqrt{2} \\
\dot{vy} &= - Uy - 2 B vx \sqrt{2}
\end{aligned}
$$

where

$$
\begin{aligned}
xt &= -0.5 + \left(x \bmod 1\right) \\[0.6em]
yt &= -0.5 + \left(y \bmod 1\right) \\[0.6em]
\rho &= \sqrt{xt^{2} + yt^{2}} \\[0.6em]
Ux &= \begin{cases} \frac{- 4 \left(0.5 d_{0} + c - \rho\right)^{3} xt}{c^{4} \left(\rho + 1.0 \cdot 10^{-12}\right)} & \text{for}\: \rho < 0.5 d_{0} + c \\0 & \text{otherwise} \end{cases} \\[0.6em]
Uy &= \begin{cases} \frac{- 4 \left(0.5 d_{0} + c - \rho\right)^{3} yt}{c^{4} \left(\rho + 1.0 \cdot 10^{-12}\right)} & \text{for}\: \rho < 0.5 d_{0} + c \\0 & \text{otherwise} \end{cases}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | 0.5 | differential (order 1) | recorded |
| $y$ | 0.5 | differential (order 1) | recorded |
| $vx$ | 0.25 | differential (order 1) | recorded |
| $vy$ | 0.25 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:------------------------------------|
| $d_{0}$ | 0.5 | Effective antidot diameter. |
| $c$ | 0.2 | Smoothing factor c. |
| $B$ | 1 | Magnetic field strength (normalized). |

**References**

- Datseris, G. et al. (2019). Abrupt Phase-Space Contraction in a Magnetotransport System. *New Journal of Physics*, *21*(5), 053036. <https://doi.org/10.1088/1367-2630/ab19cc>
