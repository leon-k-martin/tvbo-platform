
**CoombesByrne**

4D model describing the Ott-Antonsen reduction of infinite all-to-all coupled QIF neurons (Theta-neurons).

Note: the original equations describe the dynamics of the Kuramoto parameter $Z$. Using the conformal transformation $Z=(1-W^\star)/(1+W^\star)$ and $W= \pi r + i V$, we express the system dynamics in terms of two state variables $r$ and $V$ representing the average firing rate and the average membrane potential of our QIF neurons. The conductance variable and its derivative are $g$ and $q$.


type: mean_field; system: continuous; autonomous: True; modes: 1; state variables: 4; parameters: 5.

**State Equations**

$$
\begin{aligned}
\dot{V} &= c_{glob} + \eta + V^{2} + g \left(v_{syn} - V\right) - \pi^{2} r^{2} \\[0.6em]
\dot{g} &= \alpha q \\[0.6em]
\dot{q} &= \alpha \left(- g - 2 q + \pi k r\right) \\[0.6em]
\dot{r} &= \frac{\Delta}{\pi} - g r + 2 V r
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags |
|:--------|:------------|:---------------------|:-------------------------------------------|:-----------------|
| $V$ | 0.1 | differential (order 1) | [-10, 10] | coupling, recorded |
| $g$ | 0.1 | differential (order 1) | [1, 2] | coupling, recorded |
| $q$ | 0.1 | differential (order 1) | [-0.5, 0.7] | coupling, recorded |
| $r$ | 0.1 | differential (order 1) | [0, inf]; enforce=clamp; Uniform [0, 6] axis=space | coupling, recorded |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:--------|--------:|:---------------------|:-------------------------------------------|
| $\Delta$ | 0.5 | [0, 10], step=0.01 | Half-width of heterogeneous noise distribution |
| $\alpha$ | 0.95 | [0, 10], step=0.01 | Parameter of the alpha-function |
| $\eta$ | 20 | [-10, 10], step=0.0001 | Constant parameter to scale the rate of feedback from the             firing rate variable to itself |
| $k$ | 1 | [0, 5], step=0.01 | Local coupling strength |
| $v_{syn}$ | -10 | [-20, 0], step=0.01 | QIF membrane reversal potential |

**Coupling Inputs**

c_glob

**References**

- Byrne, A., & Coombes, S. (2020). Next generation neural mass models. *Journal of Mathematical Neuroscience*.
