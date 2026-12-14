
**CavallariConductanceLIF**

One neuron of the recurrent excitatory/inhibitory leaky integrate-and-fire network of Mazzoni et al. (2008) in its conductance-based form (COBN) of Cavallari, Panzeri & Mazzoni (2014), with the parameters tabulated by Martínez-Cañada et al. (2021, Tables 3 and 4) and reused unchanged by Martínez-Cañada et al. (2023) to infer excitation/inhibition imbalance in Alzheimer's disease from EEG/MEG 1/f slopes. The membrane potential v integrates a leak and two conductance-based synaptic currents, AMPA and GABA-A (Cavallari 2014 Eqs. 3, 4 and 6); when v crosses thresh it is reset to reset and held there for the absolute refractory period tau_refrac, counted down by t_ref. Each presynaptic spike increments the synaptic gating by a difference of exponentials with rise time tau_r and decay time tau_d (Cavallari 2014 Eq. 7), written here as the two linear ODEs per receptor of Mazzoni 2008 Eqs. 2-5 (auxiliary variable x, effective conductance geff), whose impulse response is exactly that kernel. Because all AMPA inputs share one kinetics, the recurrent, thalamic and cortico-cortical AMPA spike trains drive one AMPA pair weighted by their own conductances, so geff_AMPA and geff_GABA are the effective AMPA and GABA conductances of Cavallari 2014 Eq. 8. The inputs S_* are presynaptic spike trains (sums of Dirac deltas) that a network delivers after the synaptic latency tau_l = 1 ms (Cavallari 2014 Table 3), a transmission delay the network's edges carry, not this node. Defaults describe a pyramidal (excitatory) cell; the interneuron value of every cell-type-specific parameter is given in its description. In the source network 4000 excitatory and 1000 inhibitory neurons are randomly connected with probability 0.2 and each receives two external Poisson drives, a constant-rate thalamic input and a cortico-cortical input whose rate follows an Ornstein-Uhlenbeck process. The EEG proxy of Martínez-Cañada 2021/2023 is the sum over excitatory cells of |I_AMPA| + |I_GABA|.

type: spiking; system: continuous; autonomous: True; modes: 1; state variables: 6; parameters: 16; derived variables: 3; events: 1.

**State Equations**

$$
\begin{aligned}
\dot{v} &= \frac{integrating \left(V_{leak} - v - \frac{I_{AMPA} + I_{GABA}}{g_{leak}}\right)}{\tau_{m}} \\[0.6em]
\dot{x}_{AMPA} &= \frac{- x_{AMPA} + \tau_{m} \left(S_{AMPA cort} g_{AMPA cort} + S_{AMPA rec} g_{AMPA rec} + S_{AMPA tha} g_{AMPA tha}\right)}{\tau_{r AMPA}} \\[0.6em]
\dot{geff}_{AMPA} &= \frac{x_{AMPA} - geff_{AMPA}}{\tau_{d AMPA}} \\[0.6em]
\dot{x}_{GABA} &= \frac{- x_{GABA} + S_{GABA} g_{GABA} \tau_{m}}{\tau_{r GABA}} \\[0.6em]
\dot{geff}_{GABA} &= \frac{x_{GABA} - geff_{GABA}}{\tau_{d GABA}} \\[0.6em]
\dot{t}_{ref} &= -1 + integrating
\end{aligned}
$$

where

$$
\begin{aligned}
I_{AMPA} &= geff_{AMPA} \left(v - E_{AMPA}\right) \\
I_{GABA} &= geff_{GABA} \left(v - E_{GABA}\right) \\
integrating &= \begin{cases} 0 & \text{for}\: t_{ref} > 0 \\1 & \text{otherwise} \end{cases}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Unit | Equation | Flags | Description |
|:--------|:------------|:--------|:---------------------|:--------|:-------------------------------------------|
| $v$ | -70 | $\mathrm{mV}$ | differential (order 1) | recorded | Membrane potential, tau_m dv/dt = -v + V_leak - I_tot/g_leak (Cavallari 2014 Eq. 3; Martínez-Cañada 2021 Table 3D). |
| $x_{AMPA}$ | 0 | $\mathrm{nS}$ | differential (order 1) |  | Auxiliary AMPA rise variable; each presynaptic spike of a synapse with conductance g raises it by tau_m g / tau_r_AMPA (Mazzoni 2008 Eq. 3). |
| $geff_{AMPA}$ | 0 | $\mathrm{nS}$ | differential (order 1) | recorded | Effective AMPA conductance, the sum over AMPA synapses of g s(t) with s the kernel of Cavallari 2014 Eq. 7 (Mazzoni 2008 Eq. 2; Cavallari 2014 Eq. 8). |
| $x_{GABA}$ | 0 | $\mathrm{nS}$ | differential (order 1) |  | Auxiliary GABA-A rise variable; each presynaptic spike raises it by tau_m g_GABA / tau_r_GABA (Mazzoni 2008 Eq. 5). |
| $geff_{GABA}$ | 0 | $\mathrm{nS}$ | differential (order 1) | recorded | Effective GABA-A conductance, the sum over GABA synapses of g s(t) with s the kernel of Cavallari 2014 Eq. 7 (Mazzoni 2008 Eq. 4; Cavallari 2014 Eq. 8). |
| $t_{ref}$ | 0 | $\mathrm{ms}$ | differential (order 1) |  | Refractory time remaining, set to tau_refrac by the spike event and counting down to zero at unit rate. |

**Parameters**

