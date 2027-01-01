"""Select only explicitly verified free, connected models."""
def select(models, agent, manual=None):
    eligible = [m for m in models if m.get("free_verified") is True
                and m.get("connected") is True and m.get("available") is True
                and agent in m.get("agents", [])]
    if manual is not None:
        eligible = [m for m in eligible if m["id"] == manual]
    if not eligible:
        raise RuntimeError("No eligible free model; execution stopped")
    return eligible[0]["id"]
