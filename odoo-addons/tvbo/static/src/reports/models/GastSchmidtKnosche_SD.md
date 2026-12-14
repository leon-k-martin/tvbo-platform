
**GastSchmidtKnosche_SD**

4D model describing the Ott-Antonsen reduction of infinite all-to-all coupled QIF neurons (Theta-neurons) with Synaptic Depression adaptation mechanisms [Gastetal_2020]_.

    The two state variables :math:`r` and :math:`V` represent the average firing rate and the average membrane potential of our QIF neurons. :math:`A` and :math:`B` are respectively the adaptation variable and its derivative.

    The equations of the infinite QIF 2D population model read
    
    .. math:: \dot{r} &= 1/\tau (\Delta/(\pi \tau) + 2 V r)\\ \dot{V} &= 1/\tau (V^2 - \tau^2 \pi^2 r^2 + \eta + J \tau r (1 - A) + I)\\ \dot{A} &= 1/\tau_A (B)\\ \dot{B} &= 1/\tau_A (-2 B - A + \alpha  r) \\

    .. [Gastetal_2020] Gast, R., Schmidt, H., & Knösche, T. R. (2020). A mean-field description of bursting dynamics in spiking neural networks with short-term adaptation. *Neural Computation*, 32(9), 1615-1634.

type: neural_mass; system: continuous; autonomous: True; modes: 1; state variables: 4; parameters: 9.

**State Equations**

$$
\begin{aligned}
\dot{A} &= \frac{B}{\tau_{A}} \\[0.6em]
\dot{B} &= \frac{- A - 2 B + \alpha r}{\tau_{A}} \\[0.6em]
\dot{V} &= \frac{I + \eta + V^{2} + c_{glob0} cr + c_{glob1} cv - \pi^{2} r^{2} \tau^{2} + J r \tau \left(1 - A\right)}{\tau} \\[0.6em]
\dot{r} &= \frac{2 V r + \frac{\Delta}{\pi \tau}}{\tau}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags |
|:--------|:------------|:---------------------|:-------------------------------------------|:-----------------|
| $A$ | 0.1 | differential (order 1) | [0, 0.4] | coupling, recorded |
| $B$ | 0.1 | differential (order 1) | [-0.2, 0.3] | coupling, recorded |
| $V$ | 0.1 | differential (order 1) | [-3, 0.3] | coupling, recorded |
| $r$ | 0.1 | differential (order 1) | [0, inf]; enforce=clamp; Uniform [0, 4] axis=space | coupling, recorded |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:--------|--------:|:---------------------|:-------------------------------------------|
| $\Delta$ | 2 | [0, 10], step=0.01 | Half-width of heterogeneous noise distribution |
| $I$ | 0 | [-10, 10], step=0.01 | External homogeneous current |
| $J$ | 21.2132 | [-25, 25], step=0.01 | Synaptic weight |
| $\alpha$ | 0.5 | [0, 1], step=0.1 | adaptation rate |
| $cr$ | 1 | [0, 1], step=0.1 | It is the weight on Coupling through variable r |
| $cv$ | 0 | [0, 1], step=0.1 | It is the weight on Coupling through variable V |
| $\eta$ | -6 | [-10, 10], step=0.0001 | Mean of heterogeneous noise distribution |
| $\tau_{A}$ | 10 | [0, 15], step=0.01 | Adaptation time scale |
| $\tau$ | 1 | [0, 15], step=0.01 | Characteristic time |

**Coupling Inputs**

c_glob0, c_glob1

**References**

- Gast, R., Schmidt, H., & Kn\"{o}sche, T. R. (2020). A mean-field description of bursting dynamics in neural populations. *PLOS Computational Biology*.
