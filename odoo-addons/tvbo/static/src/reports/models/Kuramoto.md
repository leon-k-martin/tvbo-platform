
**Kuramoto**

The Kuramoto model is a model of synchronization phenomena derived by Yoshiki Kuramoto in 1975 which has since been applied to diverse domains including the study of neuronal oscillations and synchronization.

type: phase_oscillator; system: continuous; autonomous: True; modes: 1; state variables: 1; parameters: 1; derived variables: 2.

**State Equations**

$$
\begin{aligned}
\dot{\theta} &= I + \omega
\end{aligned}
$$

where

$$
\begin{aligned}
lc_{0} &= \sin{\left(c_{local} \theta \right)} \\
I &= c_{glob} + lc_{0}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:---------------------|:----------------|:-----------------|:-------------------------------------------|
| $\theta$ | 0.1 | differential (order 1) | [0, 6.2832] | coupling, recorded | The Kuramoto model has only one state variable representing oscillations in general |

**Parameters**

| Parameter | Value | Unit | Domain / sampling | Description |
|:--------|--------:|:--------|:--------------------|:-------------------------------------------|
| $\omega$ | 1 | $\frac{\mathrm{rad}}{\mathrm{ms}}$ | [0.01, 200], step=0.1 | Sets the base line frequency for the Kuramoto oscillator |

**Coupling Inputs**

c_glob, local_coupling

**References**

- Cabral, J., Hugues, E., Sporns, O., & Deco, G. (2011). Role of local network oscillations in resting-state functional connectivity. *NeuroImage*, *57*(1), 130–139. <https://doi.org/10.1016/j.neuroimage.2011.04.010>
- Kuramoto, Y. (1975). Self-entrainment of a Population of Coupled Nonlinear Oscillators. *International Symposium on Mathematical Problems in Theoretical Physics*, *39*. <https://doi.org/10.1007/bfb0013365>
- Strogatz, S. H. (2000). From Kuramoto to Crawford: exploring the onset of synchronization in populations of coupled oscillators. *Physica D: Nonlinear Phenomena*, *143*(1–4), 1–20. <https://doi.org/10.1016/s0167-2789(00)00094-4>
