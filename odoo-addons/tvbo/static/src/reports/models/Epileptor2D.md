
**Epileptor2D**

Epileptor2D (E2D) is a phenomenological neural mass model consisting in the two-dimensional reduction ('x', 'z') of the original Epileptor model (see Epileptor5D; Proix et al., 2014, 2017).

Note: ------ - Equations and default parameters are taken from (Proix et al.,2014), - The slow permittivity state-variable (z_E2D) can be modified to account for the time difference between the interictal (between seizures) and ictal (during seizure) states (see Proix et al., 2014).

type: phenomenological; system: continuous; autonomous: True; modes: 1; state variables: 2; parameters: 12; derived variables: 3.

**State Equations**

$$
\begin{aligned}
\dot{x}_{1} &= tt \left(Iext + c - z + Kvf c_{glob} + c_{local} x_{1} - x_{1} x1cond\right) \\
\dot{z} &= r tt \left(h - z + Ks c_{glob}\right)
\end{aligned}
$$

where

$$
\begin{aligned}
x1cond &= \begin{cases} a x_{1}^{2} + x_{1} \left(d - b\right) & \text{for}\: x_{1} < 0 \\- slope - 0.6 \left(-4 + z\right)^{2} + d x_{1} & \text{otherwise} \end{cases} \\[0.6em]
zcond &= \begin{cases} - 0.1 z^{7} & \text{for}\: z < 0 \\0 & \text{otherwise} \end{cases} \\[0.6em]
h &= \begin{cases} x_{0} + \frac{3}{1 + 0.00673794699908547 e^{- 10 x_{1}}} & \text{for}\: modification > 0 \\zcond - 4 x_{0} + 4 x_{1} & \text{otherwise} \end{cases}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:---------------------|:----------------|:-----------------|:-------------------------------------------|
| $x_{1}$ | 0.1 | differential (order 1) | [-2, 1] | coupling, recorded | First state-variable in the Epileptor2D (Proix et al |
| $z$ | 0.1 | differential (order 1) | [2, 5] | recorded | Slow permittivity state-variable of the Epileptor2D (Proix et al |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:-----------|--------:|:---------------------|:-------------------------------------------|
| $Iext$ | 3.1 | [1.5, 5], step=0.1 | External input current to the first state-variable x_E2D, in Epileptor2D (Proix et al |
| $Ks$ | 0 | [-4, 4], step=0.1 | Permittivity coupling on the slow permittivity state-variable z_E2D in Epileptor2D (Proix et al |
| $Kvf$ | 0 | [0, 4], step=0.5 | Coupling scaling on a very fast time scale |
| $a$ | 1 |  | Coefficient of the cubic term in the first state-variable x_E2D via the function f(x)_E2D, in Epileptor2D Proix et al |
| $b$ | 3 |  | Coefficient of the squared term in the first state-variable x_E2D via the function f_E2D, in Epileptor2D (Proix et al |
| $c$ | 1 |  | Additive coefficient for the second state-variable x_{2},         called :math:`y_{0}` in Jirsa paper |
| $d$ | 5 |  | Coefficient of the squared term in the first state-variable x_E2D via the function f in Epileptor2D (Proix et al |
| $modification$ | 0 |  | When modification is True, the function h_E2D uses a nonlinear influence on z_E2D |
| $r$ | 0.0003 | [0, 0.001], step=5e-5 | Temporal scaling in the slow state-variable, \         called :math:`1\tau_{0}` in Jirsa paper (see class Epileptor) |
| $slope$ | 0 | [-16, 6], step=0.1 | Linear coefficient in the first state-variable x_E2D via the function f_E2D, in Epileptor2D (Proix et al |
| $tt$ | 1 | [0.001, 1], step=0.001 | Characteristic time scale of the whole-system Epileptor2D |
| $x_{0}$ | -1.6 | [-3, -1], step=0.1 | Degree of excitability or epileptogenicity in Epileptor2D (Proix et al |

**Coupling Inputs**

c_glob, local_coupling

**References**

- Proix, T. et al. (2014). A neural mass model of seizure initiation and propagation. *Brain*.
- Proix, T. et al. (2017). Individual structural connectivity defines propagation networks in partial epilepsy. *Brain*.
