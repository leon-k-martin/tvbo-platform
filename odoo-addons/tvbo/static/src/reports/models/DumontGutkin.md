
**DumontGutkin**

type: mean_field; system: continuous; autonomous: True; modes: 1; state variables: 8; parameters: 14.

**State Equations**

$$
\begin{aligned}
\dot{V}_{e} &= \frac{I_{e} + \eta_{e} + V_{e}^{2} + s_{ee} \tau_{e} - s_{ei} \tau_{e} - \pi^{2} r_{e}^{2} \tau_{e}^{2}}{\tau_{e}} \\[0.6em]
\dot{V}_{i} &= \frac{I_{i} + \eta_{i} + V_{i}^{2} + s_{ie} \tau_{i} - s_{ii} \tau_{i} - \pi^{2} r_{i}^{2} \tau_{i}^{2}}{\tau_{i}} \\[0.6em]
\dot{r}_{e} &= \frac{2 V_{e} r_{e} + \frac{\Delta_{e}}{\pi \tau_{e}}}{\tau_{e}} \\[0.6em]
\dot{r}_{i} &= \frac{2 V_{i} r_{i} + \frac{\Delta_{i}}{\pi \tau_{i}}}{\tau_{i}} \\[0.6em]
\dot{s}_{ee} &= \frac{c_{glob} - s_{ee} + J_{ee} r_{e}}{\tau_{s}} \\[0.6em]
\dot{s}_{ei} &= \frac{- s_{ei} + J_{ei} r_{i}}{\tau_{s}} \\[0.6em]
\dot{s}_{ie} &= \frac{- s_{ie} + \Gamma c_{glob} + J_{ie} r_{e}}{\tau_{s}} \\[0.6em]
\dot{s}_{ii} &= \frac{- s_{ii} + J_{ii} r_{i}}{\tau_{s}}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags |
|:--------|:------------|:---------------------|:-------------------------------------------|:-----------------|
| $V_{e}$ | 0.1 | differential (order 1) | [-2, 1.5] | coupling, recorded |
| $V_{i}$ | 0.1 | differential (order 1) | [-2, 1.5] | coupling, recorded |
| $r_{e}$ | 0.1 | differential (order 1) | [0, inf]; enforce=clamp; Uniform [0, 2] axis=space | coupling, recorded |
| $r_{i}$ | 0.1 | differential (order 1) | [0, inf]; enforce=clamp; Uniform [0, 2] axis=space | coupling, recorded |
| $s_{ee}$ | 0.1 | differential (order 1) | [-1, 1] | recorded |
| $s_{ei}$ | 0.1 | differential (order 1) | [-1, 1] | recorded |
| $s_{ie}$ | 0.1 | differential (order 1) | [-1, 1] | recorded |
| $s_{ii}$ | 0.1 | differential (order 1) | [-1, 1] | recorded |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:--------|--------:|:---------------------|:-------------------------------------------|
| $\Delta_{e}$ | 1 | [0, 10], step=0.01 | Half-width of heterogeneous noise distribution over excitatory population |
| $\Delta_{i}$ | 1 | [0, 10], step=0.01 | Half-width of heterogeneous noise distribution over inhibitory population |
| $\Gamma$ | 5 | [0, 10], step=0.1 | Ratio of excitatory VS inhibitory global couplings G_ie/G_ee |
| $I_{e}$ | 0 | [-10, 10], step=0.01 | External homogeneous current on excitatory population |
| $I_{i}$ | 0 | [-10, 10], step=0.01 | External current on inhibitory population |
| $J_{ee}$ | 0 | [-25, 25], step=0.0001 | Synaptic weight e-->e |
| $J_{ei}$ | 10 | [-25, 25], step=0.0001 | Synaptic weight i-->e |
| $J_{ie}$ | 0 | [-25, 25], step=0.0001 | Synaptic weight e-->i |
| $J_{ii}$ | 15 | [-25, 25], step=0.0001 | Synaptic weight i-->i |
| $\eta_{e}$ | -5 | [-10, 10], step=0.0001 | Mean heterogeneous current on excitatory population |
| $\eta_{i}$ | -5 | [-10, 10], step=0.0001 | Mean heterogeneous current on inhibitory population |
| $\tau_{e}$ | 10 | [0, 15], step=0.01 | Characteristic time of excitatory population |
| $\tau_{i}$ | 10 | [0, 15], step=0.01 | Characteristic time of inhibitory population |
| $\tau_{s}$ | 1 | [0, 15], step=0.01 | Synaptic time constant |

**Coupling Inputs**

c_glob

**References**

- Dumont, G., & Gutkin, B. (2019). A reduced model of coupled neural masses with complex dynamics. *eNeuro*.
