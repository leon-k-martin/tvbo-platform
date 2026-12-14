
**GenericLinear**

The Generic Linear (GL) is a phenomenological, linear one-dimensional  (i.e., one state-variable ('x')) neural mass model (Galán, 2008).

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 1; parameters: 1.

**State Equations**

$$
\begin{aligned}
\dot{x} &= c_{glob} + \gamma x + c_{local} x
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:---------------------|:----------------|:-----------------|:-----------------------------------------|
| $x$ | 0.1 | differential (order 1) | [-1, 1] | coupling, recorded | State-variable of the Generic Linear model |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:--------|--------:|:----------------|:-------------------------------------------|
| $\gamma$ | -10 | [-100, 0], step=1 | Slope parameter of the state-variable 'x_GL', representing the inverse of the relaxation time |

**Coupling Inputs**

c_glob, local_coupling

**References**

- Gal\'an, R. F., Ermentrout, G. B., & Urban, N. N. (2008). Optimal time scale for spike-time reliability: theory, simulations, and experiments. *Journal of Neurophysiology*. <https://doi.org/10.1152/jn.00563.2007>
