
**ZetterbergJansen**

type: neural_mass; system: continuous; autonomous: True; modes: 1; state variables: 12; parameters: 18; derived variables: 4.

**State Equations**

$$
\begin{aligned}
\dot{v}_{1} &= y_{1} \\
\dot{v}_{2} &= y_{2} \\
\dot{v}_{3} &= y_{3} \\
\dot{v}_{4} &= y_{4} \\
\dot{v}_{5} &= y_{5} \\
\dot{v}_{6} &= y_{2} - y_{3} \\
\dot{v}_{7} &= y_{4} - y_{5} \\
\dot{y}_{1} &= - v_{1} ke^{2} - 2 ke y_{1} + He ke \left(\gamma_{1} \sigma_{v23} + \gamma_{1T} \left(U + coupled_{input}\right)\right) \\
\dot{y}_{2} &= - v_{2} ke^{2} - 2 ke y_{2} + He ke \left(\gamma_{2} \sigma_{v1} + \gamma_{2T} \left(P + coupled_{input}\right)\right) \\
\dot{y}_{3} &= - v_{3} ki^{2} - 2 ki y_{3} + Hi \gamma_{4} ki \sigma_{v45} \\
\dot{y}_{4} &= - v_{4} ke^{2} - 2 ke y_{4} + He ke \left(\gamma_{3} \sigma_{v23} + \gamma_{3T} \left(Q + coupled_{input}\right)\right) \\
\dot{y}_{5} &= - v_{5} ke^{2} - 2 ki y_{5} + Hi \gamma_{5} ki \sigma_{v45}
\end{aligned}
$$

where

$$
\begin{aligned}
coupled_{input} &= \frac{2 e_{0}}{1 + e^{\rho_{1} \left(\rho_{2} - c_{glob} - c_{local} v_{6}\right)}} \\[0.6em]
\sigma_{v1} &= \begin{cases} 0 & \text{for}\: \rho_{1} \left(\rho_{2} - v_{1}\right) > 709 \\\frac{2 e_{0}}{1 + e^{\rho_{1} \left(\rho_{2} - v_{1}\right)}} & \text{otherwise} \end{cases} \\[0.6em]
\sigma_{v23} &= \begin{cases} 0 & \text{for}\: \rho_{1} \left(\rho_{2} + v_{3} - v_{2}\right) > 709 \\\frac{2 e_{0}}{1 + e^{\rho_{1} \left(\rho_{2} + v_{3} - v_{2}\right)}} & \text{otherwise} \end{cases} \\[0.6em]
\sigma_{v45} &= \begin{cases} 0 & \text{for}\: \rho_{1} \left(\rho_{2} + v_{5} - v_{4}\right) > 709 \\\frac{2 e_{0}}{1 + e^{\rho_{1} \left(\rho_{2} + v_{5} - v_{4}\right)}} & \text{otherwise} \end{cases}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags |
|:--------|:------------|:---------------------|:----------------|:-----------------|
| $v_{1}$ | 0.1 | differential (order 1) | [-100, 100] | recorded |
| $v_{2}$ | 0.1 | differential (order 1) | [-100, 50] | recorded |
| $v_{3}$ | 0.1 | differential (order 1) | [-100, 6] | recorded |
| $v_{4}$ | 0.1 | differential (order 1) | [-100, 20] | recorded |
| $v_{5}$ | 0.1 | differential (order 1) | [-100, 20] | recorded |
| $v_{6}$ | 0.1 | differential (order 1) | [-100, 20] | coupling, recorded |
| $v_{7}$ | 0.1 | differential (order 1) | [-100, 20] | recorded |
| $y_{1}$ | 0.1 | differential (order 1) | [-500, 500] | recorded |
| $y_{2}$ | 0.1 | differential (order 1) | [-100, 6] | recorded |
| $y_{3}$ | 0.1 | differential (order 1) | [-100, 6] | recorded |
| $y_{4}$ | 0.1 | differential (order 1) | [-100, 20] | recorded |
| $y_{5}$ | 0.1 | differential (order 1) | [-500, 500] | recorded |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:--------|--------:|:--------------------------|:-------------------------------------------|
| $He$ | 3.25 | [2.6, 9.75], step=0.05 | Maximum amplitude of EPSP [mV] |
| $Hi$ | 22 | [17.6, 110], step=0.2 | Maximum amplitude of IPSP [mV] |
| $P$ | 0.12 | [0, 0.35], step=0.01 | Maximum firing rate to the pyramidal population [ms^-1] |
| $Q$ | 0.12 | [0, 0.35], step=0.01 | Maximum firing rate to the interneurons population [ms^-1] |
| $U$ | 0.12 | [0, 0.35], step=0.01 | Maximum firing rate to the stellate population [ms^-1] |
| $e_{0}$ | 0.0025 | [0.0013, 0.0037], step=1e-5 | Half of the maximum population mean firing rate [ms^-1] |
| $\gamma_{1T}$ | 1 | [0, 1000], step=5 | Coupling factor from the extrinisic input to the spiny stellate population |
| $\gamma_{1}$ | 135 | [65, 1350], step=5 | Average number of synapses between populations (pyramidal to stellate) |
| $\gamma_{2T}$ | 1 | [0, 1000], step=5 | Coupling factor from the extrinisic input to the pyramidal population |
| $\gamma_{2}$ | 108 | [0, 200], step=10 | Average number of synapses between populations (stellate to pyramidal) |
| $\gamma_{3T}$ | 1 | [0, 1000], step=5 | Coupling factor from the extrinisic input to the inhibitory population |
| $\gamma_{3}$ | 33.75 | [0, 200], step=10 | Connectivity constant (pyramidal to interneurons) |
| $\gamma_{4}$ | 33.75 | [0, 200], step=10 | Connectivity constant (interneurons to pyramidal) |
| $\gamma_{5}$ | 15 | [0, 100], step=10 | Connectivity constant (interneurons to interneurons) |
| $ke$ | 0.1 | [0.05, 0.15], step=0.01 | Reciprocal of the time constant of passive membrane and all         other spatially distributed delays in the dendritic network [ms^-1] |
| $ki$ | 0.05 | [0.025, 0.075], step=0.005 | Reciprocal of the time constant of passive membrane and all         other spatially distributed delays in the dendritic network [ms^-1] |
| $\rho_{1}$ | 0.56 | [0.28, 0.84], step=0.01 | Steepness of the sigmoidal transformation [mV^-1] |
| $\rho_{2}$ | 6 | [3.12, 10], step=0.02 | Firing threshold (PSP) for which a 50% firing rate is achieved |

**Coupling Inputs**

c_glob, local_coupling

**References**

- Zetterberg, L. H., & Jansen, B. H. (1978). A model for the interrelationship between EEG and evoked potentials. *Biological Cybernetics*.
