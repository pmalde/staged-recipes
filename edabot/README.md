# EDABot

Equity Derivatives Analytics Bot that can fetch market data, compute option analytics (Black–Scholes, greeks, implied vol), visualize smiles/term structures/surfaces, and generate runnable analysis scripts from YAML recipes.

## Install

```bash
pip install -e .
```

## CLI usage

```bash
edabot --help
```

## Recipes

See `recipes/` for examples. Use `edabot codegen run --recipe recipes/example/meta.yaml` to generate and run a script.
