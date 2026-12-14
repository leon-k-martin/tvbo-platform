
**IkedaMap**

Ikeda map modeling light propagation in a ring cavity with nonlinear phase; exhibits rich strange attractors.

type: generic; system: discrete; autonomous: True; modes: 1; state variables: 2; parameters: 4; derived variables: 1.

**State Equations**

$$
\begin{aligned}
x &= a + b \left(x \cos{\left(\theta \right)} - y \sin{\left(\theta \right)}\right) \\
y &= b \left(x \sin{\left(\theta \right)} + y \cos{\left(\theta \right)}\right)
\end{aligned}
$$

where

$$
\begin{aligned}
\theta &= c - \frac{d}{1 + x^{2} + y^{2}}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | 1 | differential (order 1) | recorded |
| $y$ | 1 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:--------------------------|
| $a$ | 1 | Constant bias a. |
| $b$ | 1 | Linear scaling b. |
| $c$ | 0.4 | Phase offset c. |
| $d$ | 6 | Phase nonlinearity scale d. |

**References**

- Skiadas, C. H. (2008). Chaotic Modelling and Simulation: Analysis of Chaotic Models, Attractors and Forms. CRC Press.
