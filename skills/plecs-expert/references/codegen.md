# codegen

PLECS Coder generates ANSI C from a schematic. Two targets: RSim (rapid sim, interpreted parameters) and Real-Time (inlined). Not wrapped in pyplecs — drive code-gen via PLECS GUI or direct RPC `plecs_rpc('plecs.generateCode', ...)`.

## Targets at a glance

<!-- BEGIN TABLE: codegeneration-table-0 -->

|  | RSim Target | Real-Time Target |
| --- | --- | --- |
| Purpose | Fast simulation, not in real time. | Simulation in real time. |
| Technique | Code holds a compressed circuit description. An interpreter reads it at run time. | Signal equations and state-space equations are direct ANSI C code. |
| Limitations | None | Naturally commutated devices and non-linear components: limited support. |
| Inlining | Tunable parameters possible, evaluated at run time. | All parameters fixed at compile time. |
| Deployment | Ship the PLECS RSim module with it. | No external dependencies. |
| Licensing | PLECS Coder license at build time: code then runs without a license. No Coder license at build time: PLECS license at run time. | PLECS Coder license at build time. |

_Source: https://docs.plexim.com/plecs/latest/codegeneration/_

<!-- END TABLE: codegeneration-table-0 -->

### Notes
- RSim ships everywhere with no extra deps but needs the RSim runtime DLL.
- Real-Time embeds zero deps in the C output. Best for HIL targets.

## RSim runtime libraries

<!-- BEGIN TABLE: codegeneration-table-1 -->

| Platform | Library Files |
| --- | --- |
| Windows 64-bit | plecs/bin/win64/plecsrsim.dll |
| Mac Intel 64-bit | plecs/bin/maci64/libplecsrsim.dylib |
| Linux 64-bit | plecs/bin/glnxa64/libplecsrsim.so |

_Source: https://docs.plexim.com/plecs/latest/codegeneration/_

<!-- END TABLE: codegeneration-table-1 -->

### Notes
- Ship the platform DLL/dylib/so next to the generated code when deploying RSim.

## Switching algorithm

How the coder resolves switch transitions in generated C. Iterative: small code, variable per-step time. Direct Look-up: bigger code, uniform per-step time.

<!-- BEGIN TABLE: codegeneration-switching-algorithm -->

| Name | Description |
| --- | --- |
| Iterative | Code iterates to find the switch states. A step with a switching event takes longer than a step without one. Poor fit for real time, because the slowest step limits the sample rate. |
| Direct Look-up | Code computes the switch states directly from the present states and inputs of the physical model and the gate signals. Code generation takes longer, because it covers each change from one switch combination to another. Run time per step is almost constant, with or without a switching event. |

_Source: https://docs.plexim.com/plecs/latest/codegeneration/_

<!-- END TABLE: codegeneration-switching-algorithm -->

### Notes
- Direct Look-up scales as O(2^n) over n switches in build time. Use for small switching topologies on real-time targets.
- Iterative scales linearly in build time. Variable execution time per step.

## Switch model in generated code

<!-- BEGIN TABLE: codegeneration-codegenswitchtypes -->

| Name | Description |
| --- | --- |
| Ideal switch model | Perfect short or open circuit between two terminals. Each one adds switching elements, so the counts of switch combinations and state-space matrices grow. |
| Non-ideal switch model | Fixed resistor parallel to a controlled current source. Matrices are the same for open and closed, so the count of combinations does not grow. Good for models with many switches. Inner logic covers forced and natural commutation. Source update rule: closed = voltage goes to zero, open = current goes to zero. Not perfect: closed acts as a small inductor, open as a small capacitor, both with series damping. Switch resistance and discretization step set these L and C values. Resistance: `Non-ideal switch resistance (code generation)` in the Simulation Parameters. Open switch leaks current, which can be too much at the fundamental frequency of an AC system. Some switches, such as the Breaker, can raise the impedance at one chosen frequency, which blocks the AC current at that frequency. |

_Source: https://docs.plexim.com/plecs/latest/codegeneration/_

<!-- END TABLE: codegeneration-codegenswitchtypes -->

### Notes
- Choice between ideal and non-ideal model: since PLECS 4.9.
- Ideal model = combinatorial state-space matrix per switching combination.
- Non-ideal model = constant matrix; cheap for many switches but adds leakage.

## Generated C entry points

The PLECS-Standalone code-gen output exposes these C functions. Wrap them in a sample-time loop on the target.

<!-- BEGIN TABLE: codegeneration-code-generation-with-plecs-standalone -->

