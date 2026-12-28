---
title: Export & run
access_level: public
sequence: 30
---

# Export & run

Open the **Share** column of the builder. **Download YAML** saves the experiment as one file, once it passes the check against the schema.

The page of a saved or curated experiment in the Knowledge Graph also offers **Download**: the YAML alone, or a zip with the YAML and its connectome as an HDF5 file.

## Get the code

Open **Generate** and choose a format, for example The Virtual Brain, tvboptim, JAX or Julia. The code appears below, ready to copy or download. A format that does not fit the experiment says why, for example that it needs another integration method. The platform writes no code for an experiment that brings Python code or files of its own: download its YAML and use `tvbo` on your computer.

## Run it in Python

The platform does not run experiments. Download one and run it on your own computer with the `tvbo` package:

```bash
pip install tvbo
```

```python
from tvbo import SimulationExperiment

experiment = SimulationExperiment.from_file("experiment.yaml")
result = experiment.run()
result.plot()
```

A run produces regional time series you can plot:

![Simulated regional time series](img/demo_model_ts.webp)

## Watch: running an exported experiment

<video class="o_docs_video" controls preload="metadata" poster="/tvbo_platform_docs/static/img/poster-tvbo-run-in-python.webp">
  <source src="/tvbo_platform_docs/static/video/tvbo-run-in-python.mp4" type="video/mp4"/>
  Your browser cannot play this video.
  <a href="/tvbo_platform_docs/static/video/tvbo-run-in-python.mp4">Download it</a>.
</video>

The [Python package](../python-package/index.md) section has the full API. Signed in, you can also save the experiment to your account. See [Save to your account](../account/save-to-account.md).
