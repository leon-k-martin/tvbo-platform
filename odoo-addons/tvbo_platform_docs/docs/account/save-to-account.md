---
title: Save to your account
access_level: public
sequence: 30
---

# Save models & experiments to your account

Once you log in, your models and experiments live under **Models and experiments**, and you can issue API keys for scripts.

## Save and find your work

In the [Experiment Builder](../experiment-builder/index.md), open the **Share** column. There you save the whole experiment, or only its model, with **Save privately**. If you are not logged in, use the link there: what you changed is still open afterwards. Saving again updates what you saved. After you change the name, the builder asks whether to rename what you saved or to save a new one, and it asks before it takes something public off the site.

![The Share column with the two ways to save](img/builder-share.webp)

Everything you saved is listed in the left menu of your dashboard under **Models and experiments** ([`/my/models`]({{base_url}}/my/models)). The name of an entry (**1**) opens its page, with its equations and downloads; **Edit** opens it in the builder.

You can also save experiments and models from Python with the REST API, so that a collaborator can reproduce your run by its id. See [Retrieve & store via the API](../python-package/api.md).

![My models and experiments, with a saved model and its Share button marked](img/my-models.webp)

## Share or publish

What you save stays **private** to you. There are two separate ways to let others in:

- **Share with a colleague** (**2**) gives one person access at once. It does not become public.
- **Submit for review** (**3**) asks to **publish** it to everyone. It is checked automatically and by a reviewer before it appears in the [Knowledge Graph]({{base_url}}/tvbo/kg).

Both are managed from **Models and experiments**. See [Share &amp; publish](publishing.md) for the steps, the checks, and how to do the same from Python.

## API keys

Name a key (**1**) and click **Create key** (**2**) at
[`/my/api-keys`]({{base_url}}/my/api-keys). The raw key is shown **once**, so copy
it then. Use it as a bearer token to pull and push your models **and experiments**
from Python: see [Retrieve & store via the API](../python-package/api.md) for the
endpoints and ready-to-run code.

![Creating an API key](img/api-keys.webp)

!!! warning "Treat keys like passwords"
    An API key grants access to your account. Copy it when shown, store it safely,
    and revoke it if exposed.
