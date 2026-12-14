
**StefanescuJirsa3D**

Reduced set of Hindmarsh-Rose oscillators (Stefanescu & Jirsa 2008). A low-dimensional description of globally coupled heterogeneous excitatory and inhibitory Hindmarsh-Rose populations. The reduction projects an infinite population onto `number_of_modes` modes and yields per-mode scalar state variables (xi, eta, tau) for the excitatory and (alpha, beta, gamma) for the inhibitory subnetwork. The mode-coupling matrices A_ik, B_ik, C_ik and the per-mode coefficients a_i, b_i, c_i, d_i, e_i, f_i, h_i, p_i, IE_i, II_i, m_i, n_i are derived offline by Gaussian quadrature over the heterogeneity distribution N(mu, sigma^2); see TVB reference implementation `tvb.simulator.models.stefanescu_jirsa.ReducedSetHindmarshRose`.

type: neural_mass; system: continuous; autonomous: True; modes: 3; state variables: 6; parameters: 12; derived variables: 15.

**State Equations**

$$
\begin{aligned}
\dot{\xi} &= IE_{i} + c_{glob} + \eta - \tau + K_{11} \left(- \xi + A_{ik} \xi\right) + b_{i} \xi^{2} + c_{local} \xi - K_{12} \left(- \xi + B_{ik} \alpha\right) - a_{i} \xi^{3} \\
\dot{\eta} &= c_{i} - \eta - d_{i} \xi^{2} \\
\dot{\tau} &= - m_{i} - r \tau + r s \xi \\
\dot{\alpha} &= II_{i} + \beta + c_{glob} - \gamma + K_{21} \left(- \alpha + C_{ik} \xi\right) + f_{i} \alpha^{2} + c_{local} \xi - e_{i} \alpha^{3} \\
\dot{\beta} &= h_{i} - \beta - p_{i} \alpha^{2} \\
\dot{\gamma} &= - n_{i} - \gamma r + \alpha r s
\end{aligned}
$$

where

$$
\begin{aligned}
A_{ik} &= 0.5 \\
B_{ik} &= 0.5 \\
C_{ik} &= 0.5 \\
IE_{i} &= 0 \\
II_{i} &= 0 \\
a_{i} &= a \\
b_{i} &= b \\
c_{i} &= c \\
d_{i} &= d \\
e_{i} &= a \\
f_{i} &= b \\
h_{i} &= c \\
m_{i} &= r s x_{0} \\
n_{i} &= r s x_{0} \\
p_{i} &= d
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:---------------------|:----------------|:-----------------|:-------------------------------------------|
| $\xi$ | 0.1 | differential (order 1) | [-4, 4] | coupling, recorded | Excitatory fast variable (per mode). |
| $\eta$ | 0.1 | differential (order 1) | [-25, 20] | recorded | Excitatory recovery variable (per mode). |
| $\tau$ | 0.1 | differential (order 1) | [2, 10] | recorded | Excitatory slow adaptation variable (per mode). |
| $\alpha$ | 0.1 | differential (order 1) | [-4, 4] | coupling | Inhibitory fast variable (per mode). |
| $\beta$ | 0.1 | differential (order 1) | [-20, 20] |  | Inhibitory recovery variable (per mode). |
| $\gamma$ | 0.1 | differential (order 1) | [2, 10] |  | Inhibitory slow adaptation variable (per mode). |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:--------|--------:|:----------------------|:-------------------------------------------|
| $r$ | 0.006 | [0, 0.1], step=0.0005 | Adaptation parameter (Hindmarsh-Rose r). |
| $a$ | 1 | [0, 1], step=0.01 | Hindmarsh-Rose dimensionless coefficient a. |
| $b$ | 3 | [0, 3], step=0.01 | Hindmarsh-Rose dimensionless coefficient b. |
| $c$ | 1 | [0, 1], step=0.01 | Hindmarsh-Rose dimensionless coefficient c. |
| $d$ | 5 | [2.5, 7.5], step=0.01 | Hindmarsh-Rose dimensionless coefficient d. |
| $s$ | 4 | [2, 6], step=0.01 | Adaptation feedback parameter. |
| $x_{0}$ | -1.6 | [-2.4, -0.8], step=0.01 | Leftmost equilibrium point of x in the Hindmarsh-Rose oscillator. |
| $K_{11}$ | 0.5 | [0, 1], step=0.01 | Internal coupling, excitatory to excitatory. |
| $K_{12}$ | 0.1 | [0, 1], step=0.01 | Internal coupling, inhibitory to excitatory. |
| $K_{21}$ | 0.15 | [0, 1], step=0.01 | Internal coupling, excitatory to inhibitory. |
| $\sigma$ | 0.3 | [0, 1], step=0.01 | Standard deviation of the Gaussian heterogeneity distribution. |
| $\mu$ | 3.3 | [1.1, 3.3], step=0.01 | Mean of the Gaussian heterogeneity distribution. |

**Coupling Inputs**

c_glob, local_coupling

**References**

- Citation key 'StefanescuJirsa2008' not found.
