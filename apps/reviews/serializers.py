from rest_framework import serializers
from .models import ProductReview

class ProductReviewSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    user_phone = serializers.CharField(source='user.phone_number', read_only=True)

    class Meta:
        model = ProductReview
        fields = [
            'id', 'product', 'user_name', 'user_phone', 
            'rating', 'comment', 'is_approved', 'created_at'
        ]
        read_only_fields = ['is_approved', 'created_at']

    def validate_rating(self, value):
        """
        Explicitly validate that the rating is within acceptable boundaries.
        """
        if value < 1 or value > 5:
            raise serializers.ValidationError("The rating must be an integer between 1 and 5.")
        return value