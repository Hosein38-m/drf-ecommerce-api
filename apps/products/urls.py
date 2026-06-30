from django.urls import path
from .views import TopLevelCategoryListView, ProductListCreateView


app_name = 'products'

urlpatterns = [
    path('categories/', TopLevelCategoryListView.as_view(), name='category-list'),
    path('products/', ProductListCreateView.as_view(), name='product-list-create'),
]