"""conttudoweb URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/2.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.staticfiles.storage import staticfiles_storage
from django.urls import path, include
from django.views.generic import RedirectView
from rest_framework import routers
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from .accounting import views as accounting_views
from .accounting.views import AccountsPayableByDueDateViewSet
from .core.views import FederativeUnitViewSet, PeopleViewSet, CityViewSet
from .inventory.views import UnitOfMeasureViewSet, CategoryViewSet, SubcategoryViewSet, \
    ProductSizeRegisterViewSet, ProductViewSet, PackagingTypeViewSet
from .sale.views import SaleOrderViewSet, SalesByProductViewSet

admin.site.site_title = settings.ADMIN_SITE_TITLE
admin.site.site_header = settings.ADMIN_SITE_HEADER
admin.site.index_title = settings.ADMIN_INDEX_TITLE
admin.site.empty_value_display = '---'
# The admin is mounted at the root for tenant backoffice URLs. Django 4+ adds a
# catch-all admin route that would otherwise swallow the API routes below.
admin.site.final_catch_all_view = False


class API(routers.APIRootView):
    """
    Para mais detalhes visite a [documentação][doc].

    [doc]:../api-doc
    """


class Router(routers.DefaultRouter):
    APIRootView = API


router = Router(trailing_slash=True)
# core
router.register('federative-unit', FederativeUnitViewSet)
router.register('city', CityViewSet)
router.register('people', PeopleViewSet)
# inventory
router.register('unit-of-measure', UnitOfMeasureViewSet)
router.register('category', CategoryViewSet)
router.register('subcategory', SubcategoryViewSet)
router.register('product-size-register', ProductSizeRegisterViewSet)
router.register('packaging-type', PackagingTypeViewSet)
router.register('product', ProductViewSet)
# sale
router.register('sale-order', SaleOrderViewSet)
router.register('sales-by-product-list', SalesByProductViewSet, basename='sales-by-product-list')
# accounting
router.register('accounting/account-payable', accounting_views.AccountPayableViewSet)
router.register('accounting/category', accounting_views.CategoryViewSet, basename='accounting-category')
router.register('accounting/bank', accounting_views.BankViewSet, basename='accounting-bank')
router.register('accounting/deposit-account', accounting_views.DepositAccountViewSet,
                basename='accounting-deposit-account')
router.register('accounting/classification-center', accounting_views.ClassificationCenterViewSet,
                basename='accounting-classification-center')
router.register('accounts-payable-by-due-date-list', AccountsPayableByDueDateViewSet,
                basename='accounts-payable-by-due-date-list')

urlpatterns = [path('', admin.site.urls),

               path('api/', include(router.urls)),
               path('api-auth/', include('rest_framework.urls')),
               path('rest-auth/', include('dj_rest_auth.urls')),

               path('openapi', SpectacularAPIView.as_view(), name='openapi-schema'),

               path('api-doc/', SpectacularSwaggerView.as_view(url_name='openapi-schema'), name='swagger-ui'),

               path('favicon.ico', RedirectView.as_view(url=staticfiles_storage.url('assets/img/favicon.png')))
               ] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

if settings.DEBUG:
    import debug_toolbar

    urlpatterns += [
        path('__debug__/', include(debug_toolbar.urls)),
    ]
