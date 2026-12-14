
**ReducedSetHindmarshRose**

Reduced set of Hindmarsh-Rose oscillators (Stefanescu & Jirsa 2008); 3 modes coupled via mode-mixing matrices with Gaussian-quadrature coefficients recomputed from mu/sigma.

type: neural_mass; system: continuous; autonomous: True; modes: 3; state variables: 6; parameters: 23; derived parameters: 12.

**State Equations**

$$
\begin{aligned}
\dot{\xi} &= IE_{i} + \eta - \tau + K_{11} \left(- \xi + \operatorname{mode}_{dot}{\left(\xi,A_{ik} \right)}\right) + b_{i} \xi^{2} + c_{local} \xi - K_{12} \left(- \xi + \operatorname{mode}_{dot}{\left(\alpha,B_{ik} \right)}\right) - a_{i} \xi^{3} + \operatorname{mode}_{sum}{\left(c_{glob0} \right)} \\
\dot{\eta} &= c_{i} - \eta - d_{i} \xi^{2} \\
\dot{\tau} &= - m_{i} - r \tau + r s \xi \\
\dot{\alpha} &= II_{i} + \beta - \gamma + K_{21} \left(- \alpha + \operatorname{mode}_{dot}{\left(\xi,C_{ik} \right)}\right) + f_{i} \alpha^{2} + c_{local} \xi - e_{i} \alpha^{3} + \operatorname{mode}_{sum}{\left(c_{glob0} \right)} \\
\dot{\beta} &= h_{i} - \beta - p_{i} \alpha^{2} \\
\dot{\gamma} &= - n_{i} - \gamma r + \alpha r s
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags |
|:--------|:------------|:---------------------|:----------------|:-----------------|
| $\xi$ | 0.1 | differential (order 1) | [-4, 4] | coupling, recorded |
| $\eta$ | 0.1 | differential (order 1) | [-25, 20] | recorded |
| $\tau$ | 3 | differential (order 1) | [2, 10] | recorded |
| $\alpha$ | 0.1 | differential (order 1) | [-4, 4] | coupling |
| $\beta$ | 0.1 | differential (order 1) | [-20, 20] |  |
| $\gamma$ | 3 | differential (order 1) | [2, 10] |  |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:--------|-------------------------------------------:|:----------------|:--------------------------------------|
| $a$ | 1 | [0, 1] |  |
| $b$ | 3 | [0, 3] |  |
| $c$ | 1 | [0, 1] |  |
| $d$ | 5 | [2.5, 7.5] |  |
| $r$ | 0.006 | [0, 0.1] |  |
| $s$ | 4 | [2, 6] |  |
| $xo$ | -1.6 | [-2.4, -0.8] |  |
| $K_{11}$ | 0.5 | [0, 1] |  |
| $K_{12}$ | 0.1 | [0, 1] |  |
| $K_{21}$ | 0.15 | [0, 1] |  |
| $\mu$ | 3.3 | [1.1, 3.3] |  |
| $\sigma$ | 0.3 | [0, 1] |  |
| $A_{ik}$ | [[0.3328165811190223, 0.18525241779532714, 0.3328165811190241], [0.5984537933538554, 0.3331114447027479, 0.5984537933538587], [0.33281658111902046, 0.18525241779532614, 0.33281658111902235]] |  | Fixed SJ_2008 quadrature constant (A_ik). |
| $B_{ik}$ | [[0.3328165811190223, 0.5984537933538554, 0.33281658111902046], [0.18525241779532714, 0.3331114447027479, 0.18525241779532614], [0.3328165811190241, 0.5984537933538587, 0.33281658111902235]] |  | Fixed SJ_2008 quadrature constant (B_ik). |
| $C_{ik}$ | [[0.3328165811190223, 0.18525241779532714, 0.3328165811190241], [0.5984537933538554, 0.3331114447027479, 0.5984537933538587], [0.33281658111902046, 0.18525241779532614, 0.33281658111902235]] |  | Fixed SJ_2008 quadrature constant (C_ik). |
| $iV_{0}$ | [1.6668762461300366, 0.9278169186250886, 1.666876246130046] |  | Fixed SJ_2008 quadrature constant (iV0). |
| $iU_{0}$ | [1.6668762461300366, 0.9278169186250886, 1.666876246130046] |  | Fixed SJ_2008 quadrature constant (iU0). |
| $iV_{3}$ | [0.5999245608794813, 1.0777988414803623, 0.5999245608794778] |  | Fixed SJ_2008 quadrature constant (iV3). |
| $iU_{3}$ | [0.5999245608794813, 1.0777988414803623, 0.5999245608794778] |  | Fixed SJ_2008 quadrature constant (iU3). |
| $iV_{4}$ | [0.35990947874643836, 1.1616503426964113, 0.3599094787464342] |  | Fixed SJ_2008 quadrature constant (iV4). |
| $iU_{4}$ | [0.35990947874643836, 1.1616503426964113, 0.3599094787464342] |  | Fixed SJ_2008 quadrature constant (iU4). |
| $iZV$ | [-3.033148827134955, 1.3877787807814457e-17, 3.033148827134998] |  | Fixed SJ_2008 quadrature constant (iZV). |
| $iZU$ | [-3.033148827134955, 1.3877787807814457e-17, 3.033148827134998] |  | Fixed SJ_2008 quadrature constant (iZU). |

**Coupling Inputs**

c_glob0, c_glob1, local_coupling

**Derived Parameters**

$$
\begin{aligned}
IE_{i} &= \sqrt{\sigma} \left(iV_{0} \mu + iZV \sigma\right) \\[0.6em]
II_{i} &= \sqrt{\sigma} \left(iU_{0} \mu + iZU \sigma\right) \\[0.6em]
a_{i} &= \frac{a iV_{4}}{\sigma} \\[0.6em]
b_{i} &= \frac{b iV_{3}}{\sqrt{\sigma}} \\[0.6em]
c_{i} &= c iV_{0} \sqrt{\sigma} \\[0.6em]
d_{i} &= \frac{d iV_{3}}{\sqrt{\sigma}} \\[0.6em]
e_{i} &= \frac{a iU_{4}}{\sigma} \\[0.6em]
f_{i} &= \frac{b iU_{3}}{\sqrt{\sigma}} \\[0.6em]
h_{i} &= c iU_{0} \sqrt{\sigma} \\[0.6em]
m_{i} &= iV_{0} r s xo \sqrt{\sigma} \\[0.6em]
n_{i} &= iU_{0} r s xo \sqrt{\sigma} \\[0.6em]
p_{i} &= \frac{d iU_{3}}{\sqrt{\sigma}}
\end{aligned}
$$

**References**

- Citation key 'StefanescuJirsa2008' not found.
