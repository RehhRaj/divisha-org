from .registry import BUSINESS_MENU_PRESETS, DEFAULT_MENU, MENU_PRESETS, TEMPLATE_MENU_DEFAULTS


def resolve_navigation(site, *, published):
    business_type = site.tenant.business_type.slug
    prefix = "published" if published else "draft"
    preset = getattr(site, f"{prefix}_menu_style")
    allowed_presets = BUSINESS_MENU_PRESETS.get(business_type, ())
    if not preset or not allowed_presets:
        return None
    if preset == DEFAULT_MENU:
        template = site.published_template if published else site.template
        preset = TEMPLATE_MENU_DEFAULTS.get(template, allowed_presets[0])
    if preset not in allowed_presets:
        return None

    _, items, bottom_bar = MENU_PRESETS[preset]
    offering_label = {"restau": "Menu", "edu": "Programmes", "tour": "Packages"}[business_type]
    destinations = {"home": ("Home", "#home")}
    if getattr(site, f"{prefix}_offerings").strip() or getattr(site, f"{prefix}_cards"):
        destinations["offerings"] = (offering_label, "#offerings")
    if getattr(site, f"{prefix}_description").strip():
        destinations["about"] = ("About", "#about")
    if getattr(site, f"{prefix}_contact").strip():
        destinations["contact"] = ("Contact", "#contact")
    links = [
        {"label": destinations[item][0], "href": destinations[item][1]}
        for item in items if item in destinations
    ]
    return {
        "style": preset,
        "logo_url": getattr(site, f"{prefix}_logo_url") or None,
        "announcement": getattr(site, f"{prefix}_announcement").strip() if preset == "brand-store" else "",
        "links": links,
        "mobile_bottom_bar": bottom_bar and len(links) > 1,
    }
