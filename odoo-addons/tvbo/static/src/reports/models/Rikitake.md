
**Rikitake**

Rikitake two-disk dynamo model for geomagnetic polarity reversals. Exhibits chaotic switching between polarity states through nonlinear coupling of mechanical and electromagnetic components.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 3; parameters: 2.

**State Equations**

$$
\begin{aligned}
\dot{x} &= y z - \mu x \\
\dot{y} &= x \left(z - \alpha\right) - \mu y \\
\dot{z} &= 1 - x y
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | 1 | differential (order 1) | recorded |
| $y$ | 0 | differential (order 1) | recorded |
| $z$ | 0.6 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:---------------------------|
| $\mu$ | 1 | Dissipation parameter μ. |
| $\alpha$ | 1 | Axial asymmetry parameter α. |

**References**

- Rikitake, T. (1958). Oscillations of a System of Disks. *Proceedings of the Cambridge Philosophical Society*, *54*, 89–105. <https://doi.org/10.1017/S0305004100033283>
