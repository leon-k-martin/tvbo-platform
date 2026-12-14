
**LarterBreakspear**

The Larter-Breakspear is an extension (Breakspear et al., 2003a, 2003b) of the biophysical-inspired neural mass model of a cortical column (or area) from Larter et al. (1999), initially developed to simulate firing rate activity from focal region involved in partial seizure. It is determined by voltage- and ligand-gated ions channels and feedback between intensively interconnected excitatory and inhibitory neurons.

The Larter-Breakspear is a 3D model describing the local average states of two interconnected neural populations: pyramidal cells (PCs) and inhibitory interneurons (IINs), with an additional variable representing the potassium channels in the population of PCs.

The membrane potential of the pyramidal cells is the focus of the model and is governed by sodium, potassium, calcium and “leaky” ion channels, of which the voltage-gated potassium channels are modelled in more detail. 

The excitatory to excitatory connections are modelled in more detail as glutamatergic connections with AMPA and NMDA receptors. 

Note: - Equations and default parameters are taken from (Breakspear et al., 2003b), - All equations and parameters are non-dimensional and normalized to neural capacitance C = 1.

type: neural_mass; system: continuous; autonomous: True; modes: 1; state variables: 3; parameters: 32; derived variables: 6.

**State Equations**

$$
\begin{aligned}
\dot{V} &= t_{scale} \left(I_{ext} a_{ne} - g_{L} \left(V - V_{L}\right) - \left(V - V_{Na}\right) \left(g_{Na} m_{Na} + C a_{ee} c_{glob} + a_{ee} \left(1 - C\right) \left(Q_{V} + lc_{0}\right)\right) + m_{Ca} \left(V - V_{Ca}\right) \left(- g_{Ca} - C a_{ee} c_{glob} r_{NMDA} - a_{ee} r_{NMDA} \left(1 - C\right) \left(Q_{V} + lc_{0}\right)\right) - Q_{Z} Z a_{ie} - W g_{K} \left(V - V_{K}\right)\right) \\[0.6em]
\dot{W} &= \frac{\phi t_{scale} \left(m_{K} - W\right)}{\tau_{K}} \\[0.6em]
\dot{Z} &= b t_{scale} \left(I_{ext} a_{ni} + Q_{V} V a_{ei}\right)
\end{aligned}
$$

where

