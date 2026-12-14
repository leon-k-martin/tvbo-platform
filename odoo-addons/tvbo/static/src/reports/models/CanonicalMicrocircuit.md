
**CanonicalMicrocircuit**

The canonical microcircuit (CMC) neural mass model of dynamic causal modelling (DCM) for M/EEG, as implemented in SPM's spm_fx_cmc.m. One cortical source holds four populations arranged by layer, following the predictive-coding microcircuit of Bastos et al. (2012): spiny stellate cells (ss, granular layer), superficial pyramidal cells (sp, supragranular), inhibitory interneurons (ii) and deep pyramidal cells (dp, infragranular). Each population is a second-order (alpha-kernel) synaptic filter of its summed presynaptic firing, giving eight states: a voltage and its rate of change per population. Firing is a sigmoid of voltage centred so that a population at rest (voltage 0) contributes no deviation from baseline firing. Ten intrinsic connections G1-G10 couple the populations, including a self-inhibitory connection on each; the sp self-inhibition G7 is the "pyramidal self-inhibition" (inverse synaptic gain) parameter that clinical DCM studies estimate. Time is in ms; SPM integrates the same equations in seconds, so every SPM rate in s^-1 appears here divided by 1000 and every time constant keeps its SPM value in ms. The SPM sources default to no input and a zero initial state, which is a fixed point; drive the model through U or c_glob, or start it off zero. Extrinsic input from other sources enters the spiny stellate population as the forward (sp to ss) connection; SPM's three further extrinsic routes (forward sp to dp, backward dp to sp and dp to ii) and its intrinsic and extrinsic conduction delays are not part of this single-source record.

type: neural_mass; system: continuous; autonomous: True; modes: 1; state variables: 8; parameters: 16; functions: 1.

**State Equations**

$$
\begin{aligned}
\dot{x}_{1} &= x_{2} \\[0.6em]
\dot{x}_{2} &= \frac{U + c_{glob} - 2 x_{2} - G_{1} \operatorname{Sigm}{\left(x_{1} \right)} - G_{2} \operatorname{Sigm}{\left(x_{3} \right)} - G_{3} \operatorname{Sigm}{\left(x_{5} \right)} - \frac{x_{1}}{T_{1}}}{T_{1}} \\[0.6em]
\dot{x}_{3} &= x_{4} \\[0.6em]
\dot{x}_{4} &= \frac{- 2 x_{4} + G_{8} \operatorname{Sigm}{\left(x_{1} \right)} - G_{7} \operatorname{Sigm}{\left(x_{3} \right)} - \frac{x_{3}}{T_{2}}}{T_{2}} \\[0.6em]
\dot{x}_{5} &= x_{6} \\[0.6em]
\dot{x}_{6} &= \frac{- 2 x_{6} + G_{5} \operatorname{Sigm}{\left(x_{1} \right)} + G_{6} \operatorname{Sigm}{\left(x_{7} \right)} - G_{4} \operatorname{Sigm}{\left(x_{5} \right)} - \frac{x_{5}}{T_{3}}}{T_{3}} \\[0.6em]
\dot{x}_{7} &= x_{8} \\[0.6em]
\dot{x}_{8} &= \frac{- 2 x_{8} - G_{10} \operatorname{Sigm}{\left(x_{7} \right)} - G_{9} \operatorname{Sigm}{\left(x_{5} \right)} - \frac{x_{7}}{T_{4}}}{T_{4}}
\end{aligned}
$$

with

$$
\begin{aligned}
\operatorname{Sigm}{\left(v \right)} &= - \frac{1}{2} + \frac{1}{1 + e^{- R v}}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Unit | Equation | Flags | Description |
|:--------|:------------|:--------|:---------------------|:-----------------|:-------------------------------------------|
| $x_{1}$ | 0 |  | differential (order 1) | recorded | Voltage of the spiny stellate population (granular layer). |
| $x_{2}$ | 0 | $\mathrm{ms}^{-1}$ | differential (order 1) | recorded | Rate of change of the spiny stellate voltage (SPM "conductance"); receives the exogenous input U and the extrinsic forward input c_glob. |
| $x_{3}$ | 0 |  | differential (order 1) | coupling, recorded | Voltage of the superficial pyramidal population (supragranular layer); the state SPM's CMC observer reads by default (lead-field contribution J = 1) and the source of forward extrinsic output. |
| $x_{4}$ | 0 | $\mathrm{ms}^{-1}$ | differential (order 1) | recorded | Rate of change of the superficial pyramidal voltage (SPM "conductance"). |
| $x_{5}$ | 0 |  | differential (order 1) | recorded | Voltage of the inhibitory interneuron population (SPM labels this state "current"). |
| $x_{6}$ | 0 | $\mathrm{ms}^{-1}$ | differential (order 1) | recorded | Rate of change of the inhibitory interneuron state (SPM "conductance"). |
| $x_{7}$ | 0 |  | differential (order 1) | recorded | Voltage of the deep pyramidal population (infragranular layer), the source of backward extrinsic output. |
| $x_{8}$ | 0 | $\mathrm{ms}^{-1}$ | differential (order 1) | recorded | Rate of change of the deep pyramidal voltage (SPM "conductance"). |