| Name | Description |
| --- | --- |
| void model_initialize ( double time ) | Call one time at the start. Prepares internal data and sets the start value of the global clock. Components that depend on absolute time use this clock. |
| void model_step () void model_step ( int task_id ) | Call in every step. Moves the model one step on. Form with `task_id`: multi-tasking mode with more than one task. |
| void model_output () void model_output ( int task_id ) | Call in every step, before `model_update`. Computes the outputs of the step. Form with `task_id`: multi-tasking mode. |
| void model_update () void model_update ( int task_id ) | Call in every step, after `model_output`. Updates the internal states. Form with `task_id`: multi-tasking mode. |
| void model_terminate () | Call at the end. Frees resources that the simulation took. |

_Source: https://docs.plexim.com/plecs/latest/codegeneration/_

<!-- END TABLE: codegeneration-code-generation-with-plecs-standalone -->

### Notes
- Loop order: `model_initialize` → repeat (`model_output`, `model_update` OR single `model_step`) → `model_terminate`.
- Split output/update needed for low-latency I/O paths (DMA, DAC).

## Subsystems for code generation

Coder dialog: menu `Coder`, entry `Coder options…`. Menu needs a PLECS Coder license.

<!-- BEGIN TABLE: codegeneration-generating-code -->

| Name | Description |
| --- | --- |
| Code Generation subsystems | Select the subsystem, open `Execution settings…` (menu `Edit` > `Subsystem`, or context menu) and turn on `Enable code generation`. Other way: library block for a code generation subsystem. Turns on `Treat as atomic unit` and turns off `Minimize occurrence of algebraic loops`. No nesting: not possible if a parent or an inner subsystem has it on. |

_Source: https://docs.plexim.com/plecs/latest/codegeneration/_

<!-- END TABLE: codegeneration-generating-code -->

## General code-gen options

<!-- BEGIN TABLE: codegeneration-general -->

| Name | Description |
| --- | --- |
| Discretization method | Algorithm that discretizes the physical model equations. |
| Floating point format | Default type of floating point variables in the code: `float` or `double`. |
| Usage of absolute time | Action when a component needs absolute time: ignore, warning or error. The message names the components. Background: time = signed 64-bit tick counter, which keeps round-off small. The counter stops at its maximum, because a wrap to negative values would, for example, reset a Step block. With a 1 µs step this takes 292,271 years. |
| Base name | Prefix for file names and exported symbols (interface functions; input, output and parameter structs). Empty (default) = name of the model or subsystem. |
| Output directory | Folder for the generated files. Absolute, or relative to the model file. Default: `model_codegen` next to the model file. |

_Source: https://docs.plexim.com/plecs/latest/codegeneration/_

<!-- END TABLE: codegeneration-general -->

### Notes
- Default output dir = `<model>_codegen` next to `.plecs` file.
- Float vs double: pick float on MCU FPUs without 64-bit support.

## Parameter inlining

<!-- BEGIN TABLE: codegeneration-parameter-inlining -->

| Name | Description |
| --- | --- |
| Default behavior | `Inline parameter values`: numbers go directly into the code. Smaller and faster, but a new value needs new code and a new build. `Keep parameters tunable`: code reads values from a data structure, so they can change at run time without a build. |
| Exceptions | Components with the opposite of the default behavior. Drag a component from the schematic into the list to add it. `Remove` deletes the entry. `Show component` shows it in the schematic editor. |

_Source: https://docs.plexim.com/plecs/latest/codegeneration/_

<!-- END TABLE: codegeneration-parameter-inlining -->

### Notes
- Inline = smaller, faster, recompile to retune.
- Tunable = larger, slower, runtime-writable struct.

## Target options

<!-- BEGIN TABLE: codegeneration-target -->

| Name | Description |
| --- | --- |
| Generate separate output and update functions | On = `model_output` and `model_update` in place of `model_step`. Use it when outputs must be ready early in the task, for example for a DAC, a digital output, a logger or a DMA transfer. Since PLECS 4.5. |

_Source: https://docs.plexim.com/plecs/latest/codegeneration/_

<!-- END TABLE: codegeneration-target -->

## Scheduling — multi-tasking

<!-- BEGIN TABLE: codegeneration-scheduling -->

