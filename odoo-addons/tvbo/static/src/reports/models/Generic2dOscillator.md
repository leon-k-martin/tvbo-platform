
**Generic2dOscillator**

The Generic 2-Dimensional Oscillator (G2D) is a phenomenological, coupled, nonlinear two-dimensional (i.e., two state-variables ('V', 'W')) oscillatory, neural mass model. The G2D is a generalization of the well-known FitzHugh-Nagumo model (FitzHugh, 1961; Nagumo et. al, 1962), adapted here for reproducing a wilder class of dynamical configurations of physiological phenomena as observed in neuronal population using phase-portrait method.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 2; parameters: 12.

**State Equations**

$$
\begin{aligned}
\dot{V} &= d \tau \left(I \gamma + V g + V c_{local} + W \alpha + c_{glob} \gamma + e V^{2} - f V^{3}\right) \\[0.6em]
\dot{W} &= \frac{d \left(a + V b + c V^{2} - W \beta\right)}{\tau}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:---------------------|:----------------|:-----------------|:-------------------------------------------|
| $V$ | 0.1 | differential (order 1) | [-2, 4] | coupling, recorded | V_G2D is the first state-variable of the Generic 2-Dimensional Oscillator model, that can be associated with membrane potentials and sodium activation (FitzHugh, 1961) |
| $W$ | 0.1 | differential (order 1) | [-6, 6] | recorded | W_G2D is the second state-variable of the Generic 2-Dimensional Oscillator model, that can be associated with accommodation and refractoriness and considered to represent potassium activation, sodium inactivation, or both (FitzHugh, 1961) |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:--------|--------:|:-----------------------|:-------------------------------------------|
| $I$ | 0 | [-5, 5], step=0.01 | Baseline shift of the cubic nullcline |
| $a$ | -2 | [-5, 5], step=0.01 | Vertical shift of the configurable nullcline |
| $\alpha$ | 1 | [-5, 5], step=0.0001 | Constant parameter to scale the rate of feedback from the slow variable to the fast variable. |
| $b$ | -10 | [-20, 15], step=0.01 | Linear slope of the configurable nullcline |
| $\beta$ | 1 | [-5, 5], step=0.0001 | Constant parameter to scale the rate of feedback from the             slow variable to itself |
| $c$ | 0 | [-10, 10], step=0.01 | Parabolic term of the configurable nullcline |
| $d$ | 0.02 | [0.0001, 1], step=0.0001 | Temporal scale factor |
| $e$ | 3 | [-5, 5], step=0.0001 | Coefficient of the quadratic term of the cubic nullcline |
| $f$ | 1 | [-5, 5], step=0.0001 | Coefficient of the cubic term of the cubic nullcline |
| $g$ | 0 | [-5, 5], step=0.5 | Coefficient of the linear term of the cubic nullcline |
| $\gamma$ | 1 | [-1, 1], step=0.1 | Constant parameter to reproduce FHN dynamics where                excitatory input currents are negative |
| $\tau$ | 1 | [1, 5], step=0.01 | A time-scale hierarchy can be introduced for the state         variables :math:`V` and :math:`W` |

**Coupling Inputs**

c_glob, local_coupling

**References**

- FitzHugh, R. (1961). Impulses and Physiological States in Theoretical Models of Nerve Membrane. *Biophysical Journal*, *1*(6), 445–466. <https://doi.org/10.1016/s0006-3495(61)86902-6>
- Nagumo, J., Arimoto, S., & Yoshizawa, S. (1962). An Active Pulse Transmission Line Simulating Nerve Axon. *Proceedings of the IRE*, *50*(10), 2061–2070. <https://doi.org/10.1109/jrproc.1962.288235>
