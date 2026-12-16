from django.contrib import admin
from django_tenants.admin import TenantAdminMixin

from .models import Client, Domain

public_admin_site = admin.AdminSite(name="public-admin")


@admin.register(Client, site=public_admin_site)
class ClientAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['name']


@admin.register(Domain, site=public_admin_site)
class DomainAdmin(admin.ModelAdmin):
    list_display = ('domain', 'tenant', 'is_primary')