| Name | Description |
| --- | --- |
| Tasking mode | Single-tasking or multi-tasking. |
| Discretization step size | Base sample time of the code. Also discretizes the physical model equations and the continuous states of control blocks. Since PLECS 4.9. |
| Task configuration | Table of tasks, multi-tasking mode only. `Task name`: unique. `Sample time`: integer multiple of the base sample time, `0` = base sample time. `Core`: for targets with several cores. `CPU`: for targets with several processors, since PLECS 4.8. `Default`: task for blocks outside every Task Frame. Pairs of core and sample time are unique. Row 1 = base task (base sample time, core 0) and is locked in these columns. To assign blocks: put a Task Frame around them and choose the task in its dialog. Blocks can run slower than their task (integer multiple of its sample time) or be continuous. |
| Thermal model task | Multi-tasking only. Puts all thermal calculations into one task, usually on another core with a slower sample time, because switch losses take long to compute. Thermal task runs asynchronously. Limited to power modules set to `Sub-cycle average`. Default `use native task`: thermal model runs in step with its electrical model, as the Task Frames say. |

_Source: https://docs.plexim.com/plecs/latest/codegeneration/_

<!-- END TABLE: codegeneration-scheduling -->

### Notes
- Multi-tasking spawns one C task per row in the table.
- Sample time per task = integer multiple of base step. 0 means base.

## RT Box solvers

Three solvers for physical systems on the Plexim RT Box. Details per target: documentation of the RT Box target support package.

### CPU

Widest component range: electrical, mechanical, magnetic, thermal, control. All RT Box models.

<!-- BEGIN TABLE: codegeneration-cpu -->

| Name | Description |
| --- | --- |
| Time step | 1 µs or more, depends on model complexity. |
| Workflow | Default solver, needs no setting. Power converters: Plexim recommends the `Sub-cycle average` configuration (all Power Modules, some Nanostep components). |
| Switch model | Ideal by default. Non-ideal: set `Switch model (CPU code generation)` to `Non-ideal`, in components that have this parameter. |

_Source: https://docs.plexim.com/plecs/latest/codegeneration/_

<!-- END TABLE: codegeneration-cpu -->

### FlexArray

FPGA solver for electrical circuits. RT Box 2, 3 and 4.

<!-- BEGIN TABLE: codegeneration-flexarray -->

| Name | Description |
| --- | --- |
| Time step | 50 ns or more, depends on model complexity. |
| Workflow | In the Electrical Model Settings block, set `Target` to `FlexArray`. Only the electrical system moves there: control logic and other domains stay on the CPU. Power converters: Plexim recommends the `Sub-cycle average` configuration (all Power Modules, some Nanostep components). |
| Switch model | Non-ideal. |

_Source: https://docs.plexim.com/plecs/latest/codegeneration/_

<!-- END TABLE: codegeneration-flexarray -->

### Nanostep

FPGA solver for selected switched-mode converter topologies from the Nanostep library. All RT Box models.

<!-- BEGIN TABLE: codegeneration-nanostep -->

| Name | Description |
| --- | --- |
| Time step | Fixed. RT Box CE and 1: one solver, 7.5 ns. RT Box 2, 3 and 4: two solvers, 4 ns each. Each step samples the gate signals, updates the states and detects zero crossings. |
| Workflow | Build the converter from Nanostep library components. Where the choice exists, set the configuration to `Nanostep / Switched`. Signals: use the Nanostep Probe and Nanostep Scope blocks from the RT Box target support package. |
| Solver weight | Capacity: 3 units per solver. Weight `1` = one third of a solver, weight `3` = a full solver. Example RT Box 2 (two solvers): at most six components of weight `1`, or two of weight `3`. |
| Switch model | Ideal. |

_Source: https://docs.plexim.com/plecs/latest/codegeneration/_

<!-- END TABLE: codegeneration-nanostep -->

## Simulink Coder options (Blockset)

<!-- BEGIN TABLE: codegeneration-simulink-coder-options -->

| Name | Description |
| --- | --- |
| Code generation target | Default `auto` = PLECS sets the target to suit the active Simulink Coder target. |
| Inline circuit parameters for RSim target | RSim target. `on` = component parameters evaluated at compile time and inlined. `off` = evaluated at run time. |
| Generate license-free code (requires PLECS Coder license) | On = PLECS asks for a PLECS Coder license at build time. If it gets one, the RSim code runs without a PLECS license. If not, the program needs a PLECS license at run time. |
| Show code generation progress | On = progress window during code generation. `Cancel` or closing the window stops the process. |

_Source: https://docs.plexim.com/plecs/latest/codegeneration/_

<!-- END TABLE: codegeneration-simulink-coder-options -->
