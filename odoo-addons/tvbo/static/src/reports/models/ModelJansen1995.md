
**ModelJansen1995**

JR model with canonical parameters; long-range input is injected via a coupling term. Output is pyramidal potential difference.

type: neural_mass; system: continuous; autonomous: True; modes: 1; state variables: 6; parameters: 9; derived variables: 1; derived parameters: 4; functions: 1.

**State Equations**

$$
\begin{aligned}
\dot{y}_{0} &= y_{3} \\
\dot{y}_{3} &= - y_{0} a^{2} - 2 a y_{3} + A a \operatorname{Sigm}{\left(y_{1} - y_{2} \right)} \\
\dot{y}_{1} &= y_{4} \\
\dot{y}_{4} &= - y_{1} a^{2} - 2 a y_{4} + A a \left(c_{glob} + p + C_{2} \operatorname{Sigm}{\left(C_{1} y_{0} \right)}\right) \\
\dot{y}_{2} &= y_{5} \\
\dot{y}_{5} &= - y_{2} b^{2} - 2 b y_{5} + B C_{4} b \operatorname{Sigm}{\left(C_{3} y_{0} \right)}
\end{aligned}
$$

where

$$
\begin{aligned}
v_{pyr} &= y_{1} - y_{2}
\end{aligned}
$$

with

$$
\begin{aligned}
\operatorname{Sigm}{\left(v \right)} &= \frac{2 e_{0}}{1 + e^{r \left(v_{0} - v\right)}}
\end{aligned}
$$

**State Variables**

| Variable | Unit | Equation | Flags |
|:--------|:--------|:---------------------|:-----------------|
| $y_{0}$ | $\mathrm{mV}$ | differential (order 1) | recorded |
| $y_{3}$ | $\frac{\mathrm{mV}}{\mathrm{ms}}$ | differential (order 1) | recorded |
| $y_{1}$ | $\mathrm{mV}$ | differential (order 1) | coupling, recorded |
| $y_{4}$ | $\frac{\mathrm{mV}}{\mathrm{ms}}$ | differential (order 1) | recorded |
| $y_{2}$ | $\mathrm{mV}$ | differential (order 1) | coupling, recorded |
| $y_{5}$ | $\frac{\mathrm{mV}}{\mathrm{ms}}$ | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Unit |
|:--------|--------:|:--------|
| $A$ | 3.25 | $\mathrm{mV}$ |
| $B$ | 22 | $\mathrm{mV}$ |
| $C$ | 135 |  |
| $a$ | 0.1 | $\mathrm{ms}^{-1}$ |
| $b$ | 0.05 | $\mathrm{ms}^{-1}$ |
| $v_{0}$ | 6 | $\mathrm{mV}$ |
| $e_{0}$ | 0.0025 | $\mathrm{ms}^{-1}$ |
| $r$ | 0.56 | $\mathrm{mV}^{-1}$ |
| $p$ | 0.24 | $\mathrm{ms}^{-1}$ |

**Coupling Inputs**

| Input | Description |
|:--------|:-------------------------------------------|
| c_glob | Long-range input to the pyramidal population (pre-filter). |

**Derived Parameters**

$$
\begin{aligned}
C_{1} &= C \\
C_{2} &= 0.8 C \\
C_{3} &= 0.25 C \\
C_{4} &= 0.25 C
\end{aligned}
$$

**References**

- Jansen, B. H., & Rit, V. G. (1995). Electroencephalogram and visual evoked potential generation in a mathematical model of coupled cortical columns. *Biological Cybernetics*, *73*(4), 357–366. <https://doi.org/10.1007/bf00199471>
