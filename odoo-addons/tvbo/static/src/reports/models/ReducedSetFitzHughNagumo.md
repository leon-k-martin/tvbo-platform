
**ReducedSetFitzHughNagumo**

Reduced set of FitzHugh-Nagumo oscillators (Stefanescu & Jirsa 2008); 3 modes coupled via mode-mixing matrices with Gaussian-quadrature coefficients recomputed from mu/sigma.

type: neural_mass; system: continuous; autonomous: True; modes: 3; state variables: 4; parameters: 17; derived parameters: 6.

**State Equations**

$$
\begin{aligned}
\dot{\xi} &= K_{11} \left(- \xi + \operatorname{mode}_{dot}{\left(\xi,Aik \right)}\right) + \tau \left(IE_{i} + c_{local} \xi + \operatorname{mode}_{sum}{\left(c_{glob0} \right)}\right) + \tau \left(\xi - \eta - \frac{e_{i} \xi^{3}}{3}\right) - K_{12} \left(- \xi + \operatorname{mode}_{dot}{\left(\alpha,Bik \right)}\right) \\[0.6em]
\dot{\eta} &= \frac{m_{i} + \xi - b \eta}{\tau} \\[0.6em]
\dot{\alpha} &= K_{21} \left(- \alpha + \operatorname{mode}_{dot}{\left(\xi,Cik \right)}\right) + \tau \left(II_{i} + c_{local} \xi + \operatorname{mode}_{sum}{\left(c_{glob0} \right)}\right) + \tau \left(\alpha - \beta - \frac{f_{i} \alpha^{3}}{3}\right) \\[0.6em]
\dot{\beta} &= \frac{\alpha + n_{i} - b \beta}{\tau}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags |
|:--------|:------------|:---------------------|:----------------|:-----------------|
| $\xi$ | 0.1 | differential (order 1) | [-4, 4] | coupling, recorded |
| $\eta$ | 0.1 | differential (order 1) | [-3, 3] |  |
| $\alpha$ | 0.1 | differential (order 1) | [-4, 4] | coupling, recorded |
| $\beta$ | 0.1 | differential (order 1) | [-3, 3] |  |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:--------|-------------------------------------------:|:----------------|:--------------------------------------|
| $\tau$ | 3 | [1.5, 4.5] |  |
| $a$ | 0.45 | [0, 1] |  |
| $b$ | 0.9 | [0, 1] |  |
| $K_{11}$ | 0.5 | [0, 1] |  |
| $K_{12}$ | 0.15 | [0, 1] |  |
| $K_{21}$ | 0.15 | [0, 1] |  |
| $\mu$ | 0 | [0, 1] |  |
| $\sigma$ | 0.35 | [0, 1] |  |
| $Aik$ | [[0.3328165811190223, 0.18525241779532714, 0.3328165811190241], [0.5984537933538554, 0.3331114447027479, 0.5984537933538587], [0.33281658111902046, 0.18525241779532614, 0.33281658111902235]] |  | Fixed SJ_2008 quadrature constant (Aik). |
| $Bik$ | [[0.3328165811190223, 0.5984537933538554, 0.33281658111902046], [0.18525241779532714, 0.3331114447027479, 0.18525241779532614], [0.3328165811190241, 0.5984537933538587, 0.33281658111902235]] |  | Fixed SJ_2008 quadrature constant (Bik). |
| $Cik$ | [[0.3328165811190223, 0.18525241779532714, 0.3328165811190241], [0.5984537933538554, 0.3331114447027479, 0.5984537933538587], [0.33281658111902046, 0.18525241779532614, 0.33281658111902235]] |  | Fixed SJ_2008 quadrature constant (Cik). |
| $iV_{0}$ | [1.6668762461300366, 0.9278169186250886, 1.666876246130046] |  | Fixed SJ_2008 quadrature constant (iV0). |
| $iU_{0}$ | [1.6668762461300366, 0.9278169186250886, 1.666876246130046] |  | Fixed SJ_2008 quadrature constant (iU0). |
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
e_{i} &= \frac{iV_{4}}{\sigma} \\[0.6em]
f_{i} &= \frac{iU_{4}}{\sigma} \\[0.6em]
m_{i} &= a iV_{0} \sqrt{\sigma} \\[0.6em]
n_{i} &= a iU_{0} \sqrt{\sigma}
\end{aligned}
$$

**References**

- Citation key 'StefanescuJirsa2008' not found.
