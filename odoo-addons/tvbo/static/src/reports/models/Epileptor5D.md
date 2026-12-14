
**Epileptor5D**

Epilepor5D (E5D) is a phenomenological, coupled, nonlinear five-dimensional (i.e., five state-variables ('x1', 'y1', 'z', 'x2', 'y2')) neural mass model able to realistically reproduce the temporal dynamics of epileptic seizures and the alternating sequence of seizures (ictal and interictal state; Jirsa et al.,2014; El Houssaini et al., 2015, 2020).

Epileptor5D comprises three different time scales interacting together and accounting for various electrographic patterns: - the fastest and intermediate time scales are two coupled oscillators ((x1, y1) and (x2, y2)), accounting respectively for the low-voltage fast discharges (i.e., very fast oscillations) and spike-and-wave discharges. - the slowest time scale is responsible for leading the autonomous switch between interictal and ictal states and is driven by a slow-permittivity variable z. This switching is accompanied by a direct current (DC) shift that has been recorded in vitro and in vivo.

The main output of the model: -x1+ x2, bears analogy with the field potential, while the precise biophysical equivalent of the z variable is unknown and will be likely complex.

Note: ------ - Equations and default parameters are taken from (Jirsa et al.,2014 & El Houssaini et al., 2015), - The integral coupling function g(x1) can be rewritten as an ordinary differential equation, which is technically introduced, here, as a sixth state-variable (see Jirsa et al.,2014), - The slow permittivity state-variable (z_E5D) can be modified to account for the time difference between the interictal (between seizures) and ictal (during seizure) states (see Proix et al., 2014).

type: phenomenological; system: continuous; autonomous: True; modes: 1; state variables: 6; parameters: 18; derived variables: 4.

**State Equations**

$$
\begin{aligned}
\dot{g} &= tt \left(0.001 x_{1} - 0.01 g\right) \\[0.6em]
\dot{x}_{1} &= tt \left(Iext + y_{1} - z + Kvf c_{glob0} + c_{local} x_{1} + x_{1} x1cond\right) \\[0.6em]
\dot{x}_{2} &= tt \left(1.05 + Iext_{2} + x_{2} - y_{2} - x_{2}^{3} - 0.3 z + Kf c_{glob1} + bb g\right) \\[0.6em]
\dot{y}_{1} &= tt \left(c - y_{1} - d x_{1}^{2}\right) \\[0.6em]
\dot{y}_{2} &= \frac{tt \left(y2cond - y_{2}\right)}{\tau} \\[0.6em]
\dot{z} &= r tt \left(h - z + Ks c_{glob0}\right)
\end{aligned}
$$

where

$$
\begin{aligned}
x1cond &= \begin{cases} b x_{1} - a x_{1}^{2} & \text{for}\: x_{1} < 0 \\slope - x_{2} + 0.6 \left(-4 + z\right)^{2} & \text{otherwise} \end{cases} \\[0.6em]
y2cond &= \begin{cases} 0 & \text{for}\: x_{2} < -0.25 \\aa \left(0.25 + x_{2}\right) & \text{otherwise} \end{cases} \\[0.6em]
zcond &= \begin{cases} - 0.1 z^{7} & \text{for}\: z < 0 \\0 & \text{otherwise} \end{cases} \\[0.6em]
h &= \begin{cases} x_{0} + \frac{3}{1 + 0.00673794699908547 e^{- 10 x_{1}}} & \text{for}\: modification > 0 \\zcond - 4 x_{0} + 4 x_{1} & \text{otherwise} \end{cases}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:---------------------|:----------------|:-----------------|:-------------------------------------------|
| $g$ | 0.1 | differential (order 1) | [-1, 1] | recorded | g_E5D is a low-pass filtered excitatory coupling function from sub-population (x1_E5D, y1_E5D) to (x2_E5D, y2_E5D) in Epileptor5D (Jirsa et al |
| $x_{1}$ | 0.1 | differential (order 1) | [-2, 1] | coupling, recorded | First state-variable of the first Epileptor5D population (Jirsa et al |
| $x_{2}$ | 0.1 | differential (order 1) | [-2, 0] | coupling, recorded | First state-variable of the second Epileptor5D sub-population (Jirsa et al |
| $y_{1}$ | 0.1 | differential (order 1) | [-20, 2] | recorded | Second state-variable of the first Epileptor5D sub-population (Jirsa et al |
| $y_{2}$ | 0.1 | differential (order 1) | [0, 2] | recorded | Second state-variable of the second Epileptor5D population (Jirsa et al |
| $z$ | 0.1 | differential (order 1) | [2, 5] | recorded | Slow permittivity state-variable of the Epileptor5D (Jirsa et al |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:-----------|--------:|:----------------------|:-------------------------------------------|
| $Iext_{2}$ | 0.45 | [0, 1], step=0.05 | External input current to the second population |
| $Iext$ | 3.1 | [1.5, 5], step=0.1 | External input current to the first sub-population (x1_E5D, y1_E5D) via the state-variable x1_E5D, in Epileptor5D (Jirsa et al |
| $Kf$ | 0 | [0, 4], step=0.5 | Correspond to the coupling scaling on a fast time scale |
| $Ks$ | 0 | [-4, 4], step=0.1 | Permittivity coupling on the slow permittivity state-variable z_E5D in Epileptor5D (Proix et al |
| $Kvf$ | 0 | [0, 4], step=0.5 | Coupling scaling on a very fast time scale |
| $a$ | 1 |  | Coefficient of the cubic term in the first state variable |
| $aa$ | 6 |  | Linear coefficient in fifth state variable |
| $b$ | 3 |  | Coefficient of the squared term in the first state variabel |
| $bb$ | 2 |  | Linear coefficient of lowpass excitatory coupling in fourth state variable |
| $c$ | 1 |  | Additive coefficient for the second state variable,         called :math:`y_{0}` in Jirsa paper |
| $d$ | 5 |  | Coefficient of the squared term in the derivative of the second state-variable y1_E5D in Epileptor5D (Jirsa et al |
| $modification$ | 0 |  | When modification is True, the function h_E5D uses a nonlinear influence on z_E5D |
| $r$ | 0.0003 | [0, 0.001], step=5e-5 | Temporal scaling in the third state variable,         called :math:`1/\tau_{0}` in Jirsa paper |
| $s$ | 4 |  | Linear coefficient in the slow permittivity state-variable z_E5D in Epileptor5D (Jirsa et al |
| $slope$ | 0 | [-16, 6], step=0.1 | Linear coefficient in the first state variable |
| $\tau$ | 10 |  | Temporal scaling coefficient in fifth state variable |
| $tt$ | 1 | [0.001, 10], step=0.001 | Characteristic time scale of the whole-system Epileptor5D |
| $x_{0}$ | -1.6 | [-3, -1], step=0.1 | Epileptogenicity Parameter |

**Coupling Inputs**

c_glob0, c_glob1, local_coupling

**References**

- Jirsa, V. K., Stacey, W. C., Quilichini, P. P., Ivanov, A. I., & Bernard, C. (2014). On the nature of seizure dynamics. *Brain*, *137*(8), 2210–2230. <https://doi.org/10.1093/brain/awu133>
- Proix, T. et al. (2014). A neural mass model of seizure initiation and propagation. *Brain*.
