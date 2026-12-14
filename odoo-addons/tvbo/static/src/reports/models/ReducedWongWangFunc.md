
**ReducedWongWangFunc**

type: mean_field; system: continuous; autonomous: True; modes: 1; state variables: 1; parameters: 8; derived variables: 1; functions: 1.

**State Equations**

$$
\begin{aligned}
\dot{S} &= - \frac{S}{\tau_{s}} + \gamma \left(1 - S\right) H{\left(x \right)}
\end{aligned}
$$

where

$$
\begin{aligned}
x &= I_{o} + J_{N} c_{glob} + J_{N} S c_{local} + J_{N} S w
\end{aligned}
$$

with

$$
\begin{aligned}
H{\left(x \right)} &= \frac{- b + a x}{1 - e^{- d \left(- b + a x\right)}}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:---------------------|:--------------------|:-----------------|:-------------------------------------------|
| $S$ | 0.1 | differential (order 1) | [0, 1]; enforce=clamp | coupling, recorded | State-variable of the Reduced WongWang model, denoting the average, (NMDAR)-mediated synaptic gating, i |

**Parameters**

| Parameter | Value | Unit | Domain / sampling | Description |
|:--------|--------:|:--------|:------------------------|:-------------------------------------------|
| $I_{o}$ | 0.33 | $\mathrm{nA}$ | [0, 1], step=0.01 | External input current to the neurons population |
| $J_{N}$ | 0.2609 | $\mathrm{nA}$ | [0.2609, 0.5], step=0.001 | Excitatory recurrence |
| $a$ | 0.27 | $\mathrm{pC}^{-1}$ | [0, 0.27], step=0.01 | Slope (or gain) parameter of the sigmoid input-output function H_RWW (Deco et al |
| $b$ | 0.108 | $\mathrm{kHz}$ | [0, 1], step=0.01 | Shift parameter of the sigmoid input-output function H_RWW (Deco et al |
| $d$ | 154 | $\mathrm{ms}$ | [0, 200], step=0.01 | Scaling parameter of the sigmoid input-output function H_RWW (Deco et al |
| $\gamma$ | 0.641 |  | [0, 1], step=0.01 | Kinetic parameter |
| $\tau_{s}$ | 100 | $\mathrm{ms}$ | [50, 150], step=1 | Kinetic parameter |
| $w$ | 0.6 |  | [0, 1], step=0.01 | Excitatory recurrence |

**Coupling Inputs**

c_glob, local_coupling

