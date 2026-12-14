
**KuramotoModel2**

type: phase_oscillator; system: continuous; autonomous: True; modes: 1; state variables: 1; parameters: 1; derived variables: 4; derived parameters: 1.

**State Equations**

$$
\begin{aligned}
\dot{\theta} &= I + \omega
\end{aligned}
$$

where

$$
\begin{aligned}
lc_{0} &= \sin{\left(c_{local} \theta \right)} \\[0.6em]
phase &= \frac{\theta}{2 \pi} \\[0.6em]
signal &= \sin{\left(\theta \right)} \\[0.6em]
I &= c_{glob} + lc_{0}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:---------------------|:----------------|:-----------------|:-------------------------------------------|
| $\theta$ | 0.1 | differential (order 1) | [0, 6.2832] | coupling, recorded | The Kuramoto model has only one state variable representing oscillations in general |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:--------|--------:|:--------------------|:-------------------------------------------|
| $\omega$ | 1 | [0.01, 200], step=0.1 | Sets the base line frequency for the Kuramoto oscillator in [rad/ms]. |

**Coupling Inputs**

c_glob, local_coupling

**Derived Parameters**

$$
\begin{aligned}
f &= \frac{500 \omega}{\pi}
\end{aligned}
$$

