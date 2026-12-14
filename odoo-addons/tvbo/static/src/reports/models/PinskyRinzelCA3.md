
**PinskyRinzelCA3**

type: spiking; system: continuous; autonomous: True; modes: 1; state variables: 10; parameters: 16; derived variables: 14.

**State Equations**

$$
\begin{aligned}
\dot{Vs} &= \frac{\frac{iSoma}{pp} - gLs \left(Vs - eL\right) + \frac{gc \left(Vd - Vs\right)}{pp} - gKdr ns \left(Vs - eK\right) - gNa hs minf_{s}^{2} \left(Vs - eNa\right)}{cm} \\[0.6em]
\dot{Vd} &= \frac{- ICa_{d} + \frac{iDend}{1 - pp} - gLd \left(Vd - eL\right) + \frac{gc \left(Vs - Vd\right)}{1 - pp} - gKahp qd \left(Vd - eK\right) - cd \chi_{d} gKC \left(Vd - eK\right)}{cm} \\[0.6em]
\dot{Cad} &= - 0.13 ICa_{d} - 0.075 Cad \\[0.6em]
\dot{hs} &= \alpha_{hs} - hs \left(\alpha_{hs} + \beta_{hs}\right) \\[0.6em]
\dot{ns} &= \alpha_{ns} - ns \left(\alpha_{ns} + \beta_{ns}\right) \\[0.6em]
\dot{sd} &= \alpha_{sd} - sd \left(\alpha_{sd} + \beta_{sd}\right) \\[0.6em]
\dot{cd} &= \alpha_{cd} - cd \left(\alpha_{cd} + \beta_{cd}\right) \\[0.6em]
\dot{qd} &= \alpha_{qd} - qd \left(0.001 + \alpha_{qd}\right) \\[0.6em]
\dot{Si} &= - 0.00666666666666667 Si \\[0.6em]
\dot{Wi} &= - 0.5 Wi
\end{aligned}
$$

where

$$
\begin{aligned}
ICa_{d} &= gCa sd^{2} \left(Vd - eCa\right) \\[0.6em]
\alpha_{cd} &= \begin{cases} 0.684443445486297 e^{0.0538720538720539 Vd} & \text{for}\: Vd < -10 \\0.275729683468338 e^{- 0.037037037037037 Vd} & \text{otherwise} \end{cases} \\[0.6em]
\alpha_{hs} &= 0.0117416385561416 e^{- 0.0555555555555556 Vs} \\[0.6em]
\alpha_{ms} &= \begin{cases} 0.08 & \text{for}\: Vs = -46.9 \\\frac{-15.008 - 0.32 Vs}{-1 + 8.08904403605717 \cdot 10^{-6} e^{- 0.25 Vs}} & \text{otherwise} \end{cases} \\[0.6em]
\alpha_{ns} &= \begin{cases} 0.0032 & \text{for}\: Vs = -24.9 \\\frac{-0.3984 - 0.016 Vs}{-1 + 0.00687406255749625 e^{- 0.2 Vs}} & \text{otherwise} \end{cases} \\[0.6em]
\alpha_{qd} &= \min\left(0.01, 2.0 \cdot 10^{-5} Cad\right) \\[0.6em]
\alpha_{sd} &= \frac{1.6}{1 + 1.43332941456034 e^{- 0.072 Vd}} \\[0.6em]
\beta_{hs} &= \frac{4}{1 + 0.0183156388887342 e^{- 0.2 Vs}} \\[0.6em]
\beta_{ms} &= \begin{cases} 0.056 & \text{for}\: Vs = -19.9 \\\frac{5.572 + 0.28 Vs}{-1 + 53.5170342274912 e^{0.2 Vs}} & \text{otherwise} \end{cases} \\[0.6em]
\beta_{ns} &= 0.0919698602928606 e^{- 0.025 Vs} \\[0.6em]
\beta_{sd} &= \begin{cases} 0.004 & \text{for}\: Vd = -8.9 \\\frac{0.178 + 0.02 Vd}{-1 + 5.92985641859115 e^{0.2 Vd}} & \text{otherwise} \end{cases} \\[0.6em]
\chi_{d} &= \min\left(1, 0.004 Cad\right) \\[0.6em]
\beta_{cd} &= \begin{cases} - \alpha_{cd} + 0.275729683468338 e^{- 0.037037037037037 Vd} & \text{for}\: Vd < -10 \\0 & \text{otherwise} \end{cases} \\[0.6em]
minf_{s} &= \frac{\alpha_{ms}}{\alpha_{ms} + \beta_{ms}}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $Vs$ | -60 | differential (order 1) | recorded |
| $Vd$ | -60 | differential (order 1) | recorded |
| $Cad$ | 0 | differential (order 1) | recorded |
| $hs$ | 0.999 | differential (order 1) | recorded |
| $ns$ | 0.001 | differential (order 1) | recorded |
| $sd$ | 0.009 | differential (order 1) | recorded |
| $cd$ | 0.007 | differential (order 1) | recorded |
| $qd$ | 0 | differential (order 1) | recorded |
| $Si$ | 0 | differential (order 1) | recorded |
| $Wi$ | 0 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value |
|:--------|--------:|
| $iSoma$ | 0.75 |
| $iDend$ | 0 |
| $gLs$ | 0.1 |
| $gLd$ | 0.1 |
| $gNa$ | 30 |
| $gKdr$ | 15 |
| $gCa$ | 10 |
| $gKahp$ | 0.8 |
| $gKC$ | 15 |
| $gc$ | 2.1 |
| $eNa$ | 60 |
| $eCa$ | 80 |
| $eK$ | -75 |
| $eL$ | -60 |
| $pp$ | 0.5 |
| $cm$ | 3 |

