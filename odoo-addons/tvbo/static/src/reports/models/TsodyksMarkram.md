
**TsodyksMarkram**

Tsodyks-Markram mean-field model of short-term synaptic plasticity. A three-variable neural mass model with firing rate E, synaptic depression variable x, and facilitation variable u. The transfer function uses a softplus nonlinearity α·log(1 + exp(s/α)). Reproduces the dynamics from BifurcationKit.jl/examples/TMModel.jl.

type: neural_mass; system: continuous; autonomous: True; modes: 1; state variables: 3; parameters: 7; derived variables: 2.

**State Equations**

$$
\begin{aligned}
\dot{E} &= \frac{SS_{1} - E}{\tau} \\[0.6em]
\dot{x} &= \frac{1 - x}{tauD} - E u x \\[0.6em]
\dot{u} &= \frac{U_{0} - u}{tauF} + E U_{0} \left(1 - u\right)
\end{aligned}
$$

where

$$
\begin{aligned}
SS_{0} &= E_{0} + E J u x \\[0.6em]
SS_{1} &= \alpha \log{\left(1 + e^{\frac{SS_{0}}{\alpha}} \right)}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:---------------------|:----------------|:--------|:-------------------------------------------|
| $E$ | 0.2386 | differential (order 1) | [0, 5] | recorded | Mean firing rate of the excitatory population |
| $x$ | 0.9827 | differential (order 1) | [0, 1] | recorded | Synaptic depression variable (fraction of available neurotransmitter). Recovers to 1 with time constant tauD and is depleted proportionally to firing. |
| $u$ | 0.3679 | differential (order 1) | [0, 1] | recorded | Synaptic facilitation variable (release probability). Decays to U0 with time constant tauF and is enhanced proportionally to firing. |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:--------|--------:|:----------------|:-------------------------------------------|
| $J$ | 3.07 | [0, 10] | Synaptic coupling strength |
| $\alpha$ | 1.5 | [0.1, 5] | Softplus nonlinearity steepness (smoothed threshold gain) |
| $E_{0}$ | -2 | [-10, 2] | External input (baseline excitability) |
| $\tau$ | 0.013 | [0.001, 0.1] | Membrane time constant (firing rate relaxation) |
| $tauD$ | 0.2 | [0.01, 1] | Synaptic depression recovery time constant |
| $tauF$ | 1.5 | [0.1, 5] | Synaptic facilitation decay time constant |
| $U_{0}$ | 0.3 | [0, 1] | Baseline release probability |

**References**

- Tsodyks, M. V., & Markram, H. (1997). The neural code between neocortical pyramidal neurons depends on neurotransmitter release probability. *Proceedings of the National Academy of Sciences*, *94*(2), 719–723. <https://doi.org/10.1073/pnas.94.2.719>
- Tsodyks, M., Pawelzik, K., & Markram, H. (1998). Neural networks with dynamic synapses. *Neural Computation*, *10*(4), 821–835. <https://doi.org/10.1162/089976698300017502>
