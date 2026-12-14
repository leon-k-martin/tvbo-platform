
**MaithBasalGangliaNeuron**

Single-neuron unit of the spiking cortex-basal ganglia-thalamus motor-loop model that Maith et al. (2020) fitted to resting-state BOLD correlations of Parkinson patients and matched controls. Every population of that model (striatal direct and indirect spiny projection neurons dSN and iSN, GPe, GPi, STN, thalamus, and the excitatory and inhibitory cortex) is a group of these neurons: a quadratic Izhikevich membrane n2*v^2 + n1*v + n0 with a recovery variable u, AMPA and GABA conductances with reversal potentials, a spike-triggered reset (v = c, u = u + d) and a 10 ms refractory period during which v and u are frozen while the conductances keep decaying. The populations differ only in their parameter row (Maith et al. 2020, vol. 53, Table 1, p. 2280, repeated in Meier et al. 2022, Supplementary Table 2); the defaults here are the STN row, and each parameter's description lists the value for every population. Maith et al. (2020, vol. 53, p. 2281) take the GPe, GPi and STN rows from the hybrid neuron of Thibeault & Srinivasa (2013), the striatal row from Humphries, Wood & Gurney (2009) and the thalamic row from the phasic-bursting neuron of Izhikevich (2004), whose reset is c = -55 mV where the thalamic row has -65 mV; the record keeps the row as tabulated. Incoming spikes enter as the coupling inputs c_ampa and c_gaba, each a weighted sum of delta pulses that increments the matching conductance (Meier et al. 2022, Supplementary Eq. 3); cortical input to the basal ganglia is excitatory and therefore arrives on c_ampa (cortex to dSN, iSN and STN). The circuit itself (population sizes, connection probabilities and the per-subject fitted weights) and the slow per-neuron noise current are network- and experiment-level quantities and are not part of this record.

type: spiking; system: continuous; autonomous: True; modes: 1; state variables: 5; parameters: 16; derived variables: 1; events: 1.

**State Equations**

$$
\begin{aligned}
\dot{v} &= integrating \left(I_{e} + n_{0} + n_{1} v + n_{2} v^{2} - g_{ampa} \left(v - E_{ampa}\right) - g_{gaba} \left(v - E_{gaba}\right) - \frac{u}{C}\right) \\[0.6em]
\dot{u} &= a integrating \left(- u + b \left(v - V_{r}\right)\right) \\[0.6em]
\dot{g}_{ampa} &= c_{ampa} - \frac{g_{ampa}}{\tau_{ampa}} \\[0.6em]
\dot{g}_{gaba} &= c_{gaba} - \frac{g_{gaba}}{\tau_{gaba}} \\[0.6em]
\dot{t}_{ref} &= -1 + integrating
\end{aligned}
$$

where

$$
\begin{aligned}
integrating &= \begin{cases} 0 & \text{for}\: t_{ref} > 0 \\1 & \text{otherwise} \end{cases}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Unit | Equation | Flags | Description |
|:--------|:------------|:--------|:---------------------|:--------|:-------------------------------------------|
| $v$ | -70 | $\mathrm{mV}$ | differential (order 1) | recorded | Membrane potential. |
| $u$ | -18.55 |  | differential (order 1) | recorded | Recovery variable. |
| $g_{ampa}$ | 0 |  | differential (order 1) | recorded | AMPA synaptic conductance. |
| $g_{gaba}$ | 0 |  | differential (order 1) | recorded | GABA synaptic conductance. |
| $t_{ref}$ | 0 | $\mathrm{ms}$ | differential (order 1) | recorded | Refractory time remaining, set to tau_refrac by the spike event and counting down to zero at unit rate. |

**Parameters**

