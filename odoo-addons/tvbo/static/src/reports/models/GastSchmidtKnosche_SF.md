
**GastSchmidtKnosche_SF**

type: neural_mass; system: continuous; autonomous: True; modes: 1; state variables: 4; parameters: 9.

**State Equations**

$$
\begin{aligned}
\dot{A} &= \frac{B}{\tau_{A}} \\[0.6em]
\dot{B} &= \frac{- A - 2 B + \alpha r}{\tau_{A}} \\[0.6em]
\dot{V} &= \frac{I + \eta + V^{2} - A + c_{glob0} cr + c_{glob1} cv + J r \tau - \pi^{2} r^{2} \tau^{2}}{\tau} \\[0.6em]
\dot{r} &= \frac{2 V r + \frac{\Delta}{\pi \tau}}{\tau}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags |
|:--------|:------------|:---------------------|:-------------------------------------------|:-----------------|
| $A$ | 0.1 | differential (order 1) | [-1, 1] | coupling, recorded |
| $B$ | 0.1 | differential (order 1) | [-1, 1] | coupling, recorded |
| $V$ | 0.1 | differential (order 1) | [-2, 1.5] | coupling, recorded |
| $r$ | 0.1 | differential (order 1) | [0, inf]; enforce=clamp; Uniform [0, 2] axis=space | coupling, recorded |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:--------|--------:|:---------------------|:-------------------------------------------|
| $\Delta$ | 2 | [0, 10], step=0.01 | Half-width of heterogeneous noise distribution |
| $I$ | 0 | [-10, 10], step=0.01 | External homogeneous current |
| $J$ | 21.2132 | [-25, 25], step=0.01 | Synaptic weight |
| $\alpha$ | 10 | [0, 1], step=0.1 | adaptation rate |
| $cr$ | 1 | [0, 1], step=0.1 | It is the weight on Coupling through variable r |
| $cv$ | 0 | [0, 1], step=0.1 | It is the weight on Coupling through variable V |
| $\eta$ | 1 | [-10, 10], step=0.0001 | Mean of heterogeneous noise distribution |
| $\tau_{A}$ | 10 | [0, 15], step=0.01 | Adaptation time scale |
| $\tau$ | 1 | [0, 15], step=0.01 | Characteristic time |

**Coupling Inputs**

c_glob0, c_glob1

**References**

- Gast, R., Schmidt, H., & Kn\"{o}sche, T. R. (2020). A mean-field description of bursting dynamics in neural populations. *PLOS Computational Biology*.
