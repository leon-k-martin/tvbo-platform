
**MoreChaosExample**

Three-dimensional chaotic flow whose attractor is multifractal with dimension close to 3, introduced as an additional example in discussions about the need for new chaos exemplars.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 3; parameters: 0.

**State Equations**

$$
\begin{aligned}
\dot{x} &= y \\
\dot{y} &= - x - y \operatorname{sign}{\left(z \right)} \\
\dot{z} &= y^{2} - e^{- x^{2}}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | 0.0246 | differential (order 1) | recorded |
| $y$ | 0.7975 | differential (order 1) | recorded |
| $z$ | 0.3536 | differential (order 1) | recorded |

**References**

- Sprott, J. C. (2020). Do We Need More Chaos Examples?. *Chaos Theory and Applications*, *2*(2), 1–3.
