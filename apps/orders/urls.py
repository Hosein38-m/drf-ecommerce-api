from django.urls import path
from .views import CreateOrderView, OrderDetailView, OrderListView

app_name = 'orders'

urlpatterns = [
    path('create/', CreateOrderView.as_view(), name='orders-create'),
    path('list/', OrderListView.as_view(), name='order-list'),
    path('<uuid:order_number>/', OrderDetailView.as_view(), name='order-detail'),
]