<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/banner-dark.png">
    <img src="assets/readme/banner-light.png" alt="WSP Studio: a weight grid with one block edited and the gate marked as passed." width="100%">
  </picture>
</p>

<p align="center">
  <a href="https://wspstudio.io">wspstudio.io</a>&nbsp;&middot;&nbsp;
  <a href="https://wspstudio.io/#early-access">Early access</a>&nbsp;&middot;&nbsp;
  <a href="https://wspstudio.io/weight-space-programming/">What is weight-space programming?</a>&nbsp;&middot;&nbsp;
  <a href="https://wspstudio.io/security/">Security</a>
</p>

WSP Studio is a workbench for [weight-space programming](https://wspstudio.io/weight-space-programming/). Point it at a model that fails in a way you can measure. An AI agent writes small programs that edit the model's weights directly, each program runs in a sandbox, and a test gate compares the result with the original before anyone can approve it. It is in development; [early access](https://wspstudio.io/#early-access) opens in stages for ML teams.

## How a fix ships

1. Import a model: safetensors, a PyTorch state dict or a Hugging Face model.
2. Describe the failure: the cases it gets wrong, a regression suite and a held-out set.
3. The agent writes candidate weight programs. It never sees the held-out set.
4. Each candidate runs in a sandbox and must pass the gate.
5. A reviewer approves it, and Studio exports the patched model, the program and a signed manifest.

```python
# A weight program: weights in, edited weights out
def program(weights, ctx):
    r = ctx.load_vector("loop_direction.npy")
    r = r / np.linalg.norm(r)
    W = weights["layers.15.mlp.down_proj.weight"]
    weights["layers.15.mlp.down_proj.weight"] = W - np.outer(r, r @ W)
    return weights
```

## Reading on weight-space programming

- [What is weight-space programming? A practical guide](https://wspstudio.io/weight-space-programming/)
- [Weight-space programming, the original MIT CSAIL post](https://rikiyat.github.io/blog/weight-space-programming/)
- [WeightCode: installing capabilities through weight programs](https://arxiv.org/abs/2611.25476)
- [WeightBench: evaluating language models as weight-space programmers](https://arxiv.org/abs/2611.18553)
- [Generalization, explainability and limitation of weight-space programming](https://arxiv.org/abs/2611.37841)
- [How WSP Studio handles security and data](https://wspstudio.io/security/)

<sub>Questions: <a href="mailto:support@wspstudio.io">support@wspstudio.io</a>. Security reports: <a href="mailto:security@wspstudio.io">security@wspstudio.io</a>.</sub>
