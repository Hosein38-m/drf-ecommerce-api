from rest_framework.generics import ListAPIView, ListCreateAPIView
from .models import Category,Product
from .serializers import CategorySerializer, ProductSerializer
from .permissions import IsAdminOrReadOnly


class TopLevelCategoryListView(ListAPIView):
    serializer_class = CategorySerializer
    queryset = Category.objects.filter(parent__isnull = True)

class ProductListView(ListAPIView):
    serializer_class = ProductSerializer
    queryset = Product.objects.all()

class ProductListCreateView(ListCreateAPIView):
    serializer_class = ProductSerializer
    queryset = Product.objects.all()
    
    permission_classes = [IsAdminOrReadOnly]   