
**HenonHeiles**

The Hénon–Heiles system is a conservative 2 DoF Hamiltonian model introduced to study stellar motion near a galactic center and the search for a third integral of motion. The default initial condition is a typical chaotic orbit.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 4; parameters: 0; derived variables: 1.

**State Equations**

$$
\begin{aligned}
\dot{x} &= px \\
\dot{y} &= py \\
\dot{px} &= - x - 2 x y \\
\dot{py} &= y^{2} - y - x^{2}
\end{aligned}
$$

where

$$
\begin{aligned}
H &= - \frac{y^{3}}{3} + 0.5 px^{2} + 0.5 py^{2} + 0.5 x^{2} + 0.5 y^{2} + y x^{2}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags | Description |
|:--------|:------------|:---------------------|:--------|:---------------------|
| $x$ | 0 | differential (order 1) | recorded | Position x. |
| $y$ | -0.25 | differential (order 1) | recorded | Position y. |
| $px$ | 0.4208 | differential (order 1) | recorded | Conjugate momentum p_x. |
| $py$ | 0 | differential (order 1) | recorded | Conjugate momentum p_y. |

