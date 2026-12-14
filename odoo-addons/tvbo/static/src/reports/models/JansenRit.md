
**JansenRit**

The Jansen-Rit is a neurophysiologically-inspired neural mass model of a cortical column (or area), developed to simulate the electrical brain activity, i.e., the electroencephalogram (EEG), and evoked-potentials (EPs; Jansen et al., 1993; Jansen & Rit, 1995). It is a 6-dimensional, non-linear, model describing the local average states of three interconnected neural populations: pyramidal cells (PCs), excitatory and inhibitory interneurons (EINs and IINs), interacting through positive and negative feedback loops. The main output of the model is the average membrane potential of the pyramidal cell population, as the sum of the potential of these cells is thought to be the source of the potential recorded in the EEG.

type: neural_mass; system: continuous; autonomous: True; modes: 1; state variables: 6; parameters: 13; derived variables: 3.

**State Equations**

$$
\begin{aligned}
\dot{y}_{0} &= y_{3} \\
\dot{y}_{1} &= y_{4} \\
\dot{y}_{2} &= y_{5} \\
\dot{y}_{3} &= - y_{0} a^{2} - 2 a y_{3} + A a \sigma_{y1 y2} \\
\dot{y}_{4} &= - y_{1} a^{2} - 2 a y_{4} + A a \left(c_{glob} + \mu + c_{local} \left(y_{1} - y_{2}\right) + J a_{2} \sigma_{y0 1}\right) \\
\dot{y}_{5} &= - y_{2} b^{2} - 2 b y_{5} + B J a_{4} b \sigma_{y0 3}
\end{aligned}
$$

where

$$
\begin{aligned}
\sigma_{y0 1} &= \frac{2 \nu_{max}}{1 + e^{r \left(v_{0} - J a_{1} y_{0}\right)}} \\[0.6em]
\sigma_{y0 3} &= \frac{2 \nu_{max}}{1 + e^{r \left(v_{0} - J a_{3} y_{0}\right)}} \\[0.6em]
\sigma_{y1 y2} &= \frac{2 \nu_{max}}{1 + e^{r \left(v_{0} + y_{2} - y_{1}\right)}}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:---------------------|:----------------|:-----------------|:-------------------------------------------|
| $y_{0}$ | 0.1 | differential (order 1) | [-1, 1] | recorded | First state-variable of the first Jansen-Rit population |
| $y_{1}$ | 0.1 | differential (order 1) | [-500, 500] | coupling, recorded | First state-variable of the second Jansen-Rit population (EINs) |
| $y_{2}$ | 0.1 | differential (order 1) | [-50, 50] | coupling, recorded | First state-variable of the third Jansen-Rit population (IINs) |
| $y_{3}$ | 0.1 | differential (order 1) | [-6, 6] | recorded | Second state-variable of the first Jansen-Rit population (excitatory PCs) |
| $y_{4}$ | 0.1 | differential (order 1) | [-20, 20] | recorded | Second state-variable of the second excitatory Jansen-Rit population (excitatory EINs) |
| $y_{5}$ | 0.1 | differential (order 1) | [-500, 500] | recorded | Second state-variable of the third (inhibitory) Jansen-Rit population (IINs) |

**Parameters**

| Parameter | Value | Unit | Domain / sampling | Description |
|:--------|--------:|:--------|:--------------------------|:-------------------------------------------|
| $A$ | 3.25 | $\mathrm{mV}$ | [2.6, 9.75], step=0.05 | Maximum amplitude of EPSP [mV] |
| $B$ | 22 | $\mathrm{mV}$ | [17.6, 110], step=0.2 | Maximum amplitude of IPSP [mV] |
| $J$ | 135 |  | [65, 1350], step=1 | Average number of synapses between three neuronal populations of the model |
| $a_{1}$ | 1 |  | [0.5, 1.5], step=0.1 | Average probability constant of the number of synapses made by the pyramidal cells to the dendrites of the excitatory interneurons  (feedback excitatory loop) |
| $a_{2}$ | 0.8 |  | [0.4, 1.2], step=0.1 | Average probability constant of the number of synapses made by the EINs to the dendrites of the PCs |
| $a_{3}$ | 0.25 |  | [0.125, 0.375], step=0.005 | Average probability constant of the number of synapses made by the PCs to the dendrites of the IINs |
| $a_{4}$ | 0.25 |  | [0.125, 0.375], step=0.005 | Average probability constant of the number of synapses made by the IINs to the dendrites of the PCs |
| $a$ | 0.1 | $\mathrm{ms}^{-1}$ | [0.05, 0.15], step=0.01 | Reciprocal of the time constant of passive membrane and all other spatially distributed delays in the dendritic network. Also called average synaptic time constant. |
| $b$ | 0.05 | $\mathrm{ms}^{-1}$ | [0.025, 0.075], step=0.005 | Rate constant of the inhibitory post-synaptic potential (IPSP) |
| $\mu$ | 0.22 | $\mathrm{ms}^{-1}$ | [0, 0.22], step=0.01 | Mean excitatory external input to the derivative of the state-variable y4_JR (PCs) represented by a pulse density, that consists of activity originating from adjacent and more distant cortical columns, as well as from subcortical structures (e |
| $\nu_{max}$ | 0.0025 | $\mathrm{ms}^{-1}$ | [0.0013, 0.0037], step=1e-5 | Asymptotic of the sigmoid function Sigm_JR corresponds to the maximum firing rate of the neural populations |
| $r$ | 0.56 | $\mathrm{mV}^{-1}$ | [0.28, 0.84], step=0.01 | Steepness (or gain) parameter of the sigmoid function Sigm_JR |
| $v_{0}$ | 5.52 | $\mathrm{mV}$ | [3.12, 6], step=0.02 | Average firing threshold (PSP) for which half of the firing rate is achieved |

**Coupling Inputs**

c_glob, local_coupling

**References**

- Jansen, B. H., & Rit, V. G. (1995). Electroencephalogram and visual evoked potential generation in a mathematical model of coupled cortical columns. *Biological Cybernetics*, *73*(4), 357–366. <https://doi.org/10.1007/bf00199471>
- Jansen, B. H., Zouridakis, G., & Brandt, M. E. (1993). A neurophysiologically-based mathematical model of flash visual evoked potentials. *Biological Cybernetics*, *68*(3), 275–283. <https://doi.org/10.1007/bf00224863>