**Parameters**

| Parameter | Value | Unit | Description |
|:--------|--------:|:--------|:-------------------------------------------|
| $G_{1}$ | 0.8 | $\mathrm{ms}^{-1}$ | Intrinsic self-inhibitory connection of the spiny stellate population. SPM default 4*200 = 800 s^-1. |
| $G_{2}$ | 0.8 | $\mathrm{ms}^{-1}$ | Intrinsic inhibitory connection from superficial pyramidal to spiny stellate cells. SPM default 4*200 = 800 s^-1. |
| $G_{3}$ | 1.6 | $\mathrm{ms}^{-1}$ | Intrinsic inhibitory connection from inhibitory interneurons to spiny stellate cells. SPM default 8*200 = 1600 s^-1. |
| $G_{4}$ | 0.8 | $\mathrm{ms}^{-1}$ | Intrinsic self-inhibitory connection of the inhibitory interneuron population. SPM default 4*200 = 800 s^-1. |
| $G_{5}$ | 0.8 | $\mathrm{ms}^{-1}$ | Intrinsic excitatory connection from spiny stellate cells to inhibitory interneurons. SPM default 4*200 = 800 s^-1. |
| $G_{6}$ | 0.4 | $\mathrm{ms}^{-1}$ | Intrinsic excitatory connection from deep pyramidal cells to inhibitory interneurons. SPM default 2*200 = 400 s^-1. |
| $G_{7}$ | 0.8 | $\mathrm{ms}^{-1}$ | Intrinsic self-inhibitory connection of the superficial pyramidal population, the inverse of its synaptic gain; the first free intrinsic parameter in SPM (P.G(:,1)) and the one SPM lets deep-pyramidal depolarisation modulate. SPM default 4*200 = 800 s^-1. |
| $G_{8}$ | 0.8 | $\mathrm{ms}^{-1}$ | Intrinsic excitatory connection from spiny stellate to superficial pyramidal cells. SPM default 4*200 = 800 s^-1. |
| $G_{9}$ | 0.4 | $\mathrm{ms}^{-1}$ | Intrinsic inhibitory connection from inhibitory interneurons to deep pyramidal cells. SPM default 2*200 = 400 s^-1. |
| $G_{10}$ | 0.2 | $\mathrm{ms}^{-1}$ | Intrinsic self-inhibitory connection of the deep pyramidal population. SPM default 1*200 = 200 s^-1. |
| $T_{1}$ | 2 | $\mathrm{ms}$ | Synaptic time constant of the spiny stellate population. |
| $T_{2}$ | 2 | $\mathrm{ms}$ | Synaptic time constant of the superficial pyramidal population. |
| $T_{3}$ | 16 | $\mathrm{ms}$ | Synaptic time constant of the inhibitory interneuron population. |
| $T_{4}$ | 28 | $\mathrm{ms}$ | Synaptic time constant of the deep pyramidal population. |
| $R$ | 0.6667 |  | Slope (gain) of the sigmoid activation function that maps a population's voltage to its firing; SPM scales it by exp(P.S) with prior mean P.S = 0. |
| $U$ | 0 | $\mathrm{ms}^{-1}$ | Constant exogenous drive to the spiny stellate population, in the same units as the intrinsic terms. SPM forms it as C*u*32 (exogenous) or u*512 (endogenous) in s^-1 and defaults to no input. |

**Coupling Inputs**

| Input | Description |
|:--------|:-------------------------------------------|
| c_glob | Summed extrinsic forward input to the spiny stellate population, A1*Sigm(x3) of the afferent sources in SPM (sp -> ss, default strength 200 s^-1 = 0.2 per_ms, halved for reciprocal pairs); pair it with a coupling function that applies Sigm to the presynaptic superficial pyramidal voltage x3. |

**References**

- Bastos, A. M., Usrey, W. M., Adams, R. A., Mangun, G. R., Fries, P., & Friston, K. J. (2012). Canonical Microcircuits for Predictive Coding. *Neuron*, *76*(4), 695–711. <https://doi.org/10.1016/j.neuron.2012.10.038>
