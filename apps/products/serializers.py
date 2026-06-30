from rest_framework import serializers
from .models import Category,Product,ProductImage,Brand


class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = ['id', 'name', 'logo']

class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'is_feature_image']
class CategorySerializer(serializers.ModelSerializer):

    children = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'parent', 'children']

    def get_children(self, obj):
        children_queryset = obj.children.all()
        return CategorySerializer(children_queryset, many=True).data
    
class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        source='category', 
        write_only=True
    )
    brand = BrandSerializer(read_only=True)
    brand_id = serializers.PrimaryKeyRelatedField(
        queryset=Brand.objects.all(),
        source='brand',
        write_only=True,
        required=False,
        allow_null=True
    )
    images = ProductImageSerializer(many=True, read_only=True)
    average_rating = serializers.ReadOnlyField()
    reviews_count = serializers.ReadOnlyField()  
    class Meta:  
        model = Product
        fields = [
            'id', 'category', 'category_id', 'brand', 'brand_id', 'title', 'slug', 
            'description', 'price', 'discount_price', 'final_price', 
            'stock', 'images', 'is_available', 'is_featured', 
            'created_at', 'updated_at',
            'average_rating','reviews_count',
        ]