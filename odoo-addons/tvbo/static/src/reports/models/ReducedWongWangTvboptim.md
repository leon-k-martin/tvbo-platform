
**ReducedWongWangTvboptim**

The Reduced Wong-Wang (RWW) model is a biophysically-based neural mass model that describes the dynamics of NMDA-mediated synaptic gating (Deco et al., 2013). It captures the slow dynamics relevant for resting-state fMRI and has been widely used for modeling whole-brain functional connectivity. RWW is the dynamical mean-field (DMF) reduction of the Wong & Wang (2006) spiking model. Each network node is described by a single state variable S representing the average NMDA synaptic gating (fraction of open channels). The total synaptic input x combines local excitatory recurrence (w), external input (I_o), and long-range network coupling (instant and delayed) scaled by the synaptic coupling strength J_N. The sigmoid transfer function H(x) maps the total input current to the average population firing rate. In a network setting, the global coupling strength G (a coupling parameter) scales the structural connectivity weights that modulate inter-regional communication.

type: mean_field; system: continuous; autonomous: True; modes: 1; state variables: 1; parameters: 8; derived variables: 2; functions: 1.

**State Equations**

$$
\begin{aligned}
\dot{S} &= - \frac{S}{\tau_{s}} + \gamma \left(1 - S\right) H{\left(x \right)}
\end{aligned}
$$

where

$$
\begin{aligned}
x &= I_{o} + J_{N} delayed + J_{N} instant + J_{N} S w \\
H_{x} &= H{\left(x \right)}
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
| $S$ | 0.1 | differential (order 1) | [0, 1]; enforce=clamp | coupling, recorded | Average NMDA synaptic gating variable, representing the fraction of open NMDA channels at each network node. |

**Parameters**

| Parameter | Value | Unit | Domain / sampling | Description |
|:--------|--------:|:--------|:------------------------|:-------------------------------------------|
| $a$ | 0.27 | $\mathrm{pC}^{-1}$ | [0, 0.27], step=0.01 | Input gain parameter |
| $b$ | 0.108 | $\mathrm{kHz}$ | [0, 1], step=0.01 | Input shift parameter |
| $d$ | 154 | $\mathrm{ms}$ | [0, 200], step=0.01 | Scaling parameter |
| $\gamma$ | 0.641 |  | [0, 1], step=0.01 | Kinetic parameter |
| $\tau_{s}$ | 100 | $\mathrm{ms}$ | [50, 150], step=1 | NMDA decay time constant |
| $w$ | 0.5 |  | [0, 1], step=0.01 | Excitatory recurrence strength (local feedback) |
| $J_{N}$ | 0.2609 | $\mathrm{nA}$ | [0.2609, 0.5], step=0.001 | NMDA synaptic coupling strength |
| $I_{o}$ | 0.34 | $\mathrm{nA}$ | [0, 1], step=0.01 | External input current |

**Coupling Inputs**

| Input | Description |
|:--------|:-----------------------------------|
| instant | Instantaneous network coupling input |
| delayed | Delayed network coupling input |

**References**

- Deco, G., Ponce-Alvarez, A., Mantini, D., Romani, G. L., Hagmann, P., & Corbetta, M. (2013). Resting-State Functional Connectivity Emerges from Structurally and Dynamically Shaped Slow Linear Fluctuations. *Journal of Neuroscience*, *33*(27), 11239–11252. <https://doi.org/10.1523/jneurosci.1091-13.2013>
- Wong, K.-F., & Wang, X.-J. (2006). A Recurrent Network Mechanism of Time Integration in Perceptual Decisions. *The Journal of Neuroscience*, *26*(4), 1314–1328. <https://doi.org/10.1523/jneurosci.3733-05.2006>
