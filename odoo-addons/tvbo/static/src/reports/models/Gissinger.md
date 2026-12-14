
**Gissinger**

Low-order model for geomagnetic field reversals exhibiting chaotic polarity changes. Captures interplay between dipole (Q), quadrupole (D) and velocity (V) modes.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 3; parameters: 3.

**State Equations**

$$
\begin{aligned}
\dot{Q} &= Q \mu - D V \\
\dot{D} &= Q V - D \nu \\
\dot{V} &= \Gamma - V + D Q
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $Q$ | 3 | differential (order 1) | recorded |
| $D$ | 0.5 | differential (order 1) | recorded |
| $V$ | 1.5 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-----------------------------------------|
| $\mu$ | 0.119 | Growth parameter μ for dipole component Q. |
| $\nu$ | 0.1 | Damping parameter ν of D variable. |
| $\Gamma$ | 0.9 | Constant source term Γ in V equation. |

**References**

- Gissinger, C. (2012). A New Deterministic Model of Chaotic Reversals. *The European Physical Journal B*, *85*(4), 137. <https://doi.org/10.1140/epjb/e2012-30024-x>
