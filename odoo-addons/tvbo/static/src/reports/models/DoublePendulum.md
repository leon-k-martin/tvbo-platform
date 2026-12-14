
**DoublePendulum**

Famous chaotic double pendulum (planar) with two point masses connected by massless rods. The ordering of variables is [θ₁, ω₁, θ₂, ω₂]. Shows sensitive dependence and rich energy-dependent phase space structure. The auxiliary variables φ = θ₂ - θ₁ and Δ = (M1 + M2) - M2 cos² φ appear in the equations.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 4; parameters: 5; derived variables: 2.

**State Equations**

$$
\begin{aligned}
\dot{\theta}_{1} &= \omega_{1} \\[0.6em]
\dot{\omega}_{1} &= \frac{M_{2} \left(\left(G \sin{\left(\theta_{2} \right)} + L_{1} \omega_{1}^{2} \sin{\left(\phi \right)}\right) \cos{\left(\phi \right)} + L_{2} \omega_{2}^{2} \sin{\left(\phi \right)}\right) - G \left(M_{1} + M_{2}\right) \sin{\left(\theta_{1} \right)}}{\Delta L_{1}} \\[0.6em]
\dot{\theta}_{2} &= \omega_{2} \\[0.6em]
\dot{\omega}_{2} &= \frac{\left(M_{1} + M_{2}\right) \left(G \left(- \sin{\left(\theta_{2} \right)} + \cos{\left(\phi \right)} \sin{\left(\theta_{1} \right)}\right) - L_{1} \omega_{1}^{2} \sin{\left(\phi \right)}\right) - L_{2} M_{2} \omega_{2}^{2} \cos{\left(\phi \right)} \sin{\left(\phi \right)}}{\Delta L_{2}}
\end{aligned}
$$

where

$$
\begin{aligned}
\phi &= \theta_{2} - \theta_{1} \\
\Delta &= M_{1} + M_{2} - M_{2} \cos^{2}{\left(\phi \right)}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags | Description |
|:--------|:------------|:---------------------|:--------|:----------------------------------------|
| $\theta_{1}$ | 1.5708 | differential (order 1) | recorded | Angle of first pendulum (θ₁). |
| $\omega_{1}$ | 0 | differential (order 1) | recorded | Angular velocity of first pendulum (ω₁). |
| $\theta_{2}$ | 0 | differential (order 1) | recorded | Angle of second pendulum (θ₂). |
| $\omega_{2}$ | 0.5 | differential (order 1) | recorded | Angular velocity of second pendulum (ω₂). |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:--------------------------|
| $G$ | 10 | Gravitational acceleration. |
| $L_{1}$ | 1 | Length of first rod. |
| $L_{2}$ | 1 | Length of second rod. |
| $M_{1}$ | 1 | Mass of first bob. |
| $M_{2}$ | 1 | Mass of second bob. |

