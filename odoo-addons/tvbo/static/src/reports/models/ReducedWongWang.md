
**ReducedWongWang**

Reduced WongWang (RWW) is a biologically-inspired one-dimensional (i.e., only one state-variable 'S') neural mass model that approximates the realistic temporal dynamics of a detailed spiking and conductance-based synaptic large-scale network (Deco et al., 2013).

RWW is the dynamical mean-field (DMF) reduction of the Reduced WongWang Exc-Inh model, that consists in disentangling the contribution of the two neuronal populations (excitatory and inhibitory) in order to study the time evolution of just one pool of neurons for each network node (Wong & Wang, 2006). It results that the dynamics of each network node described the temporal evolution of the opening probability of the NMDA channels.

type: mean_field; system: continuous; autonomous: True; modes: 1; state variables: 1; parameters: 8; derived variables: 2.

**State Equations**

$$
\begin{aligned}
\dot{S} &= - \frac{S}{\tau_{s}} + H \gamma \left(1 - S\right)
\end{aligned}
$$

where

$$
\begin{aligned}
x &= I_{o} + J_{N} c_{glob} + J_{N} S c_{local} + J_{N} S w \\[0.6em]
H &= \frac{- b + a x}{1 - e^{- d \left(- b + a x\right)}}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:---------------------|:--------------------|:-----------------|:-------------------------------------------|
| $S$ | 0.1 | differential (order 1) | [0, 1]; enforce=clamp | coupling, recorded | State-variable of the Reduced WongWang model, denoting the average, (NMDAR)-mediated synaptic gating, i |

**Parameters**

| Parameter | Value | Unit | Domain / sampling | Description |
|:--------|--------:|:--------|:------------------------|:-------------------------------------------|
| $I_{o}$ | 0.33 | $\mathrm{nA}$ | [0, 1], step=0.01 | External input current to the neurons population (Deco et al |
| $J_{N}$ | 0.2609 | $\mathrm{nA}$ | [0.2609, 0.5], step=0.001 | Excitatory recurrence |
| $a$ | 0.27 | $\mathrm{pC}^{-1}$ | [0, 0.27], step=0.01 | Slope (or gain) parameter of the sigmoid input-output function H_RWW (Deco et al |
| $b$ | 0.108 | $\mathrm{kHz}$ | [0, 1], step=0.01 | Shift parameter of the sigmoid input-output function H_RWW (Deco et al |
| $d$ | 154 | $\mathrm{ms}$ | [0, 200], step=0.01 | Scaling parameter of the sigmoid input-output function H_RWW (Deco et al |
| $\gamma$ | 0.641 |  | [0, 1], step=0.01 | Kinetic parameter |
| $\tau_{s}$ | 100 | $\mathrm{ms}$ | [50, 150], step=1 | Kinetic parameter |
| $w$ | 0.6 |  | [0, 1], step=0.01 | Excitatory recurrence |

**Coupling Inputs**

c_glob, local_coupling

**References**

- Citation key 'WongWang2006' not found.
- Deco, G., Ponce-Alvarez, A., Mantini, D., Romani, G. L., Hagmann, P., & Corbetta, M. (2013). Resting-State Functional Connectivity Emerges from Structurally and Dynamically Shaped Slow Linear Fluctuations. *Journal of Neuroscience*, *33*(27), 11239–11252. <https://doi.org/10.1523/jneurosci.1091-13.2013>