| Parameter | Value | Unit | Domain / sampling | Description |
|:--------|--------:|:--------|:----------------|:-------------------------------------------|
| $a$ | 0.005 |  | [0.005, 0.05] | Rate of recovery of u. Per population: dSN/iSN 0.05, GPi 0.005, GPe 0.005, STN 0.005, thalamus 0.02, cortex E 0.02, cortex I 0.02. |
| $b$ | 0.265 |  | [-20, 0.585] | Sensitivity of u to subthreshold membrane potential. Per population: dSN/iSN -20, GPi 0.585, GPe 0.585, STN 0.265, thalamus 0.25, cortex E 0.2, cortex I 0.2. |
| $c$ | -65 | $\mathrm{mV}$ | [-72, -55] | After-spike reset value of v. Per population: dSN/iSN -55, GPi -65, GPe -65, STN -65, thalamus -65, cortex E -72, cortex I -72 mV. |
| $d$ | 2 |  | [0.05, 377] | After-spike increment of u. Per population: dSN/iSN 377, GPi 4, GPe 4, STN 2, thalamus 0.05, cortex E 6, cortex I 6. |
| $C$ | 1 |  | [1, 50] | Membrane capacity scaling of u. Per population: dSN/iSN 50, all others 1. |
| $I_{e}$ | 3 |  | [0, 50] | Constant baseline current. Per population: dSN/iSN 0, GPi 30, GPe 12, STN 3, thalamus 3.5, cortex E 50, cortex I 0. |
| $n_{0}$ | 140 |  | [61.6512, 140] | Constant coefficient of the quadratic membrane. Per population: dSN/iSN 61.65119, all others 140. |
| $n_{1}$ | 5 |  | [2.5946, 5] | Linear coefficient of the quadratic membrane. Per population: dSN/iSN 2.594639, all others 5. |
| $n_{2}$ | 0.04 |  | [0.0228, 0.04] | Quadratic coefficient of the quadratic membrane. Per population: dSN/iSN 0.022799, all others 0.04. |
| $V_{r}$ | 0 | $\mathrm{mV}$ | [-80, 0] | Reference potential of the recovery term. Per population: dSN/iSN -80 mV (the resting potential of the Humphries et al. 2009 spiny projection neuron, a root of n2*v^2 + n1*v + n0), all others 0 mV. |
| $V_{th}$ | 30 | $\mathrm{mV}$ | [30, 40] | Spike threshold. Per population: dSN/iSN 40 mV, all others 30 mV. |
| $E_{ampa}$ | 0 | $\mathrm{mV}$ |  | AMPA reversal potential, the same for every population. |
| $E_{gaba}$ | -90 | $\mathrm{mV}$ |  | GABA reversal potential, the same for every population. |
| $\tau_{ampa}$ | 10 | $\mathrm{ms}$ |  | AMPA conductance decay time constant, the same for every population. |
| $\tau_{gaba}$ | 10 | $\mathrm{ms}$ |  | GABA conductance decay time constant, the same for every population. |
| $\tau_{refrac}$ | 10 | $\mathrm{ms}$ |  | Refractory period after a spike, the same for every population; v and u are frozen, the conductances keep decaying. |

**Coupling Inputs**

| Input | Description |
|:--------|:-------------------------------------------|
| c_ampa | Excitatory (AMPA) spike input, a weighted sum of delta pulses from presynaptic excitatory neurons (cortex, STN, thalamus); cortical network input arrives here. |
| c_gaba | Inhibitory (GABA) spike input, a weighted sum of delta pulses from presynaptic inhibitory neurons (striatum, GPe, GPi, cortical interneurons). |

**Events**

- *spike*: when $v > V_{th}$, $v \leftarrow c,\; u \leftarrow d + u,\; t_{ref} \leftarrow \tau_{refrac}$

**References**

- Maith, O., Villagrasa Escudero, F., Dinkelbach, H. \., Baladron, J., Horn, A., Irmen, F., K{\"u}hn, A. A., & Hamker, F. H. (2020). A computational model-based analysis of basal ganglia pathway changes in Parkinson's disease inferred from resting-state fMRI. *European Journal of Neuroscience*, *53*(7), 2278–2295. <https://doi.org/10.1111/ejn.14868>
- Meier, J. M., Perdikis, D., Blickensd{\"o}rfer, A., Stefanovski, L., Liu, Q., Maith, O., Dinkelbach, H. \., Baladron, J., Hamker, F. H., & Ritter, P. (2022). Virtual deep brain stimulation: Multiscale co-simulation of a spiking basal ganglia model and a whole-brain mean-field model with The Virtual Brain. *Experimental Neurology*, *354*, 114111. <https://doi.org/10.1016/j.expneurol.2022.114111>
