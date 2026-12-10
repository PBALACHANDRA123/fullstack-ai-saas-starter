"""Project hypothetical model usage and charges per tenant."""

def integer(value):
    if type(value) is not int or not 0 <= value <= 1000000000:
        raise ValueError("Counts and rates must be integers between 0 and one billion")
    return value

def evaluate(payload):
    if not isinstance(payload, dict):
        raise ValueError("Expected an object")
    tenants, requests = payload["tenants"], payload["requests"]
    if not isinstance(tenants, dict) or not 1 <= len(tenants) <= 100:
        raise ValueError("Provide 1–100 tenant quotas")
    if not isinstance(requests, list) or len(requests) > 500:
        raise ValueError("Provide up to 500 usage records")
    remaining = {name: integer(limit) for name, limit in tenants.items()}
    input_rate, output_rate = integer(payload["input_rate"]), integer(payload["output_rate"])
    outcomes = []
    seen = set()
    for request in requests:
        identifier, tenant = request["id"], request["tenant"]
        if not isinstance(identifier, str) or not 1 <= len(identifier) <= 100 or identifier in seen:
            raise ValueError("Provide unique request IDs")
        if not isinstance(tenant, str) or tenant not in remaining:
            raise ValueError("Unknown tenant")
        seen.add(identifier)
        inputs, outputs = integer(request["input_tokens"]), integer(request["output_tokens"])
        tokens = inputs + outputs
        accepted = tokens <= remaining[tenant]
        charge = 0
        if accepted:
            remaining[tenant] -= tokens
            charge = inputs * input_rate + outputs * output_rate
        outcomes.append({"id": identifier, "accepted": accepted, "charge_microunits": charge})
    return {"requests": outcomes, "remaining_tokens": remaining}
