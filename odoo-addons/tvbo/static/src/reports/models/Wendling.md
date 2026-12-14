
**Wendling**

Lumped-parameter model of a hippocampal (CA1) neuronal population that extends the Jansen-Rit model with a fourth subpopulation of fast somatic-projecting GABA_A interneurons (Wendling et al., 2002). Four subpopulations interact through excitatory, slow dendritic inhibitory and fast somatic inhibitory feedback loops: pyramidal cells, excitatory interneurons, slow dendritic-projecting GABA_A interneurons, and fast somatic-projecting GABA_A interneurons, which also receive inhibition from the slow ones. Each loop is a second-order linear pulse-to-wave filter followed by the sigmoid wave-to-pulse function. The three synaptic gains A (excitation), B (slow dendritic inhibition) and G (fast somatic inhibition) move the model between background activity and spikes; the original standard set of Wendling et al. (2002, Table 1, p. 1503) is A 3.25 mV, B 22 mV, G 10 mV, g 500 s^-1 and C5 = 0.3C (see C5). For the parameter set of Wendling & Chauvel (2008), whose C5 = 0.1C the defaults here share, Touboul & Faugeras (2009, Sect. 5.3) find for most A a single stable focus in the region of (A, B, G) where Wendling & Chauvel place the fast activity, which there is the noise input moving the state around that focus, low in amplitude and broad in spectrum; deterministic fast cycles exist only for a narrow range of intermediate A (Touboul & Faugeras 2009, Fig. 23). The model output is the pyramidal membrane potential y1 - y2 - y3. Equations follow Cai et al. (2024, Sect. 2.3) and Carvalho et al. (2021, Materials and methods); default values follow Cai et al. (2024, Supplementary Table 1) and Wendling et al. (2005, Table 1), converted from s^-1 to ms^-1. The network input enters the pyramidal sigmoid as in Cai et al. (2024), driven by the delayed y1 of connected nodes.

type: neural_mass; system: continuous; autonomous: True; modes: 1; state variables: 10; parameters: 11; derived variables: 1; derived parameters: 7; functions: 1.

**State Equations**

$$
\begin{aligned}
\dot{y}_{0} &= y_{5} \\
\dot{y}_{1} &= y_{6} \\
\dot{y}_{2} &= y_{7} \\
\dot{y}_{3} &= y_{8} \\
\dot{y}_{4} &= y_{9} \\
\dot{y}_{5} &= - y_{0} a^{2} - 2 a y_{5} + A a \operatorname{Sigm}{\left(c_{glob} + y_{1} - y_{2} - y_{3} \right)} \\
\dot{y}_{6} &= - y_{1} a^{2} - 2 a y_{6} + A a \left(p + C_{2} \operatorname{Sigm}{\left(C_{1} y_{0} \right)}\right) \\
\dot{y}_{7} &= - y_{2} b^{2} - 2 b y_{7} + B C_{4} b \operatorname{Sigm}{\left(C_{3} y_{0} \right)} \\
\dot{y}_{8} &= - y_{3} g^{2} - 2 g y_{8} + C_{7} G g \operatorname{Sigm}{\left(C_{5} y_{0} - C_{6} y_{4} \right)} \\
\dot{y}_{9} &= - y_{4} b^{2} - 2 b y_{9} + B b \operatorname{Sigm}{\left(C_{3} y_{0} \right)}
\end{aligned}
$$

where

$$
\begin{aligned}
lfp &= y_{1} - y_{2} - y_{3}
\end{aligned}
$$

with

$$
\begin{aligned}
\operatorname{Sigm}{\left(v \right)} &= \frac{2 e_{0}}{1 + e^{r \left(v_{0} - v\right)}}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Unit | Equation | Flags | Description |
|:--------|:------------|:--------|:---------------------|:-----------------|:-------------------------------------------|
| $y_{0}$ | 0 | $\mathrm{mV}$ | differential (order 1) | recorded | Output of the pyramidal cells' excitatory pulse-to-wave filter, the PSP that drives all three interneuron populations. |
| $y_{1}$ | 0 | $\mathrm{mV}$ | differential (order 1) | coupling, recorded | Excitatory postsynaptic potential on the pyramidal cells from the excitatory interneurons and the afferent input p; transmitted to connected nodes. |
| $y_{2}$ | 0 | $\mathrm{mV}$ | differential (order 1) | recorded | Slow dendritic GABA_A inhibitory postsynaptic potential on the pyramidal cells. |
| $y_{3}$ | 0 | $\mathrm{mV}$ | differential (order 1) | recorded | Fast somatic GABA_A inhibitory postsynaptic potential on the pyramidal cells. |
| $y_{4}$ | 0 | $\mathrm{mV}$ | differential (order 1) | recorded | Slow inhibitory postsynaptic potential that the slow dendritic interneurons exert on the fast somatic interneurons. |
| $y_{5}$ | 0 | $\frac{\mathrm{mV}}{\mathrm{ms}}$ | differential (order 1) | recorded |  |
| $y_{6}$ | 0 | $\frac{\mathrm{mV}}{\mathrm{ms}}$ | differential (order 1) | recorded |  |
| $y_{7}$ | 0 | $\frac{\mathrm{mV}}{\mathrm{ms}}$ | differential (order 1) | recorded |  |
| $y_{8}$ | 0 | $\frac{\mathrm{mV}}{\mathrm{ms}}$ | differential (order 1) | recorded |  |
| $y_{9}$ | 0 | $\frac{\mathrm{mV}}{\mathrm{ms}}$ | differential (order 1) | recorded |  |

