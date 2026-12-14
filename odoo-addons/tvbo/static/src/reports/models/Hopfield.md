
**Hopfield**

The Hopfield neural network is a discrete time dynamical system composed of multiple binary nodes, with a connectivity matrix built from a predetermined set of patterns. The update, inspired from the spin-glass model (used to describe magnetic properties of dilute alloys), is based on a random scanning of every node. The existence of a fixed point dynamics is guaranteed by a Lyapunov function. The Hopfield network is expected to have those multiple patterns as attractors (multistable dynamical system). When the initial conditions are close to one of the 'learned' patterns, the dynamical system is expected to relax on the corresponding attractor. A possible output of the system is the final attractive state (interpreted as an associative memory).

Various extensions of the initial model have been proposed, among which a noiseless and continuous version [Hopfield 1984] having a slightly different Lyapunov function, but essentially the same dynamical properties, with more straightforward physiological Interpretation. A continuous Hopfield neural network (with a sigmoid transfer function) can indeed be interpreted as a network of neural masses with every node corresponding to the mean field activity of a local brain region, with many bridges with the Wilson Cowan model [WC_1972].

Note: - This model uses the modifications implemented by Golos et al. (2015).

type: neural_mass; system: continuous; autonomous: True; modes: 1; state variables: 2; parameters: 3.

**State Equations**

$$
\begin{aligned}
\dot{\theta} &= \begin{cases} \frac{c_{glob1} - \theta}{tauT} & \text{for}\: dynamic > 0 \\\frac{c_{glob0} - x}{taux} & \text{otherwise} \end{cases} \\[0.6em]
\dot{x} &= \frac{c_{glob0} - x}{taux}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:---------------------|:----------------|:-----------------|:----------------------------|
| $\theta$ | 0.1 | differential (order 1) | [0, 1] | coupling, recorded | Slow state variable at node i |
| $x$ | 0.1 | differential (order 1) | [-1, 2] | coupling, recorded |  |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:--------|--------:|:---------------------|:-------------------------------------------|
| $tauT$ | 5 | [0.01, 100], step=0.01 | The slow time-scale for threshold calculus :math:`\theta`, state-variable of the model |
| $taux$ | 1 | [0.01, 100], step=0.01 | The fast time-scale for potential calculus :math:`x`, state-variable of the model |
| $dynamic$ | 0 |  | Threshold dynamics: 0 (default) -> theta tracks x (TVB display hack); >0 -> theta relaxes to its own coupling input. |

**Coupling Inputs**

c_glob0, c_glob1

**References**

- Hopfield, J. J. (1982). Neural networks and physical systems with emergent collective computational abilities. *Proceedings of the National Academy of Sciences*. <https://doi.org/10.1073/pnas.79.8.2554>
- Hopfield, J. J. (1984). Neurons with graded response have collective computational properties like those of two-state neurons. *Proceedings of the National Academy of Sciences*. <https://doi.org/10.1073/pnas.81.10.3088>
