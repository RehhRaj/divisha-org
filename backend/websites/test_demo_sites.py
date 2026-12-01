from django.core.management import call_command
from django.test import TestCase
from django.contrib.auth import get_user_model
from websites.models import Website
from django.core.exceptions import ValidationError
from websites.content import validate_cards

class DemoSitesTests(TestCase):
    def test_seed_and_isolation(self):
        call_command('seed_demo_sites')
        call_command('seed_demo_sites')
        for slug in ('demo-restau', 'demo-tour', 'demo-school'):
            site = Website.objects.get(tenant__slug=slug)
            self.assertTrue(site.published_cards)
            for suffix in ('localhost', 'divisha.org'):
                response = self.client.get('/api/page/', {'host': f'{slug}.{suffix}'})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()['design'], site.published_design)
            user = get_user_model().objects.get(username=slug.replace('-', '_') + '_admin')
            self.client.force_login(user)
            self.assertEqual(self.client.get(f'/panel/t/{slug}/').status_code, 200)
            other = 'demo-tour' if slug != 'demo-tour' else 'demo-school'
            self.assertEqual(self.client.get(f'/panel/t/{other}/').status_code, 404)
            self.client.logout()

    def test_invalid_card(self):
        with self.assertRaises(ValidationError):
            validate_cards([{'name': 'Item', 'image_url': 'http://example.com/a.jpg'}])
