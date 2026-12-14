
**HindmarshRose**

The Hindmarsh-Rose model reproduces the bursting behavior of a neuron's membrane potential, characterized by a fast sequence of spikes followed by a quiescent period. The x variable is the membrane potential; y the fast recovery (ionic current) variable; z a slow adaptation current. Parameter sets modulate transitions between quiescence, tonic spiking and bursting.

type: spiking; system: continuous; autonomous: True; modes: 1; state variables: 3; parameters: 8.

**State Equations**

$$
\begin{aligned}
\dot{x} &= I + y - z + b x^{2} - a x^{3} \\
\dot{y} &= c - y - d x^{2} \\
\dot{z} &= r \left(- z + s \left(x - xr\right)\right)
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags | Description |
|:--------|:------------|:---------------------|:--------|:--------------------------------------|
| $x$ | -1 | differential (order 1) | recorded | Fast membrane potential variable. |
| $y$ | 0 | differential (order 1) | recorded | Fast recovery / ionic current variable. |
| $z$ | 0 | differential (order 1) | recorded | Slow adaptation current variable. |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-------------------------------------|
| $a$ | 1 | Cubic nonlinearity scaling a. |
| $b$ | 3 | Quadratic term scaling b. |
| $c$ | 1 | Constant current term c in y equation. |
| $d$ | 5 | Scaling of x^2 in y equation. |
| $r$ | 0.001 | Slow adaptation rate r. |
| $s$ | 4 | Adaptation coupling strength s. |
| $xr$ | -1.6 | Reference potential x_r. |
| $I$ | 2 | External applied current I. |

**References**

- Hindmarsh, J. L., & Rose, R. M. (1984). A model of neuronal bursting using three coupled first order differential equations. *Proceedings of the Royal Society of London. Series B, Biological Sciences*, *221*, 87–102. <https://doi.org/10.1098/rspb.1984.0024>
