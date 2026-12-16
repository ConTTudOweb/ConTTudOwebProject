from dj_rest_auth.models import TokenModel
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from .models import MyUser


class UserDetailsSerializer(serializers.ModelSerializer):
    user_permissions = serializers.SerializerMethodField('get_user_permissions')

    @extend_schema_field(serializers.ListField(child=serializers.CharField()))
    def get_user_permissions(self, user: MyUser):
        return sorted(user.get_all_permissions())

    class Meta:
        model = MyUser
        fields = ['pk', 'first_name', 'last_name', 'email', 'date_of_birth', 'user_permissions']
        read_only_fields = ['email', 'user_permissions']


class TokenSerializer(serializers.ModelSerializer):
    # user = UserDetailsSerializer(many=False, read_only=True)

    class Meta:
        model = TokenModel
        fields = '__all__'
