---
title: Overview
nav_label: Experiment Builder
nav_order: 30
access_level: public
sequence: 10
summary: Assemble a runnable experiment and export it as YAML or code.
thumbnail: img/builder.webp
---

# The Experiment Builder

Assemble an experiment from a network, a local model, a coupling, an integrator and observations, and download it as validated YAML for the `tvbo` Python package or as code for a simulator. Open it at [`/tvbo/configurator`]({{base_url}}/tvbo/configurator). Building and downloading need no account; saving to your account does.

The builder is `tvbo-ui`, the same editor you can start on your own computer with `tvbo ui` or open in a notebook. There it also runs the experiment.

## Watch: build an experiment

<video class="o_docs_video" controls preload="metadata" poster="/tvbo_platform_docs/static/img/poster-tvbo-build-an-experiment.webp">
  <source src="/tvbo_platform_docs/static/video/tvbo-build-an-experiment.mp4" type="video/mp4"/>
  Your browser cannot play this video.
  <a href="/tvbo_platform_docs/static/video/tvbo-build-an-experiment.mp4">Download it</a>.
</video>

There are three ways to start, and you can mix them:

1. **From the example.** The builder opens with a complete whole-brain simulation. Change what you need.
2. **From a curated experiment.** Open one in the **Explore** column.
3. **From the Knowledge Graph.** Open a model, a network or an experiment in the builder from its page.

Continue with [Build an experiment](building.md), then [Export & run](export.md).
