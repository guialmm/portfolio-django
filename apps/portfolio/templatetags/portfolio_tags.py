from django import template

register = template.Library()

NODE_W, NODE_H = 100, 40
STEP_X, STEP_Y = 140, 90
PAD_Y = 15


def _layout(nodes, per_row):
    """Posições dos blocos e o traçado das setas entre blocos consecutivos."""
    placed = []
    for i, node in enumerate(nodes):
        row, col = divmod(i, per_row)
        placed.append({
            "i": i,
            "label": node["label"],
            "detail": node.get("detail", "") if isinstance(node.get("detail", ""), str) else "",
            "x": col * STEP_X,
            "y": PAD_Y + row * STEP_Y,
            "cx": col * STEP_X + NODE_W // 2,
            "cy": PAD_Y + row * STEP_Y + NODE_H // 2 + 4,
        })
    edges = []
    for a, b in zip(placed, placed[1:]):
        if a["y"] == b["y"]:
            mid_y = a["y"] + NODE_H // 2
            d = f"M{a['x'] + NODE_W} {mid_y}H{b['x']}"
        else:
            # quebra de linha: desce do bloco de cima e entra pelo topo do primeiro bloco da linha seguinte
            x1, y1 = a["x"] + NODE_W // 2, a["y"] + NODE_H
            x2, y2 = b["x"] + NODE_W // 2, b["y"]
            mid = (y1 + y2) // 2
            d = f"M{x1} {y1}V{mid}H{x2}V{y2}"
        edges.append({"i": a["i"], "d": d})
    cols = min(len(placed), per_row)
    rows = (len(placed) + per_row - 1) // per_row
    return placed, edges, cols * STEP_X - (STEP_X - NODE_W), PAD_Y * 2 + NODE_H + (rows - 1) * STEP_Y


@register.inclusion_tag("portfolio/_arch_diagram.html")
def arch_diagram(project, size="compact"):
    nodes = project.architecture_nodes()
    if not nodes:
        return {"nodes": []}
    per_row = 3 if size == "large" and len(nodes) >= 5 else len(nodes)
    placed, edges, width, height = _layout(nodes, per_row)
    return {
        "nodes": placed,
        "edges": edges,
        "uid": f"arch-{project.pk}",
        "size": size,
        "width": width,
        "height": height,
        "first_detail": placed[-1]["detail"] or placed[-1]["label"],
    }


@register.inclusion_tag("portfolio/_metrics.html")
def metrics(project):
    return {"items": project.metric_items()}


_asset_versions = {}


@register.simple_tag
def asset(path):
    """URL estática com ?v=<hash do conteúdo>, para o navegador baixar de novo após cada deploy."""
    import hashlib

    from django.contrib.staticfiles import finders
    from django.templatetags.static import static

    url = static(path)
    if path not in _asset_versions:
        found = finders.find(path)
        if not found:
            return url
        with open(found, "rb") as f:
            _asset_versions[path] = hashlib.md5(f.read()).hexdigest()[:10]
    return f"{url}?v={_asset_versions[path]}"


@register.simple_tag(takes_context=True)
def og_image(context, slug=None):
    """URL absoluta do card 1200×630 do projeto (static/img/og/<slug>.png), ou o card padrão."""
    from django.contrib.staticfiles import finders
    from django.templatetags.static import static

    name = f"img/og/{slug}.png" if slug and finders.find(f"img/og/{slug}.png") else "img/og/default.png"
    return context["request"].build_absolute_uri(static(name))
