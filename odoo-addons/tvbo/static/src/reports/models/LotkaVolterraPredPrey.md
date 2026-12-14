
**LotkaVolterraPredPrey**

The famous Lotka-Volterra model is a simple ecological model describing the interaction between a predator and a prey species (or also parasite and host species). It has been used independently in epidemics, ecology, and economics. The prey (x) grows exponentially in absence of predators; predation converts prey into predator growth; predator (y) declines without prey. Default parameters produce sustained oscillations.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 2; parameters: 4.

**State Equations**

$$
\begin{aligned}
\dot{x} &= \alpha x - \beta x y \\
\dot{y} &= - \gamma y + \delta x y
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags | Description |
|:--------|:------------|:---------------------|:--------|:------------------------|
| $x$ | 10 | differential (order 1) | recorded | Prey population size. |
| $y$ | 5 | differential (order 1) | recorded | Predator population size. |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-----------------------------------|
| $\alpha$ | 1.5 | Prey intrinsic growth rate α. |
| $\beta$ | 1 | Predation interaction coefficient β. |
| $\delta$ | 1 | Predator growth efficiency δ. |
| $\gamma$ | 3 | Predator mortality rate γ. |

**References**

- Hoppensteadt, F. (2006). Predator-prey model. *Scholarpedia*, *1*(10), 1563. <https://doi.org/10.4249/scholarpedia.1563>
