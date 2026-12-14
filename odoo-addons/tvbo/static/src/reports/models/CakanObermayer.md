
**CakanObermayer**

Adaptive linear-nonlinear (aLN) mean-field model of a network of adaptive exponential integrate-and-fire (AdEx) neurons, comprising one excitatory (E) and one inhibitory (I) population. Originally developed by Augustin, Ladenbauer, Liebe & Obermayer (2017) and used as the whole-brain mean-field in neurolib by Cakan, Jajcay & Obermayer (2021). The legacy tvb-o.owl ontology referred to this model by the short name ``Cortical`` (suffix ``_CO``); ``iri`` is preserved for backward ontology mapping while ``name`` reflects the canonical attribution. Defaults are taken verbatim from ``neurolib/models/aln/loadDefaultParams.py``. Note that the full aLN dynamics require a precomputed transfer-function lookup table (``aln-precalc/quantities_cascade.h5``) that maps the filtered mean input ``mu`` and the membrane-potential standard deviation ``sigma`` to a steady-state firing rate. The state-variable equations below are the structural filtered-mean-input scaffold; the nonlinear transfer function ``r_E = Phi(mu_E, sigma_E)`` cannot be expressed in YAML and is therefore approximated as a sigmoid for backend code generation.

type: neural_mass; system: continuous; autonomous: True; modes: 1; state variables: 3; parameters: 20; derived variables: 2.

**State Equations**

$$
\begin{aligned}
\dot{\mu}_{se} &= \frac{c_{glob} + \mu_{E} - \mu_{se} + J_{EE} r_{E} + J_{EI} r_{I} - \frac{I_{A var}}{C}}{\tau_{se}} \\[0.6em]
\dot{\mu}_{si} &= \frac{\mu_{I} - \mu_{si} + J_{IE} r_{E} + J_{II} r_{I}}{\tau_{si}} \\[0.6em]
\dot{I}_{A var} &= \frac{- I_{A var} + I_{A} \left(\mu_{se} - E_{A}\right)}{\tau_{A}}
\end{aligned}
$$

where

$$
\begin{aligned}
r_{E} &= \frac{r_{max}}{1 + e^{- k_{\phi} \left(\mu_{se} - \mu_{th}\right)}} \\[0.6em]
r_{I} &= \frac{r_{max}}{1 + e^{- k_{\phi} \left(\mu_{si} - \mu_{th}\right)}}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Unit | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:--------|:---------------------|:----------------|:-----------------|:-------------------------------------------|
| $\mu_{se}$ | 0 | $\frac{\mathrm{mV}}{\mathrm{ms}}$ | differential (order 1) | [-5, 5] | coupling, recorded | Filtered mean synaptic input current to the excitatory population. |
| $\mu_{si}$ | 0 | $\frac{\mathrm{mV}}{\mathrm{ms}}$ | differential (order 1) | [-5, 5] |  | Filtered mean synaptic input current to the inhibitory population. |
| $I_{A var}$ | 0 | $\mathrm{pA}$ | differential (order 1) | [0, 500] |  | Adaptation current. |

**Parameters**

| Parameter | Value | Unit | Domain / sampling | Description |
|:--------|--------:|:--------|:---------------------|:-------------------------------------------|
| $C$ | 200 | $\mathrm{pF}$ | [50, 500], step=1 | Membrane capacitance of a single AdEx neuron. |
| $E_{L}$ | -65 | $\mathrm{mV}$ | [-90, -50], step=1 | Leak reversal potential of a single AdEx neuron. |
| $E_{A}$ | -80 | $\mathrm{mV}$ | [-100, -50], step=1 | Reversal potential of the adaptation current. |
| $I_{A}$ | 0 | $\mathrm{nS}$ | [0, 50], step=0.1 | Subthreshold adaptation conductance amplitude (a in AdEx). |
| $J_{EE}$ | 2.43 | $\frac{\mathrm{mV}}{\mathrm{ms}}$ | [0, 10], step=0.01 | Maximum excitatory-to-excitatory PSC amplitude (Jee_max in neurolib). |
| $J_{EI}$ | -3.3 | $\frac{\mathrm{mV}}{\mathrm{ms}}$ | [-10, 0], step=0.01 | Maximum inhibitory-to-excitatory PSC amplitude (Jei_max in neurolib, signed negative). |
| $J_{IE}$ | 2.6 | $\frac{\mathrm{mV}}{\mathrm{ms}}$ | [0, 10], step=0.01 | Maximum excitatory-to-inhibitory PSC amplitude (Jie_max in neurolib). |
| $J_{II}$ | -1.64 | $\frac{\mathrm{mV}}{\mathrm{ms}}$ | [-10, 0], step=0.01 | Maximum inhibitory-to-inhibitory PSC amplitude (Jii_max in neurolib, signed negative). |
| $\mu_{E}$ | 0.4 | $\frac{\mathrm{mV}}{\mathrm{ms}}$ | [-2, 5], step=0.01 | Mean external input current to the excitatory population (mue_ext_mean). |
| $\mu_{I}$ | 0.3 | $\frac{\mathrm{mV}}{\mathrm{ms}}$ | [-2, 5], step=0.01 | Mean external input current to the inhibitory population (mui_ext_mean). |
| $s_{EE}$ | 1.5 | $\frac{\mathrm{mV}}{\mathrm{ms}}$ | [0.1, 5], step=0.1 | Standard deviation of the random-coupling-driven membrane-potential fluctuations entering the E->E channel (sigmae_ext component). |
| $s_{EI}$ | 1.5 | $\frac{\mathrm{mV}}{\mathrm{ms}}$ | [0.1, 5], step=0.1 | Standard deviation of the random-coupling-driven membrane-potential fluctuations entering the I->E channel. |
| $s_{IE}$ | 1.5 | $\frac{\mathrm{mV}}{\mathrm{ms}}$ | [0.1, 5], step=0.1 | Standard deviation of the random-coupling-driven membrane-potential fluctuations entering the E->I channel. |
| $s_{II}$ | 1.5 | $\frac{\mathrm{mV}}{\mathrm{ms}}$ | [0.1, 5], step=0.1 | Standard deviation of the random-coupling-driven membrane-potential fluctuations entering the I->I channel. |
| $\tau_{se}$ | 2 | $\mathrm{ms}$ | [0.1, 20], step=0.1 | Synaptic time constant of excitatory PSCs (E->E and E->I). |
| $\tau_{si}$ | 5 | $\mathrm{ms}$ | [0.1, 20], step=0.1 | Synaptic time constant of inhibitory PSCs (I->E and I->I). |
| $\tau_{A}$ | 200 | $\mathrm{ms}$ | [10, 1000], step=1 | Time constant of the adaptation current. |
| $r_{max}$ | 0.2 | $\mathrm{ms}^{-1}$ | [0.001, 1], step=0.001 | Asymptotic firing rate used in the sigmoid surrogate for the aLN transfer function (sigmoid stand-in for the precomputed lookup table). |
| $\mu_{th}$ | 1 | $\frac{\mathrm{mV}}{\mathrm{ms}}$ | [-5, 5], step=0.01 | Half-maximum input of the sigmoid transfer-function surrogate. |
| $k_{\phi}$ | 1 |  | [0.01, 10], step=0.01 | Steepness of the sigmoid transfer-function surrogate. |

**Coupling Inputs**

c_glob

**References**

- Citation key 'Augustin2017' not found.
- Citation key 'Cakan2021' not found.
