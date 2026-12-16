from drf_writable_nested import WritableNestedModelSerializer
from rest_framework import serializers

from . import models


class SaleOrderItemsSerializer(serializers.ModelSerializer):
    product__str = serializers.CharField(source='product', read_only=True)
    packaging_type = serializers.ReadOnlyField(source='packing.packaging_type.id', allow_null=True)
    packaging__quantity = serializers.ReadOnlyField(source='packing.quantity', allow_null=True)

    class Meta:
        model = models.SaleOrderItems
        exclude = ('sale_order',)


class SaleOrderSerializer(WritableNestedModelSerializer):
    customer__str = serializers.CharField(source='customer', read_only=True, allow_null=True)

    saleorderitems_set = SaleOrderItemsSerializer(many=True)

    gross_total = serializers.DecimalField(max_digits=15, decimal_places=2, read_only=True)
    net_total = serializers.DecimalField(max_digits=15, decimal_places=2, read_only=True)

    class Meta:
        model = models.SaleOrder
        fields = '__all__'
