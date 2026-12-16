from django.core.exceptions import DisallowedHost, ObjectDoesNotExist
from django.db import connection
from django.http import HttpResponseNotFound
from django_tenants.middleware.main import TenantMainMiddleware
from django_tenants.utils import get_public_schema_name
from django_tenants.utils import get_tenant_domain_model, get_tenant_model


class TenantMiddleware(TenantMainMiddleware):
    """
    Selects the proper database schema using the Tenant header, falling back to the request host.
    """

    def get_tenant_custom(self, domain_model, hostname, request):
        public_schema_name = get_public_schema_name()
        schema_name = request.headers.get('Tenant', public_schema_name)
        if schema_name != public_schema_name:
            model = get_tenant_model()
            return model.objects.get(schema_name=schema_name)

        domain = domain_model.objects.select_related('tenant').get(domain=hostname)
        return domain.tenant

    def process_request(self, request):
        connection.set_schema_to_public()
        try:
            hostname = self.hostname_from_request(request)
        except DisallowedHost:
            return HttpResponseNotFound()

        domain_model = get_tenant_domain_model()
        try:
            tenant = self.get_tenant_custom(domain_model, hostname, request)
        except ObjectDoesNotExist:
            return self.no_tenant_found(request, hostname)

        tenant.domain_url = hostname
        request.tenant = tenant
        connection.set_tenant(request.tenant)
        self.setup_url_routing(request)
