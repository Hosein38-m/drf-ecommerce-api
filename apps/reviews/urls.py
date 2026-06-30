from django.urls import path
from .views import ReviewListCreateAPIView, ReviewDetailAPIView

app_name = 'reviews'

urlpatterns = [
    path('product-reviews/', ReviewListCreateAPIView.as_view(), name='review_list_create'),
    path('product-reviews/<int:pk>/', ReviewDetailAPIView.as_view(), name='review_detail'),
]