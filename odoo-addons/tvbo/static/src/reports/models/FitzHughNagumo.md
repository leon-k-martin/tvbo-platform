
**FitzHughNagumo**

Famous excitable system which emulates the firing of a neuron, reducing the biophysical Hodgkin-Huxley description to two variables while preserving excitability and recovery dynamics. Captures threshold behavior, refractoriness and sustained spiking under drive.

type: spiking; system: continuous; autonomous: True; modes: 1; state variables: 2; parameters: 4.

**State Equations**

$$
\begin{aligned}
\dot{v} &= I - w + a v \left(1 - v\right) \left(v - b\right) \\
\dot{w} &= \epsilon \left(v - w\right)
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags | Description |
|:--------|:------------|:---------------------|:--------|:------------------------------------|
| $v$ | 0.5 | differential (order 1) | recorded | Activator / membrane potential proxy. |
| $w$ | 0.5 | differential (order 1) | recorded | Recovery variable. |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:--------------------------------|
| $a$ | 3 | Excitability scaling parameter a. |
| $b$ | 0.2 | Recovery nullcline parameter b. |
| $\epsilon$ | 0.01 | Time-scale separation ε. |
| $I$ | 0 | External input current I. |

**References**

-  (n.d.). FitzHugh–Nagumo model. <https://doi.org/10.4249/scholarpedia.1349>
