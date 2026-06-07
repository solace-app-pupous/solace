"""
SOLACE — Emergency & Safety Serializers
Crisis hotlines and personal emergency contacts
"""
from rest_framework import serializers
from .models import CrisisHotline, PersonalEmergencyContact


class CrisisHotlineSerializer(serializers.ModelSerializer):
    """Public crisis hotlines — available to everyone."""

    class Meta:
        model = CrisisHotline
        fields = [
            'id', 'name', 'organization', 'phone',
            'description', 'website', 'is_24_7',
        ]


class EmergencyContactSerializer(serializers.ModelSerializer):
    """For creating/updating personal emergency contacts."""

    class Meta:
        model = PersonalEmergencyContact
        fields = [
            'id', 'name', 'relationship', 'phone',
            'email', 'is_primary', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']

    def validate(self, attrs):
        user = self.context['request'].user
        # Max 5 emergency contacts per user
        if not self.instance:  # Only on create
            count = PersonalEmergencyContact.objects.filter(user=user).count()
            if count >= 5:
                raise serializers.ValidationError(
                    "You can have a maximum of 5 emergency contacts."
                )
        return attrs

    def create(self, validated_data):
        user = self.context['request'].user
        validated_data['user'] = user

        # If this is set as primary, unset others
        if validated_data.get('is_primary'):
            PersonalEmergencyContact.objects.filter(
                user=user, is_primary=True
            ).update(is_primary=False)

        return super().create(validated_data)

    def update(self, instance, validated_data):
        # If setting as primary, unset others
        if validated_data.get('is_primary'):
            PersonalEmergencyContact.objects.filter(
                user=instance.user, is_primary=True
            ).exclude(pk=instance.pk).update(is_primary=False)

        return super().update(instance, validated_data)