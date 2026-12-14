
**Linear**

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 1; parameters: 1.

**State Equations**

$$
\begin{aligned}
\dot{x} &= c_{glob} + \gamma x + c_{local} x
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:---------------------|:----------------|:-----------------|:-------------------------------------------|
| $x$ | 0.1 | differential (order 1) | [-1, 1] | coupling, recorded | The Linear model has a single state variable. |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:--------|--------:|:----------------|:-------------------------------------------|
| $\gamma$ | -10 | [-100, 0], step=1 | The damping coefficient specifies how quickly the node's activity relaxes, must be larger than the node's in-degree in order to remain stable. |

**Coupling Inputs**

c_glob, local_coupling