| Parameter | Value | Unit | Description |
|:---------|--------:|:--------|:-------------------------------------------|
| $V_{leak}$ | -70 | $\mathrm{mV}$ | Leak (resting) membrane potential, both cell types (Cavallari 2014 Methods; Martínez-Cañada 2021 Table 4A). |
| $thresh$ | -52 | $\mathrm{mV}$ | Spike threshold, both cell types (Cavallari 2014 Methods; Martínez-Cañada 2021 Table 4A). |
| $reset$ | -59 | $\mathrm{mV}$ | Reset potential after a spike, both cell types (Cavallari 2014 Methods; Martínez-Cañada 2021 Table 4A). |
| $\tau_{refrac}$ | 2 | $\mathrm{ms}$ | Absolute refractory period: the spike event sets t_ref to it, and v stays at reset until t_ref has counted down to zero; interneuron: 1 ms (Cavallari 2014 Methods; Martínez-Cañada 2021 Table 4A). |
| $\tau_{m}$ | 20 | $\mathrm{ms}$ | Membrane time constant, C_m / g_leak with C_m = 500 pF; interneuron: 10 ms, C_m = 200 pF (Cavallari 2014 Eq. 3; Martínez-Cañada 2021 Table 4A). |
| $g_{leak}$ | 25 | $\mathrm{nS}$ | Leak membrane conductance; interneuron: 20 nS (Cavallari 2014 Eq. 3; Martínez-Cañada 2021 Table 4A). |
| $E_{AMPA}$ | 0 | $\mathrm{mV}$ | AMPA reversal potential, both cell types (Cavallari 2014 Table 2; Martínez-Cañada 2021 Table 4B). |
| $E_{GABA}$ | -80 | $\mathrm{mV}$ | GABA-A reversal potential, both cell types (Cavallari 2014 Table 2; Martínez-Cañada 2021 Table 4B). |
| $\tau_{r AMPA}$ | 0.4 | $\mathrm{ms}$ | AMPA rise time; interneuron: 0.2 ms (Cavallari 2014 Table 3; Martínez-Cañada 2021 Table 4B). |
| $\tau_{d AMPA}$ | 2 | $\mathrm{ms}$ | AMPA decay time; interneuron: 1 ms (Cavallari 2014 Table 3; Martínez-Cañada 2021 Table 4B). |
| $\tau_{r GABA}$ | 0.25 | $\mathrm{ms}$ | GABA-A rise time, both cell types (Cavallari 2014 Table 3; Martínez-Cañada 2021 Table 4B). |
| $\tau_{d GABA}$ | 5 | $\mathrm{ms}$ | GABA-A decay time, both cell types (Cavallari 2014 Table 3; Martínez-Cañada 2021 Table 4B). |
| $g_{AMPA rec}$ | 0.178 | $\mathrm{nS}$ | Conductance of one recurrent AMPA synapse from a pyramidal cell; interneuron: 0.233 nS (Cavallari 2014 Table 2; Martínez-Cañada 2021 Table 4B). |
| $g_{AMPA tha}$ | 0.234 | $\mathrm{nS}$ | Conductance of one thalamic (external, constant-rate) AMPA synapse; interneuron: 0.317 nS (Cavallari 2014 Table 2, AMPA external; Martínez-Cañada 2021 Table 4B). |
| $g_{AMPA cort}$ | 0.187 | $\mathrm{nS}$ | Conductance of one cortico-cortical (external, OU-modulated rate) AMPA synapse; interneuron: 0.254 nS (Martínez-Cañada 2021 Table 4B). |
| $g_{GABA}$ | 2.01 | $\mathrm{nS}$ | Conductance of one GABA-A synapse from an interneuron; interneuron target: 2.70 nS (Cavallari 2014 Table 2; Martínez-Cañada 2021 Table 4B). |

**Coupling Inputs**

| Input | Description |
|:--------|:-------------------------------------------|
| S_AMPA_rec | Spike train from presynaptic pyramidal cells, sum of Dirac deltas at the spike times plus tau_l (per ms). |
| S_AMPA_tha | Spike train from the thalamic external Poisson input, sum of Dirac deltas (per ms). |
| S_AMPA_cort | Spike train from the cortico-cortical external Poisson input, sum of Dirac deltas (per ms). |
| S_GABA | Spike train from presynaptic interneurons, sum of Dirac deltas at the spike times plus tau_l (per ms). |

**Events**

- *spike*: when $v > thresh$, $v \leftarrow reset,\; t_{ref} \leftarrow \tau_{refrac}$

**References**

- Cavallari, S., Panzeri, S., & Mazzoni, A. (2014). Comparison of the dynamics of neural interactions between current-based and conductance-based integrate-and-fire recurrent networks. *Frontiers in Neural Circuits*, *8*, 12. <https://doi.org/10.3389/fncir.2014.00012>
- Martínez-Cañada, P., Ness, T. V., Einevoll, G. T., Fellin, T., & Panzeri, S. (2021). Computation of the electroencephalogram (EEG) from network models of point neurons. *PLOS Computational Biology*, *17*(4), e1008893. <https://doi.org/10.1371/journal.pcbi.1008893>
- Martínez-Cañada, P., Perez-Valero, E., Minguillon, J., Pelayo, F., López-Gordo, M. A., & Morillas, C. (2023). Combining aperiodic 1/f slopes and brain simulation: An EEG/MEG proxy marker of excitation/inhibition imbalance in Alzheimer's disease. *Alzheimer's & Dementia: Diagnosis, Assessment & Disease Monitoring*, *15*(3), e12477. <https://doi.org/10.1002/dad2.12477>
- Mazzoni, A., Panzeri, S., Logothetis, N. K., & Brunel, N. (2008). Encoding of naturalistic stimuli by local field potential spectra in networks of excitatory and inhibitory neurons. *PLoS Computational Biology*, *4*(12), e1000239. <https://doi.org/10.1371/journal.pcbi.1000239>
