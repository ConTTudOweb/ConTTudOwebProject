import json

import yaml
from django_tenants.test.cases import FastTenantTestCase

from conttudoweb.authentication.models import MyUser


class TenantApiRoutingTest(FastTenantTestCase):
    def setUp(self):
        self.user = MyUser.objects.create_user(email='api-user@example.com', password='demodemo')
        self.headers = {'HTTP_TENANT': 'fast_test'}

    def test_api_root_is_not_swallowed_by_root_admin(self):
        response = self.client.get('/api/', **self.headers)

        self.assertEqual(401, response.status_code)
        self.assertIn('detail', response.json())

    def test_openapi_schema_is_available(self):
        response = self.client.get('/openapi', **self.headers)

        self.assertEqual(200, response.status_code)
        self.assertIn(b'openapi:', response.content)

    def test_openapi_schema_allows_nullable_legacy_fields(self):
        response = self.client.get('/openapi', **self.headers)

        schemas = yaml.safe_load(response.content)['components']['schemas']
        sale_detail = schemas['SalesByProductDetail']['properties']
        payable_result = schemas['AccountPayableByDueDateResult']['properties']
        deposit_account = schemas['DepositAccount']['properties']

        self.assertTrue(sale_detail['packing__quantity']['nullable'])
        self.assertTrue(sale_detail['net_total']['nullable'])
        self.assertTrue(sale_detail['net_total__sum']['nullable'])
        self.assertTrue(payable_result['due_date']['nullable'])
        self.assertTrue(deposit_account['agency_display']['nullable'])
        self.assertTrue(deposit_account['account_display']['nullable'])
        self.assertTrue(deposit_account['bank__str']['nullable'])

    def test_unknown_tenant_header_returns_not_found(self):
        response = self.client.get('/api/', HTTP_TENANT='missing_tenant')

        self.assertEqual(404, response.status_code)

    def test_domain_fallback_selects_tenant(self):
        response = self.client.get('/api/', HTTP_HOST='tenant.fast-test.com')

        self.assertEqual(401, response.status_code)

    def test_token_login_returns_api_token(self):
        response = self.client.post(
            '/rest-auth/login/',
            data=json.dumps({'email': 'api-user@example.com', 'password': 'demodemo'}),
            content_type='application/json',
            **self.headers,
        )

        self.assertEqual(200, response.status_code)
        self.assertIn('key', response.json())

    def test_authenticated_api_root_returns_router_links(self):
        login_response = self.client.post(
            '/rest-auth/login/',
            data=json.dumps({'email': 'api-user@example.com', 'password': 'demodemo'}),
            content_type='application/json',
            **self.headers,
        )
        token = login_response.json()['key']

        response = self.client.get('/api/', HTTP_AUTHORIZATION=f'Token {token}', **self.headers)

        self.assertEqual(200, response.status_code)
        self.assertIn('people', response.json())

    def test_admin_sidebar_brand_stays_compact(self):
        admin_user = MyUser.objects.create_superuser(email='admin-user@example.com', password='demodemo')
        self.client.force_login(admin_user)

        response = self.client.get('/', **self.headers)

        self.assertContains(response, '<span class="brand-text fw-light">ConTTudOweb</span>')
        self.assertNotContains(response, '<span class="brand-text fw-light">ConTTudOweb Soluções em tecnologia</span>')
