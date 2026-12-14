
**QuadrupoleBosonHamiltonian**

Conservative Hamiltonian system modeling quadrupole surface vibrations in a nuclear context. Adds a quartic term to Henon–Heiles-like structure producing energy-dependent chaoticity. Default initial condition is chaotic.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 4; parameters: 3.

**State Equations**

$$
\begin{aligned}
\dot{q}_{0} &= A p_{0} \\[0.6em]
\dot{p}_{0} &= - A q_{0} - D q_{0} \left(q_{0}^{2} + q_{2}^{2}\right) - \frac{3 B \sqrt{2} \left(q_{2}^{2} - q_{0}^{2}\right)}{2} \\[0.6em]
\dot{q}_{2} &= A p_{2} \\[0.6em]
\dot{p}_{2} &= - q_{2} \left(A + D \left(q_{0}^{2} + q_{2}^{2}\right) + 3 B q_{0} \sqrt{2}\right)
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $q_{0}$ | 0 | differential (order 1) | recorded |
| $p_{0}$ | -2.583 | differential (order 1) | recorded |
| $q_{2}$ | 1.3873 | differential (order 1) | recorded |
| $p_{2}$ | -4.7434 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:---------------------------------|
| $A$ | 1 | Harmonic scaling parameter A. |
| $B$ | 0.55 | Cubic interaction coefficient B. |
| $D$ | 0.4 | Quartic interaction coefficient D. |

**References**

- Baran, V., & Raduta, A. A. (1998). Chaotic Dynamics in a Quartic Nuclear Collective Hamiltonian. *International Journal of Modern Physics E*, *7*, 527–551.
- Eisenberg, J. M., & Greiner, W. (1975). Nuclear Theory: Nuclear Models Collective and Single-Particle Phenomena. North-Holland.
- Micluta-Campeanu, S., Raduta, A. et al. (2018). Chaoticity Evolution in a Quartic Collective Hamiltonian. *Romanian Journal of Physics*, *70*, 105.
