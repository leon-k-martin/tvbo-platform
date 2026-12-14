
**CoombesByrne2D**

type: mean_field; system: continuous; autonomous: True; modes: 1; state variables: 2; parameters: 4.

**State Equations**

$$
\begin{aligned}
\dot{V} &= c_{glob} + \eta + V^{2} - \pi^{2} r^{2} + \pi k r \left(v_{syn} - V\right) \\[0.6em]
\dot{r} &= \frac{\Delta}{\pi} + 2 V r - \pi k r^{2}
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
| $\Delta$ | 1 | [0, 10], step=0.01 | Half-width of heterogeneous noise distribution |
| $\eta$ | 2 | [-10, 10], step=0.0001 | Constant parameter to scale the rate of feedback from the             firing rate variable to itself |
| $k$ | 1 | [0, 5], step=0.01 | Local coupling strength |
| $v_{syn}$ | -4 | [-20, 0], step=0.01 | QIF membrane reversal potential |

**Coupling Inputs**

c_glob

**References**

- Byrne, A., & Coombes, S. (2020). Next generation neural mass models. *Journal of Mathematical Neuroscience*.
