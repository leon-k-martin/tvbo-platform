---
title: Build an experiment
access_level: public
sequence: 20
---

# Build an experiment

The builder is a row of columns: **Explore**, **Specify**, **YAML**, **Generate**, **Run** and **Share**. The switches at the top (**1**) open and close them. All columns show the same experiment, so a change in one is seen in the others at once.

![The builder with its switches, the Explore column and the map of the experiment marked](img/builder.webp)

## Explore: find a part

**Explore** (**2**) searches the curated models, networks, couplings, integrators and experiments, and lists the studies and simulation tools they go back to. It filters and sorts as the [Knowledge Graph](../knowledge-graph/list-view.md) does: choose a **Class** to list one kind only, and set that class's own filters under it. A click on a card shows the record, **Open** starts from an experiment, and **Use** puts a part into your experiment. A study or a tool has links to the paper or the project instead. **Open a file…** reads a YAML file from your computer.

## Specify: fill in the experiment

**Specify** (**3**) draws the experiment as a map. A box with a solid border is filled in, a dashed box with a plus sign can be added. Click a box to edit that part, for example the parameters and equations of the model under **Dynamics**. The path above the form leads back to the map.

![The model of the experiment opened in Specify](img/builder-model.webp)

**Figures** at the bottom draws the network, inside the surface of the brain where its nodes have coordinates, and the model on its own. **Undo** takes back the last change, and **New experiment** starts over from the example.

## YAML: check and edit the text

**YAML** shows the experiment as text and checks it against the schema as you type. Errors are listed with the place they are in. **Report** in the same column describes the experiment in words, equations and tables.

![The YAML column beside the map](img/builder-yaml.webp)

## Start from the Knowledge Graph

On the page or card of a model, a network or an experiment in the [Knowledge Graph](../knowledge-graph/index.md), choose **Open in Experiment Builder**. An experiment opens as it is; any other part is put into a new experiment.

Continue with [Export & run](export.md).