$$
\begin{aligned}
Q_{V} &= 0.5 Q_{Vmax} \left(1 + \tanh{\left(\frac{V - V_{T}}{\delta_{V}} \right)}\right) \\[0.6em]
Q_{Z} &= 0.5 Q_{Zmax} \left(1 + \tanh{\left(\frac{Z - Z_{T}}{\delta_{Z}} \right)}\right) \\[0.6em]
m_{Ca} &= 0.5 + 0.5 \tanh{\left(\frac{V - T_{Ca}}{\delta_{Ca}} \right)} \\[0.6em]
m_{K} &= 0.5 + 0.5 \tanh{\left(\frac{V - T_{K}}{\delta_{K}} \right)} \\[0.6em]
m_{Na} &= 0.5 + 0.5 \tanh{\left(\frac{V - T_{Na}}{\delta_{Na}} \right)} \\[0.6em]
lc_{0} &= Q_{V} c_{local}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:---------------------|:----------------|:-----------------|:-------------------------------------------|
| $V$ | 0.1 | differential (order 1) | [-1.5, 1.5] | coupling, recorded | First state-variable of the Larter-Breakspear (Breakspear et al |
| $W$ | 0.1 | differential (order 1) | [-1.5, 1.5] | recorded | Second state-variable of the Larter-Breakspear (Breakspear et al |
| $Z$ | 0.1 | differential (order 1) | [-1.5, 1.5] | recorded | Third state-variable of the Larter-Breakspear (Breakspear et al |

**Parameters**

| Parameter | Value | Unit | Domain / sampling | Description |
|:--------|--------:|:--------|:--------------------------|:-------------------------------------------|
| $C$ | 0.1 |  | [0, 1], step=0.01 | Coupling scaling factor |
| $I_{ext}$ | 0.3 |  | [0.165, 0.3], step=0.005 | Subcortical input current |
| $Q_{Vmax}$ | 1 | $\mathrm{kHz}$ | [0.1, 1], step=0.001 | Maximal firing rate for excitatory populations |
| $Q_{Zmax}$ | 1 | $\mathrm{kHz}$ | [0.1, 1], step=0.001 | Maximal firing rate for inhibitory population |
| $T_{Ca}$ | -0.01 |  | [-0.02, -0.01], step=0.0025 | Threshold value for Ca channels |
| $T_{K}$ | 0 |  | [0, 0.0001], step=1e-5 | Threshold value for K channels |
| $T_{Na}$ | 0.3 |  | [0.25, 0.3], step=0.025 | Threshold value for sodium channels |
| $V_{Ca}$ | 1 |  | [0.9, 1.1], step=0.05 | Calcium Nernst potential |
| $V_{K}$ | -0.7 |  | [-0.8, 1], step=0.1 | K Nernst potential |
| $V_{L}$ | -0.5 |  | [-0.7, -0.4], step=0.1 | Nernst potential leak channels |
| $V_{Na}$ | 0.53 |  | [0.51, 0.55], step=0.01 | Na Nernst potential |
| $V_{T}$ | 0 |  | [0, 0.7], step=0.01 | Threshold potential for excitatory neurons |
| $Z_{T}$ | 0 |  | [0, 0.1], step=0.005 | Threshold potential (mean) for inihibtory neurons |
| $a_{ee}$ | 0.4 |  | [0, 0.6], step=0.05 | Excitatory-to-excitatory synaptic strength |
| $a_{ei}$ | 2 |  | [0.1, 2], step=0.1 | Excitatory-to-inhibitory synaptic strength |
| $a_{ie}$ | 2 |  | [0.5, 2], step=0.1 | Inhibitory-to-excitatory synaptic strength |
| $a_{ne}$ | 1 |  | [0.4, 1], step=0.05 | Non-specific-to-excitatory synaptic strength |
| $a_{ni}$ | 0.4 |  | [0.3, 0.5], step=0.05 | Non-specific-to-inhibitory synaptic strength |
| $b$ | 0.1 |  | [0.0001, 1], step=0.0001 | Time constant scaling factor |
| $\delta_{Ca}$ | 0.15 |  | [0.1, 0.2], step=0.05 | Variance of Calcium channel threshold |
| $\delta_{K}$ | 0.3 |  | [0.1, 0.4], step=0.1 | Variance of Potassium channel threshold |
| $\delta_{Na}$ | 0.15 |  | [0.1, 0.2], step=0.05 | Variance of sodium channel threshold |
| $\delta_{V}$ | 0.65 |  | [0.49, 0.7], step=0.01 | Variance of excitatory threshold |
| $\delta_{Z}$ | 0.7 |  | [0.001, 0.75], step=0.05 | Variance of inhibitory threshold |
| $g_{Ca}$ | 1.1 |  | [0.9, 1.5], step=0.1 | Conductance of population of calcium (Ca++) channels |
| $g_{K}$ | 2 |  | [1.95, 2.05], step=0.025 | Conductance of population of potassium (K) channels |
| $g_{L}$ | 0.5 |  | [0.45, 0.55], step=0.05 | Conductance of population of leak channels |
| $g_{Na}$ | 6.7 |  | [0, 10], step=0.1 | Conductance of population of Na channels |
| $\phi$ | 0.7 |  | [0.3, 0.9], step=0.1 | Temperature scaling factor |
| $r_{NMDA}$ | 0.25 |  | [0.2, 0.3], step=0.05 | Ratio of NMDA to AMPA receptors |
| $t_{scale}$ | 1 |  | [0.1, 1], step=0.001 | Time scale factor |
| $\tau_{K}$ | 1 |  | [1, 10], step=1 | Time constant for K relaxation time (ms) |

**Coupling Inputs**

c_glob, local_coupling

**References**

- Breakspear, M., R. Terry, J., & J. Friston, K. (2003). Modulation of excitatory synaptic coupling facilitates synchronization and complex dynamics in a nonlinear model of neuronal dynamics. *Neurocomputing*, *52–54*, 151–158. <https://doi.org/10.1016/s0925-2312(02)00740-3>
- Breakspear, M., Terry, J. R., & Friston, K. J. (2003). Modulation of excitatory synaptic coupling facilitates synchronization and complex dynamics in a biophysical model of neuronal dynamics. *Network (Bristol, England)*, *14*, 703–732. <https://doi.org/10.1088/0954-898X/14/4/305>
- Larter, R., Speelman, B., & Worth, R. M. (1999). A coupled ordinary differential equation lattice model for the simulation of epileptic seizures. *Chaos: An Interdisciplinary Journal of Nonlinear Science*, *9*(3), 795–804. <https://doi.org/10.1063/1.166453>
