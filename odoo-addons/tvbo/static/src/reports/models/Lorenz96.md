
**Lorenz96**

Ten-dimensional explicit expansion of the Lorenz-96 system: dx_i/dt = (x_{i+1} - x_{i-2}) x_{i-1} - x_i + F with cyclic indices modulo N (here N=10 unrolled to avoid symbolic indexing that the current parser cannot interpret). Initial conditions follow the Julia reference default u0 = range(0; length=N, step=0.1) i.e. x_i(0) = 0.1*i.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 10; parameters: 2.

**State Equations**

$$
\begin{aligned}
\dot{x}_{0} &= F - x_{0} + x_{9} \left(x_{1} - x_{8}\right) \\
\dot{x}_{1} &= F - x_{1} + x_{0} \left(x_{2} - x_{9}\right) \\
\dot{x}_{2} &= F - x_{2} + x_{1} \left(x_{3} - x_{0}\right) \\
\dot{x}_{3} &= F - x_{3} + x_{2} \left(x_{4} - x_{1}\right) \\
\dot{x}_{4} &= F - x_{4} + x_{3} \left(x_{5} - x_{2}\right) \\
\dot{x}_{5} &= F - x_{5} + x_{4} \left(x_{6} - x_{3}\right) \\
\dot{x}_{6} &= F - x_{6} + x_{5} \left(x_{7} - x_{4}\right) \\
\dot{x}_{7} &= F - x_{7} + x_{6} \left(x_{8} - x_{5}\right) \\
\dot{x}_{8} &= F - x_{8} + x_{7} \left(x_{9} - x_{6}\right) \\
\dot{x}_{9} &= F - x_{9} + x_{8} \left(x_{0} - x_{7}\right)
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x_{0}$ | 0 | differential (order 1) | recorded |
| $x_{1}$ | 0.1 | differential (order 1) | recorded |
| $x_{2}$ | 0.2 | differential (order 1) | recorded |
| $x_{3}$ | 0.3 | differential (order 1) | recorded |
| $x_{4}$ | 0.4 | differential (order 1) | recorded |
| $x_{5}$ | 0.5 | differential (order 1) | recorded |
| $x_{6}$ | 0.6 | differential (order 1) | recorded |
| $x_{7}$ | 0.7 | differential (order 1) | recorded |
| $x_{8}$ | 0.8 | differential (order 1) | recorded |
| $x_{9}$ | 0.9 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-------------------------------------------|
| $F$ | 0.01 | Constant large-scale forcing. |
| $N$ | 10 | Number of state variables (dimension explicitly expanded below). |

**References**

- Lorenz, E. N. (1996). Predictability: A Problem Partly Solved. *Proc. Seminar on Predictability*. <https://doi.org/10.1017/cbo9780511617652.004>
