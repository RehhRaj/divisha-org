from django import forms
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from kernel.policy import (
    EDIT_SITE, PUBLISH_SITE, TenantContext, accessible_tenant_ids, allowed,
)
from tenancy.models import Tenant

from .models import Website
from .navigation import resolve_navigation
from .registry import menu_choices, template_choices
from .services import MENU_FIELDS, read_site, update_site


class DraftForm(forms.ModelForm):
    draft_whatsapp_number = forms.CharField(
        required=False,
        label="Public WhatsApp number",
        help_text=(
            "For India (+91), enter your 10-digit mobile number. "
            "For another country, enter + followed by the country code and number. "
            "Leave blank to hide WhatsApp."
            ),

        widget=forms.TextInput(attrs={"type": "tel", "autocomplete": "tel"}),
    )

    def clean_draft_cards(self):
        return self.cleaned_data.get("draft_cards") or []

    def clean_draft_whatsapp_number(self):
        value = "".join(self.cleaned_data["draft_whatsapp_number"].split())
        number = value.removeprefix("+")

        if (
            not value.startswith("+")
            and number.isascii()
            and number.isdigit()
            and len(number) == 10
            and number != self.instance.draft_whatsapp_number
        ):
            return f"91{number}"

        return number


    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        business_type = self.instance.tenant.business_type.slug
        self.fields["template"].choices = template_choices(business_type)
        self.fields["template"].label = "Theme / palette"
        self.fields["draft_design"].label = "Page layout"
        self.fields["draft_cards"].label = "Featured cards"
        self.fields["draft_cards"].help_text = 'JSON list: [{"name":"Item", "detail":"Price or description", "image_url":"https://..."}]'
        self.fields["draft_story_image_url"].label = "Story image HTTPS URL"
        self.fields["draft_menu_style"] = forms.ChoiceField(
            choices=menu_choices(business_type), required=False, label="Storefront Style",
        )
        self.fields["draft_logo_url"].label = "Logo HTTPS URL"
        self.fields["draft_announcement"].label = "Announcement (Brand Store)"

        self.fields["draft_hero_image_url"].label = "Hero image HTTPS URL"
        self.fields["draft_hero_image_url"].help_text = "Use a direct image URL for the homepage banner."


        # self.fields["draft_whatsapp_number"].label = "Public WhatsApp number"
        # self.fields["draft_whatsapp_number"].help_text = (
        #     "Include the country code and digits only. Leave blank to hide WhatsApp."
        # )



        offering_labels = {
            "restau": "Menu items",
            "edu": "Programmes",
            "tour": "Tour packages",
        }
        offering_help = {
            "restau": "Enter one menu item per line. Example: Paneer Tikka | ₹240.",
            "edu": "Enter one programme per line. Example: Class 6 admissions | Open from 1 August.",
            "tour": "Enter one package per line. Example: Manali Weekend | 3 days, 2 nights.",
        }

        offerings_field = self.fields["draft_offerings"]
        offerings_field.label = offering_labels.get(business_type, "Offerings")
        offerings_field.help_text = offering_help.get(
            business_type,
            "Enter one offering per line. Add an optional detail after |.",
        )

        self.fields["draft_favicon_url"].label = "Favicon URL"
        self.fields["draft_hours"].label = "Opening hours"
        self.fields["draft_contact"].label = "Address and contact details"
        self.fields["draft_contact"].help_text = "Put each phone number or email address on its own line to make it clickable."





    class Meta:
        model = Website
        fields = [
            "draft_title", "draft_description", "template", "draft_offerings",
            "draft_hours", "draft_contact", "draft_favicon_url",
            *(f"draft_{name}" for name in MENU_FIELDS),
        ]


@login_required
def panel_index(request):
    tenants = Tenant.objects.filter(pk__in=accessible_tenant_ids(request.user)).order_by("name")
    return render(request, "websites/index.html", {"tenants": tenants})


@login_required
@require_http_methods(["GET", "POST"])
def panel(request, slug):
    tenant = get_object_or_404(
        Tenant, slug=slug, pk__in=accessible_tenant_ids(request.user),
    )
    context = TenantContext(tenant.pk, request.user.pk, request.request_id)
    site = read_site(context)
    form = DraftForm(instance=site)
    preview = None
    if request.method == "POST":
        if request.POST.get("action") == "publish":


            update_site(context, PUBLISH_SITE)
            return redirect("tenant-panel", slug=slug)
        fields = request.POST.copy()

        if "template" not in fields:
            fields["template"] = site.template

        optional_fields = (
            "draft_offerings",
            "draft_hours",
            "draft_contact",
            "draft_favicon_url",
            *(f"draft_{name}" for name in MENU_FIELDS),
        )
        for field in optional_fields:
            if field not in fields:
                value = getattr(site, field)
                if field == "draft_cards":
                    import json
                    value = json.dumps(value)
                fields[field] = value

        form = DraftForm(fields, instance=site)
        if request.POST.get("action") == "preview":
            if not allowed(context, EDIT_SITE):
                raise PermissionDenied
            if form.is_valid():
                preview = {"navigation": resolve_navigation(form.instance, published=False)}
        elif form.is_valid():
            for field in ("template", *optional_fields):
                if field not in request.POST:
                    form.cleaned_data.pop(field)
            update_site(context, EDIT_SITE, form.cleaned_data)



            return redirect("tenant-panel", slug=slug)
    return render(request, "websites/panel.html", {
        "tenant": tenant, "form": form, "site": site,
        "preview": preview,
        "can_edit": allowed(context, EDIT_SITE),
        "can_publish": allowed(context, PUBLISH_SITE),
    })
