
**ZerlautAdaptationFirstOrder**

type: mean_field; system: continuous; autonomous: True; modes: 1; state variables: 5; parameters: 58; derived variables: 36.

**State Equations**

$$
\begin{aligned}
\dot{E} &= \frac{f_{out e} - E}{T} \\[0.6em]
\dot{I} &= \frac{f_{out i} - I}{T} \\[0.6em]
\dot{W}_{e} &= E b_{e} - \frac{W_{e}}{\tau_{w e}} + \frac{a_{e} \left(\mu_{V e} - E_{L e}\right)}{\tau_{w e}} \\[0.6em]
\dot{W}_{i} &= I b_{i} - \frac{W_{i}}{\tau_{w i}} + \frac{a_{i} \left(\mu_{V i} - E_{L i}\right)}{\tau_{w i}} \\[0.6em]
\dot{ou}_{drift} &= - \frac{ou_{drift}}{\tau_{OU}}
\end{aligned}
$$

where

$$
\begin{aligned}
lc_{E} &= E c_{local} \\[0.6em]
lc_{I} &= I c_{local} \\[0.6em]
Fe_{ext} &= \begin{cases} 0 & \text{for}\: K_{ext e} \left(c_{glob} + lc_{E} + ou_{drift} weight_{noise}\right) < 0 \\c_{glob} + lc_{E} + ou_{drift} weight_{noise} & \text{otherwise} \end{cases} \\[0.6em]
Fi_{ext} &= lc_{I} \\[0.6em]
fe_{e} &= K_{ext e} \left(Fe_{ext} + external_{input ex ex}\right) + N_{tot} p_{connect e} \left(1 - g\right) \left(\frac{1}{1000000} + E\right) \\[0.6em]
fe_{i} &= K_{ext e} \left(Fe_{ext} + external_{input in ex}\right) + N_{tot} p_{connect e} \left(1 - g\right) \left(\frac{1}{1000000} + E\right) \\[0.6em]
fi_{e} &= K_{ext i} \left(Fi_{ext} + external_{input ex in}\right) + N_{tot} g p_{connect i} \left(\frac{1}{1000000} + I\right) \\[0.6em]
fi_{i} &= K_{ext i} \left(Fi_{ext} + external_{input in in}\right) + N_{tot} g p_{connect i} \left(\frac{1}{1000000} + I\right) \\[0.6em]
\mu_{Ge e} &= Q_{e} fe_{e} \tau_{e} \\[0.6em]
\mu_{Ge i} &= Q_{e} fe_{i} \tau_{e} \\[0.6em]
\mu_{Gi e} &= Q_{i} fi_{e} \tau_{i} \\[0.6em]
\mu_{Gi i} &= Q_{i} fi_{i} \tau_{i} \\[0.6em]
\mu_{G e} &= g_{L} + \mu_{Ge e} + \mu_{Gi e} \\[0.6em]
\mu_{G i} &= g_{L} + \mu_{Ge i} + \mu_{Gi i} \\[0.6em]
T_{m e} &= \frac{C_{m}}{\mu_{G e}} \\[0.6em]
T_{m i} &= \frac{C_{m}}{\mu_{G i}} \\[0.6em]
\mu_{V e} &= \frac{- W_{e} + E_{L e} g_{L} + E_{e} \mu_{Ge e} + E_{i} \mu_{Gi e}}{\mu_{G e}} \\[0.6em]
\mu_{V i} &= \frac{- W_{i} + E_{L i} g_{L} + E_{e} \mu_{Ge i} + E_{i} \mu_{Gi i}}{\mu_{G i}} \\[0.6em]
U_{e e} &= \frac{Q_{e} \left(E_{e} - \mu_{V e}\right)}{\mu_{G e}} \\[0.6em]
U_{e i} &= \frac{Q_{e} \left(E_{e} - \mu_{V i}\right)}{\mu_{G i}} \\[0.6em]
U_{i e} &= \frac{Q_{i} \left(E_{i} - \mu_{V e}\right)}{\mu_{G e}} \\[0.6em]
U_{i i} &= \frac{Q_{i} \left(E_{i} - \mu_{V i}\right)}{\mu_{G i}} \\[0.6em]
V_{e} &= \frac{\mu_{V e} - muV_{0}}{DmuV_{0}} \\[0.6em]
V_{i} &= \frac{\mu_{V i} - muV_{0}}{DmuV_{0}} \\[0.6em]
T_{V e} &= \frac{fe_{e} U_{e e}^{2} \tau_{e}^{2} + fi_{e} U_{i e}^{2} \tau_{i}^{2}}{\frac{fe_{e} U_{e e}^{2} \tau_{e}^{2}}{T_{m e} + \tau_{e}} + \frac{fi_{e} U_{i e}^{2} \tau_{i}^{2}}{T_{m e} + \tau_{i}}} \\[0.6em]
T_{V i} &= \frac{fe_{i} U_{e i}^{2} \tau_{e}^{2} + fi_{i} U_{i i}^{2} \tau_{i}^{2}}{\frac{fe_{i} U_{e i}^{2} \tau_{e}^{2}}{T_{m i} + \tau_{e}} + \frac{fi_{i} U_{i i}^{2} \tau_{i}^{2}}{T_{m i} + \tau_{i}}} \\[0.6em]
\sigma_{V e} &= \sqrt{\frac{fe_{e} U_{e e}^{2} \tau_{e}^{2}}{2 T_{m e} + 2 \tau_{e}} + \frac{fi_{e} U_{i e}^{2} \tau_{i}^{2}}{2 T_{m e} + 2 \tau_{i}}} \\[0.6em]
\sigma_{V i} &= \sqrt{\frac{fe_{i} U_{e i}^{2} \tau_{e}^{2}}{2 T_{m i} + 2 \tau_{e}} + \frac{fi_{i} U_{i i}^{2} \tau_{i}^{2}}{2 T_{m i} + 2 \tau_{i}}} \\[0.6em]
S_{norm e} &= \frac{\sigma_{V e} - sV_{0}}{DsV_{0}} \\[0.6em]
S_{norm i} &= \frac{\sigma_{V i} - sV_{0}}{DsV_{0}} \\[0.6em]
T_{e} &= \frac{- TvN_{0} + \frac{T_{V e} g_{L}}{C_{m}}}{DTvN_{0}} \\[0.6em]
T_{i} &= \frac{- TvN_{0} + \frac{T_{V i} g_{L}}{C_{m}}}{DTvN_{0}} \\[0.6em]
V_{thre e} &= 1000 P_{0 e} + 1000 P_{1 e} V_{e} + 1000 P_{2 e} S_{norm e} + 1000 P_{3 e} T_{e} + 1000 P_{4 e} V_{e}^{2} + 1000 P_{5 e} S_{norm e}^{2} + 1000 P_{6 e} T_{e}^{2} + 1000 P_{7 e} S_{norm e} V_{e} + 1000 P_{8 e} T_{e} V_{e} + 1000 P_{9 e} S_{norm e} T_{e} \\[0.6em]
V_{thre i} &= 1000 P_{0 i} + 1000 P_{1 i} V_{i} + 1000 P_{2 i} S_{norm i} + 1000 P_{3 i} T_{i} + 1000 P_{4 i} V_{i}^{2} + 1000 P_{5 i} S_{norm i}^{2} + 1000 P_{6 i} T_{i}^{2} + 1000 P_{7 i} S_{norm i} V_{i} + 1000 P_{8 i} T_{i} V_{i} + 1000 P_{9 i} S_{norm i} T_{i} \\[0.6em]
f_{out e} &= \frac{\operatorname{erfc}{\left(\frac{\sqrt{2} \left(V_{thre e} - \mu_{V e}\right)}{2 \sigma_{V e}} \right)}}{2 T_{V e}} \\[0.6em]
f_{out i} &= \frac{\operatorname{erfc}{\left(\frac{\sqrt{2} \left(V_{thre i} - \mu_{V i}\right)}{2 \sigma_{V i}} \right)}}{2 T_{V i}}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:---------------------|:-------------------------------------------|:-----------------|:------------------------------------------|
| $E$ | 0.1 | differential (order 1) | [0, inf]; enforce=clamp; Uniform [0.001, 0.25] axis=space | coupling, recorded | Firing rate of excitatory population in KHz |
| $I$ | 0.1 | differential (order 1) | [0, inf]; enforce=clamp; Uniform [0.001, 0.25] axis=space | recorded | Firing rate of inhibitory population in KHz |
| $W_{e}$ | 0.1 | differential (order 1) | [0, 200] | recorded | Level of adaptation of excitatory in pA |
| $W_{i}$ | 0.1 | differential (order 1) | [0, 0] | recorded | Level of adaptation of inhibitory in pA |
| $ou_{drift}$ | 0.1 | differential (order 1) | [0, 0] | recorded |  |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:------------------|--------:|:-----------------------|:-------------------------------------------|
| $C_{m}$ | 200 | [10, 500], step=10 | membrane capacitance [pF] |
| $DTvN_{0}$ | 1 |  | Normalization factors page 48 after the equation 4 from [ZD_2018] |
| $DmuV_{0}$ | 10 |  | Normalization factors page 48 after the equation 4 from [ZD_2018] |
| $DsV_{0}$ | 6 |  | Normalization factors page 48 after the equation 4 from [ZD_2018] |
| $E_{L e}$ | -65 | [-90, -60], step=0.1 | leak reversal potential for excitatory [mV] |
| $E_{L i}$ | -65 | [-90, -60], step=0.1 | leak reversal potential for inhibitory [mV] |
| $E_{e}$ | 0 | [-20, 20], step=0.01 | excitatory reversal potential [mV] |
| $E_{i}$ | -80 | [-100, -60], step=1 | inhibitory reversal potential [mV] |
| $K_{ext e}$ | 400 | [0, 10000], step=1 | Number of excitatory connexions from external population |
| $K_{ext i}$ | 0 | [0, 10000], step=1 | Number of inhibitory connexions from external population |
| $N_{tot}$ | 10000 | [1000, 50000], step=1000 | cell number |
| $P_{0 e}$ | -0.0498 |  | Polynome of excitatory phenomenological threshold (order 9) |
| $P_{0 i}$ | -0.0515 |  | Polynome of inhibitory phenomenological threshold (order 9) |
| $P_{1 e}$ | 0.0051 |  | Polynome of excitatory phenomenological threshold (order 9) |
| $P_{1 i}$ | 0.004 |  | Polynome of inhibitory phenomenological threshold (order 9) |
| $P_{2 e}$ | -0.0235 |  | Polynome of excitatory phenomenological threshold (order 9) |
| $P_{2 i}$ | -0.0084 |  | Polynome of inhibitory phenomenological threshold (order 9) |
| $P_{3 e}$ | 0.0023 |  | Polynome of excitatory phenomenological threshold (order 9) |
| $P_{3 i}$ | 0.0002 |  | Polynome of inhibitory phenomenological threshold (order 9) |
| $P_{4 e}$ | -0.0004 |  | Polynome of excitatory phenomenological threshold (order 9) |
| $P_{4 i}$ | -0.0005 |  | Polynome of inhibitory phenomenological threshold (order 9) |
| $P_{5 e}$ | 0.0105 |  | Polynome of excitatory phenomenological threshold (order 9) |
| $P_{5 i}$ | 0.0014 |  | Polynome of inhibitory phenomenological threshold (order 9) |
| $P_{6 e}$ | -0.0366 |  | Polynome of excitatory phenomenological threshold (order 9) |
| $P_{6 i}$ | -0.0147 |  | Polynome of inhibitory phenomenological threshold (order 9) |
| $P_{7 e}$ | 0.0074 |  | Polynome of excitatory phenomenological threshold (order 9) |
| $P_{7 i}$ | 0.0045 |  | Polynome of inhibitory phenomenological threshold (order 9) |
| $P_{8 e}$ | 0.0013 |  | Polynome of excitatory phenomenological threshold (order 9) |
| $P_{8 i}$ | 0.0028 |  | Polynome of inhibitory phenomenological threshold (order 9) |
| $P_{9 e}$ | -0.0407 |  | Polynome of excitatory phenomenological threshold (order 9) |
| $P_{9 i}$ | -0.0154 |  | Polynome of inhibitory phenomenological threshold (order 9) |
| $P_{e}$ | -0.0498 |  | Polynome of excitatory phenomenological threshold (order 9) |
| $P_{i}$ | -0.0515 |  | Polynome of inhibitory phenomenological threshold (order 9) |
| $Q_{e}$ | 1.5 | [0, 5], step=0.1 | excitatory quantal conductance [nS] |
| $Q_{i}$ | 5 | [0, 10], step=0.1 | inhibitory quantal conductance [nS] |
| $S_{i}$ | 1 | [0, 2], step=0.01 | Scaling of the remote input for the inhibitory population with         respect to the excitatory population |
| $T$ | 20 | [1, 20], step=0.1 | Time scale of describing network activity |
| $TvN_{0}$ | 0.5 |  | Normalization factors page 48 after the equation 4 from [ZD_2018] |
| $a_{e}$ | 4 | [0, 20], step=0.1 | Excitatory adaptation conductance [nS] |
| $a_{i}$ | 0 | [0, 20], step=0.1 | Inhibitory adaptation conductance [nS] |
| $b_{e}$ | 60 | [0, 150], step=1 | Excitatory adaptation current increment [pA] |
| $b_{i}$ | 0 | [0, 100], step=0.1 | Inhibitory adaptation current increment [pA] |
| $external_{input ex ex}$ | 0 | [0, 0.1], step=0.001 | external drive |
| $external_{input ex in}$ | 0 | [0, 0.1], step=0.001 | external drive |
| $external_{input in ex}$ | 0 | [0, 0.1], step=0.001 | external drive |
| $external_{input in in}$ | 0 | [0, 0.1], step=0.001 | external drive |
| $g_{L}$ | 10 | [0.1, 100], step=0.1 | leak conductance [nS] |
| $g$ | 0.2 | [0.01, 0.4], step=0.01 | fraction of inhibitory cells |
| $muV_{0}$ | -60 |  | Normalization factors page 48 after the equation 4 from [ZD_2018] |
| $p_{connect e}$ | 0.05 | [0.001, 0.2], step=0.001 | connectivity probability |
| $p_{connect i}$ | 0.05 | [0.001, 0.2], step=0.001 | connectivity probability |
| $sV_{0}$ | 4 |  | Normalization factors page 48 after the equation 4 from [ZD_2018] |
| $\tau_{OU}$ | 5 | [0.1, 10], step=0.01 | time constant noise |
| $\tau_{e}$ | 5 | [1, 10], step=1 | excitatory decay [ms] |
| $\tau_{i}$ | 5 | [0.5, 10], step=0.01 | inhibitory decay [ms] |
| $\tau_{w e}$ | 500 | [1, 1000], step=1 | Adaptation time constant of excitatory neurons [ms] |
| $\tau_{w i}$ | 1 | [1, 1000], step=1 | Adaptation time constant of inhibitory neurons [ms] |
| $weight_{noise}$ | 10.5 | [0, 50], step=1 | weight noise |

**Coupling Inputs**

c_glob, local_coupling

**References**

- Citation key 'diVolo2019' not found.
- Zerlaut, Y., & Destexhe, A. (2018). A mean-field model of conductance-based networks of adaptive exponential integrate-and-fire neurons. *Neural Computation*.
