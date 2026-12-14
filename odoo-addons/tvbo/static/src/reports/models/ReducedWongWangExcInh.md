
**ReducedWongWangExcInh**

Reduced WongWang Exc-Inh (RWW_EI) is a biologically-inspired two-dimensional (i.e., two state-variables ('S_E','S_I')) neural mass model describing the dynamics of a cortical area consisting of local networks of excitatory (AMPA) and inhibitory (GABA-A) populations of spiking neurons interconnected via NMDA synapses. These neurons are organized into an inhibitory population accounting for 20% of the neurons and an excitatory population accounting for 80% of the neurons.

type: mean_field; system: continuous; autonomous: True; modes: 1; state variables: 2; parameters: 19; derived variables: 6.

**State Equations**

$$
\begin{aligned}
\dot{S}_{e} &= - \frac{S_{e}}{\tau_{e}} + H_{e} \gamma_{e} \left(1 - S_{e}\right) \\[0.6em]
\dot{S}_{i} &= H_{i} \gamma_{i} - \frac{S_{i}}{\tau_{i}}
\end{aligned}
$$

where

$$
\begin{aligned}
J_{N S e} &= J_{N} S_{e} \\[0.6em]
coupling &= G J_{N} \left(c_{glob} + S_{e} c_{local}\right) \\[0.6em]
x_{e} &= - b_{e} + a_{e} \left(I_{ext} + coupling + I_{o} W_{e} + J_{N S e} w_{p} - J_{i} S_{i}\right) \\[0.6em]
x_{i} &= - b_{i} + a_{i} \left(J_{N S e} - S_{i} + I_{o} W_{i} + coupling \lambda\right) \\[0.6em]
H_{e} &= \frac{x_{e}}{1 - e^{- d_{e} x_{e}}} \\[0.6em]
H_{i} &= \frac{x_{i}}{1 - e^{- d_{i} x_{i}}}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:---------------------|:--------------------|:-----------------|:-------------------------------------------|
| $S_{e}$ | 0.1 | differential (order 1) | [0, 1]; enforce=clamp | coupling, recorded | State-variable of the Reduced WongWang_EI model (Deco et al |
| $S_{i}$ | 0.1 | differential (order 1) | [0, 1]; enforce=clamp | recorded | State-variable of the Reduced WongWang_EI model (Deco et al |

**Parameters**

| Parameter | Value | Unit | Domain / sampling | Description |
|:--------|--------:|:--------|:-----------------------|:-------------------------------------------|
| $G$ | 2 |  | [0, 10], step=0.01 | Global coupling scaling |
| $I_{ext}$ | 0 |  | [0, 1], step=0.001 | External stimulation parameter for evoked potential simulated activity applied to the excitatory population firing rate IE (Deco et al |
| $I_{o}$ | 0.382 | $\mathrm{nA}$ | [0, 1], step=0.001 | Effective external input parameter to the excitatory E and inhibitory I population (Deco et al |
| $J_{N}$ | 0.15 |  | [0.001, 0.5], step=0.001 | Excitatory synaptic coupling parameter (Deco et al |
| $J_{i}$ | 1 |  | [0.001, 2], step=0.001 | Local feedback inhibitory synaptic coupling to the excitatory population firing rate IE (Deco et al |
| $W_{e}$ | 1 |  | [0, 2], step=0.01 | Excitatory population external input scaling weight |
| $W_{i}$ | 0.7 |  | [0, 1], step=0.01 | Inhibitory population external input scaling weight |
| $a_{e}$ | 310 | $\mathrm{nC}^{-1}$ | [0, 500], step=1 | Slope (or gain) parameter of the sigmoid function HE_RWW_EI (Deco et al |
| $a_{i}$ | 615 | $\mathrm{nC}^{-1}$ | [0, 1000], step=1 | Slope (or gain) parameter of the sigmoid function HI_RWW_EI of the inhibitory population (Deco et al |
| $b_{e}$ | 125 | $\mathrm{Hz}$ | [0, 200], step=1 | Shift parameter of the sigmoid function HE_RWW_EI of the excitatory population (Deco et al |
| $b_{i}$ | 177 | $\mathrm{Hz}$ | [0, 200], step=1 | Shift parameter of the sigmoid function HI_RWW_EI of the inhibitory population (Deco et al |
| $d_{e}$ | 0.16 | $\mathrm{s}$ | [0, 0.2], step=0.001 | Scaling parameter of the sigmoid function HE_RWW_EI of the excitatory population (Deco et al |
| $d_{i}$ | 0.087 | $\mathrm{s}$ | [0, 0.2], step=0.001 | Scaling parameter of the sigmoid function HI_RWW_EI of the inhibitory population (Deco et al |
| $\gamma_{e}$ | 0.0006 |  | [0, 0.001], step=1e-5 | Excitatory population kinetic parameter |
| $\gamma_{i}$ | 0.001 |  | [0, 0.002], step=1e-5 | Inhibitory population kinetic parameter |
| $\lambda$ | 0 |  | [0, 1], step=0.01 | Inhibitory global coupling scaling |
| $\tau_{e}$ | 100 | $\mathrm{ms}$ | [50, 150], step=1 | Kinetic parameter  that represents the decay times for NMDA synapses (Deco et al |
| $\tau_{i}$ | 10 | $\mathrm{ms}$ | [5, 100], step=1 | Kinetic parameter that represents the decay times for inhibitory GABA synapses (Deco et al |
| $w_{p}$ | 1.4 |  | [0, 2], step=0.01 | Excitatory population recurrence weight |

**Coupling Inputs**

c_glob, local_coupling

**References**

- Deco, G., Ponce-Alvarez, A., Hagmann, P., Romani, G. L., Mantini, D., & Corbetta, M. (2014). How local excitation-inhibition ratio impacts the whole brain dynamics. *Journal of Neuroscience*, *34*, 7886–7898. <https://doi.org/10.1523/JNEUROSCI.5068-13.2014>
