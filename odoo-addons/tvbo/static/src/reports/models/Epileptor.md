
**Epileptor**

The Epileptor is a composite neural mass model of six dimensions which has been crafted to model the phenomenology of epileptic seizures. Equations and default parameters are taken from Jirsa et al. (2014).

type: neural_mass; system: continuous; autonomous: True; modes: 1; state variables: 6; parameters: 18; derived variables: 5.

**State Equations**

$$
\begin{aligned}
\dot{x}_{1} &= tt \left(Iext_{total} + y_{1} - z + Kvf c_{glob0} + f_{1} x_{1}\right) \\[0.6em]
\dot{y}_{1} &= tt \left(c - y_{1} - d x_{1}^{2}\right) \\[0.6em]
\dot{z} &= r tt \left(h - z + Ks c_{glob0}\right) \\[0.6em]
\dot{x}_{2} &= tt \left(1.05 + Iext_{2} + x_{2} - y_{2} - x_{2}^{3} - 0.3 z + Kf c_{glob1} + bb g\right) \\[0.6em]
\dot{y}_{2} &= \frac{tt \left(f_{2} - y_{2}\right)}{\tau} \\[0.6em]
\dot{g} &= tt \left(0.001 x_{1} - 0.01 g\right)
\end{aligned}
$$

where

$$
\begin{aligned}
Iext_{total} &= Iext + c_{local} x_{1} \\[0.6em]
f_{1} &= \begin{cases} b x_{1} - a x_{1}^{2} & \text{for}\: x_{1} < 0 \\slope - x_{2} + 0.6 \left(-4 + z\right)^{2} & \text{otherwise} \end{cases} \\[0.6em]
f_{2} &= \begin{cases} 0 & \text{for}\: x_{2} < -0.25 \\aa \left(0.25 + x_{2}\right) & \text{otherwise} \end{cases} \\[0.6em]
h &= \begin{cases} x_{0} + \frac{3}{1 + 0.00673794699908547 e^{- 10 x_{1}}} & \text{for}\: modification > 0 \\- 4 x_{0} + 4 x_{1} + \begin{cases} - 0.1 z^{7} & \text{for}\: z < 0 \\0 & \text{otherwise} \end{cases} & \text{otherwise} \end{cases} \\[0.6em]
lfp &= x_{2} - x_{1}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:---------------------|:----------------|:--------|:-------------------------------------------|
| $x_{1}$ | 0.1 | differential (order 1) | [-2, 1] | coupling | First state variable of the first (fast) population. |
| $y_{1}$ | 0.1 | differential (order 1) | [-20, 2] |  | Second state variable of the first (fast) population. |
| $z$ | 3 | differential (order 1) | [2, 5] | recorded | Slow permittivity (energy) state variable. |
| $x_{2}$ | -1 | differential (order 1) | [-2, 0] | coupling | First state variable of the second (slow) population. |
| $y_{2}$ | 0.1 | differential (order 1) | [0, 2] |  | Second state variable of the second (slow) population. |
| $g$ | 0 | differential (order 1) | [-1, 1] |  | Lowpass-filtered excitatory coupling variable. |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:-----------|--------:|:----------------------|:-------------------------------------------|
| $a$ | 1 |  | Coefficient of the cubic term in the first state variable x1. |
| $b$ | 3 |  | Coefficient of the squared term in the first state variable x1. |
| $c$ | 1 |  | Additive coefficient for the second state variable y1, called y0 in the Jirsa et al. (2014) paper. |
| $d$ | 5 |  | Coefficient of the squared term in the second state variable y1. |
| $r$ | 0.0003 | [0, 0.001], step=5e-5 | Temporal scaling in the third state variable z, called 1/tau0 in the Jirsa et al. (2014) paper. |
| $s$ | 4 |  | Linear coefficient in the third state variable z. |
| $x_{0}$ | -1.6 | [-3, -1], step=0.1 | Epileptogenicity parameter. |
| $Iext$ | 3.1 | [1.5, 5], step=0.1 | External input current to the first population. |
| $slope$ | 0 | [-16, 6], step=0.1 | Linear coefficient in the first state variable x1. |
| $Iext_{2}$ | 0.45 | [0, 1], step=0.05 | External input current to the second population. |
| $\tau$ | 10 |  | Temporal scaling coefficient in the fifth state variable y2. |
| $aa$ | 6 |  | Linear coefficient in the fifth state variable y2. |
| $bb$ | 2 |  | Linear coefficient of lowpass excitatory coupling in the fourth state variable x2. |
| $Kvf$ | 0 | [0, 4], step=0.5 | Coupling scaling on a very fast time scale. |
| $Kf$ | 0 | [0, 4], step=0.5 | Coupling scaling on a fast time scale. |
| $Ks$ | 0 | [-4, 4], step=0.1 | Permittivity coupling, that is from the fast time scale toward the slow time scale. |
| $tt$ | 1 | [0.001, 10], step=0.001 | Time scaling of the whole system. |
| $modification$ | 0 |  | Switch between linear (0/False) and sigmoidal (>0/True) z-drive h. |

**Coupling Inputs**

c_glob0, c_glob1, local_coupling

**References**

- Citation key 'Jirsaetal_2014' not found.
- Citation key 'Proixetal_2014' not found.
