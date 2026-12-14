
**MontbrioPazoRoxin**

type: mean_field; system: continuous; autonomous: True; modes: 1; state variables: 2; parameters: 7.

**State Equations**

$$
\begin{aligned}
\dot{V} &= \frac{I + \eta + V^{2} + c_{glob1} cv + J r \tau + c_{glob0} cr \tau - \pi^{2} r^{2} \tau^{2}}{\tau} \\[0.6em]
\dot{r} &= \frac{2 V r + \frac{\Delta}{\pi \tau}}{\tau}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags |
|:--------|:------------|:---------------------|:-------------------------------------------|:-----------------|
| $V$ | 0.1 | differential (order 1) | [-2, 1.5] | coupling, recorded |
| $r$ | 0.1 | differential (order 1) | [0, inf]; enforce=clamp; Uniform [0, 2] axis=space | coupling, recorded |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:--------|--------:|:---------------------|:-------------------------------------------|
| $\Delta$ | 1 | [0, 10], step=0.01 | Mean heterogeneous noise |
| $I$ | 0 | [-10, 10], step=0.01 | External Current |
| $J$ | 15 | [-25, 25], step=0.0001 | Mean Synaptic weight |
| $cr$ | 1 | [0, 1], step=0.1 | It is the weight on Coupling through variable r |
| $cv$ | 0 | [0, 1], step=0.1 | It is the weight on Coupling through variable V |
| $\eta$ | -5 | [-10, 10], step=0.0001 | Constant parameter to scale the rate of feedback from the firing rate variable to itself |
| $\tau$ | 1 | [0.001, 15], step=0.01 | Membrane time constant |

**Coupling Inputs**

c_glob0, c_glob1

**References**

- Montbri{\'o}, E., Paz{\'o}, D., & Roxin, A. (2015). Macroscopic description for networks of spiking neurons. *Physical Review X*. <https://doi.org/10.1103/physrevx.5.021028>
