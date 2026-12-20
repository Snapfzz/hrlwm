"""Illustrative decimal tensor bytes and binary KV memory. No allocation."""
import json


def estimate(parameters=10**9, layers=16, kv_heads=8, head_dim=64,
             tokens=8192, batch=1, element_bytes=2):
    dims = (parameters, layers, kv_heads, head_dim, tokens, batch, element_bytes)
    if any(type(x) is not int or x < 1 for x in dims):
        raise ValueError("positive integers required")
    return dict(fp32=4*parameters, bf16=2*parameters, int8=parameters,
                int4_packed=(parameters+1)//2, adam_mixed=16*parameters,
                kv_bytes=2*layers*kv_heads*head_dim*tokens*batch*element_bytes)


if __name__ == "__main__":
    print(json.dumps({b: estimate(batch=b) for b in (1, 16)}, indent=2))