**Parameters**

| Parameter | Value | Unit | Domain / sampling | Description |
|:--------|--------:|:--------|:----------------|:-------------------------------------------|
| $A$ | 4 | $\mathrm{mV}$ | [2.5, 7] | Average excitatory synaptic gain (EXC); amplitude of the excitatory PSP impulse response. Domain is the genetic-algorithm search range of Cai et al. (2024, Table 2). |
| $B$ | 40 | $\mathrm{mV}$ | [0, 50] | Average slow dendritic inhibitory synaptic gain (SDI, GABA_A slow); amplitude of the slow IPSP impulse response. Domain is the genetic-algorithm search range of Cai et al. (2024, Table 2). |
| $G$ | 20 | $\mathrm{mV}$ | [0, 30] | Average fast somatic inhibitory synaptic gain (FSI, GABA_A fast); amplitude of the fast IPSP impulse response. Domain is the genetic-algorithm search range of Cai et al. (2024, Table 2). |
| $a$ | 0.1 | $\mathrm{ms}^{-1}$ |  | Reciprocal of the dendritic average time constant in the excitatory feedback loop (100 s^-1). |
| $b$ | 0.05 | $\mathrm{ms}^{-1}$ |  | Reciprocal of the dendritic average time constant in the slow feedback inhibitory loop (50 s^-1). |
| $g$ | 0.35 | $\mathrm{ms}^{-1}$ |  | Reciprocal of the somatic average time constant in the fast feedback inhibitory loop (350 s^-1). |
| $C$ | 135 |  |  | Average number of synaptic contacts that scales the connectivity constants C1 to C7. |
| $v_{0}$ | 6 | $\mathrm{mV}$ |  | Average membrane potential at which the sigmoid reaches half its maximum firing rate. |
| $e_{0}$ | 0.0025 | $\mathrm{ms}^{-1}$ |  | Half of the maximum firing rate of the sigmoid (2.5 s^-1). |
| $r$ | 0.56 | $\mathrm{mV}^{-1}$ |  | Steepness of the sigmoid wave-to-pulse function. |
| $p$ | 0.09 | $\mathrm{ms}^{-1}$ |  | Mean afferent pulse density to the excitatory input of the pyramidal cells (90 pulses/s). The sources draw p(t) as Gaussian white noise with mean 90 pulses/s and standard deviation 30 pulses/s; the record carries the mean, and an experiment adds the fluctuation as additive noise on y6. |

**Coupling Inputs**

| Input | Description |
|:--------|:-------------------------------------------|
| c_glob | Long-range input added to the pyramidal membrane potential inside the pyramidal sigmoid, the sum over connected nodes of the coupling weight times their delayed y1 (Cai et al., 2024). |

**Derived Parameters**

$$
\begin{aligned}
C_{1} &= C \\
C_{2} &= 0.8 C \\
C_{3} &= 0.25 C \\
C_{4} &= 0.25 C \\
C_{5} &= 0.1 C \\
C_{6} &= 0.1 C \\
C_{7} &= 0.8 C
\end{aligned}
$$

**References**

- Cai, T., Lin, Y., Wang, G., & Luo, J. (2024). Predicting radiofrequency thermocoagulation surgical outcomes in refractory focal epilepsy patients using functional coupled neural mass model. *Frontiers in Neurology*, *15*, 1402004. <https://doi.org/10.3389/fneur.2024.1402004>
- Carvalho, V. R., Moraes, M. F. D., Cash, S. S., & Mendes, E. M. A. M. (2021). Active probing to highlight approaching transitions to ictal states in coupled neural mass models. *PLOS Computational Biology*, *17*(1), e1008377. <https://doi.org/10.1371/journal.pcbi.1008377>
- Touboul, J., & Faugeras, O. (2009). Codimension Two Bifurcations and Rythms in Neural Mass Models. <https://doi.org/10.48550/arXiv.0907.2718>
- Wendling, F., & Chauvel, P. (2008). Transition to Ictal Activity in Temporal Lobe Epilepsy: Insights from Macroscopic Models. *Computational Neuroscience in Epilepsy*, 356–386. <https://doi.org/10.1016/B978-012373649-9.50026-0>
- Wendling, F., Bartolomei, F., Bellanger, J. J., & Chauvel, P. (2002). Epileptic fast activity can be explained by a model of impaired GABAergic dendritic inhibition. *European Journal of Neuroscience*, *15*(9), 1499–1508. <https://doi.org/10.1046/j.1460-9568.2002.01985.x>
- Wendling, F., Hernandez, A., Bellanger, J.-J., Chauvel, P., & Bartolomei, F. (2005). Interictal to ictal transition in human temporal lobe epilepsy: insights from a computational model of intracerebral EEG. *Journal of Clinical Neurophysiology*, *22*(5), 343–356.
