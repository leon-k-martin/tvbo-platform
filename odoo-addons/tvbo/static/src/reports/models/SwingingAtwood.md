
**SwingingAtwood**

The swinging Atwood machine couples a pendulum to a vertically moving mass via a single inextensible string over a pulley. Competing exchanges between vertical and angular motion create a rich mixed phase space with coexisting regular islands and chaotic seas, providing a canonical laboratory example of low-dimensional Hamiltonian chaos and resonance overlap.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 4; parameters: 4; derived variables: 1.

**State Equations**

$$
\begin{aligned}
\dot{\theta} &= \omega \\[0.6em]
\dot{\omega} &= \frac{- g \left(m_{1} + m_{2}\right) \sin{\left(\theta \right)} - m_{1} \omega^{2} \cos{\left(\theta \right)} \sin{\left(\theta \right)}}{l \left(m_{1} + m_{2}\right) - l m_{1} \cos^{2}{\left(\theta \right)}} \\[0.6em]
\dot{y} &= v \\[0.6em]
\dot{v} &= \frac{g \left(m_{2} - m_{1} \sin^{2}{\left(\theta \right)}\right)}{m_{1} + m_{2} - m_{1} \cos^{2}{\left(\theta \right)}} - \frac{l m_{1} \omega^{2} \cos{\left(\theta \right)}}{m_{1} + m_{2} - m_{1} \cos^{2}{\left(\theta \right)}}
\end{aligned}
$$

where

$$
\begin{aligned}
energy &= 0.5 m_{1} \left(v^{2} + l^{2} \omega^{2} + 2 l \omega v \sin{\left(\theta \right)}\right) + 0.5 m_{2} v^{2} + g y \left(m_{1} + m_{2}\right) + g l m_{1} \left(1 - \cos{\left(\theta \right)}\right)
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $\theta$ | 0.3 | differential (order 1) | recorded |
| $\omega$ | 0 | differential (order 1) | recorded |
| $y$ | 0 | differential (order 1) | recorded |
| $v$ | 0 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-------------------------------------------|
| $g$ | 9.81 | Gravitational acceleration. |
| $l$ | 1 | Length of the pendulum string segment (nondimensionalized scale). |
| $m_{1}$ | 1 | Mass of pendulum bob. |
| $m_{2}$ | 3 | Mass of counterweight. |

**References**

- Tufillaro, N. B., Abbott, T., & Reilly, J. (1992). An Experimental Approach to Nonlinear Dynamics and Chaos. Addison-Wesley. <https://doi.org/10.1119/1.17380>
