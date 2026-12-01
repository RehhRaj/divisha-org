from uuid import uuid4
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from kernel.models import Capability, Membership, Role
from kernel.policy import CAPABILITIES, TenantContext, PUBLISH_SITE
from tenancy.models import BusinessType, Domain, Tenant
from websites.models import Website
from websites.services import update_site

# Sample photography is replaceable in the tenant panel.
def photo(key):
    return f'https://images.unsplash.com/{key}?auto=format&fit=crop&w=1400&q=80'

DEMOS = (
    ('restau', 'Restaurant', 'demo-restau', 'Tandoor House', 'restaurant-dhaba', 'action', 'quick-order', 'Fresh from the tandoor', 'Discover North Indian favourites, freshly prepared.', 'photo-1517248135467-4c7edcad34c4', [('Paneer Tikka', '₹249', 'photo-1567188040759-fb8a883dc6d8'), ('Dal Makhani', '₹219', 'photo-1546833999-b9f581a1996d')]),
    ('tour', 'Tour & Travel', 'demo-tour', 'Summit Trails', 'tour-heritage', 'editorial', 'brand-store', 'Discover the mountains', 'Explore guided escapes and memorable journeys.', 'photo-1464822759023-fed622ff2c3b', [('Mountain escape', '3 days · ₹8,999', 'photo-1501785888041-af3ef285b470'), ('Valley explorer', '5 days · ₹14,999', 'photo-1472396961693-142e6e269027')]),
    ('edu', 'Education', 'demo-school', 'Maple School', 'education-campus', 'editorial', 'brand-store', 'Learning for life', 'A welcoming school community where curiosity grows.', 'photo-1509062522246-3755977927d7', [('Primary school', 'Classes 1–5', 'photo-1503676260728-1c00da094a0b'), ('Middle school', 'Classes 6–8', 'photo-1523050854058-8df90110c9f1')]),
)

class Command(BaseCommand):
    help = 'Provision three editable demo tenants without overwriting existing content.'

    @transaction.atomic
    def handle(self, *args, **options):
        caps = [Capability.objects.get_or_create(code=c)[0] for c in CAPABILITIES]
        for kind, label, slug, name, template, design, menu, title, desc, hero, cards in DEMOS:
            bt, _ = BusinessType.objects.get_or_create(slug=kind, defaults={'name': label})
            tenant, created = Tenant.objects.get_or_create(slug=slug, defaults={'name': name, 'business_type': bt})
            if tenant.business_type_id != bt.pk:
                raise CommandError(f'Tenant type conflict: {slug}')
            for host in (f'{slug}.localhost', f'{slug}.divisha.org'):
                domain, _ = Domain.objects.get_or_create(hostname=host, defaults={'tenant': tenant})
                if domain.tenant_id != tenant.pk:
                    raise CommandError(f'Domain conflict: {host}')
            role, _ = Role.objects.get_or_create(tenant=tenant, name='demo_owner')
            username = slug.replace('-', '_') + '_admin'
            user, new_user = get_user_model().objects.get_or_create(username=username)
            if new_user:
                user.set_unusable_password()
                user.save(update_fields=['password'])
                Membership.objects.create(user=user, role=role)
            elif not Membership.objects.filter(user=user, role=role).exists() or user.is_staff or user.is_superuser:
                raise CommandError(f'Account conflict: {username}')
            role.capabilities.add(*caps)
            site, new_site = Website.objects.get_or_create(tenant=tenant, defaults=dict(template=template, draft_title=title, draft_description=desc, draft_design=design, draft_menu_style=menu, draft_hero_image_url=photo(hero), draft_story_image_url=photo(cards[0][2]), draft_cards=[dict(name=n, detail=d, image_url=photo(i)) for n,d,i in cards]))
            if new_site:
                update_site(TenantContext(tenant.pk, user.pk, uuid4()), PUBLISH_SITE)
            self.stdout.write(f'{slug}.divisha.org | {username}')
