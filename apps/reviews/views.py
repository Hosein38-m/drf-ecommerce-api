# apps/reviews/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from django.shortcuts import get_object_or_404
from .models import ProductReview
from .serializers import ProductReviewSerializer
from .permissions import IsReviewOwnerOrReadOnly

class ReviewListCreateAPIView(APIView):
    """
    API View to list reviews (optionally filtered by product_id) and create new reviews.
    """
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get(self, request, *args, **kwargs):
        queryset = ProductReview.objects.filter(is_approved=True)
        product_id = request.query_params.get('product_id')
        
        if product_id:
            queryset = queryset.filter(product_id=product_id)
            
        serializer = ProductReviewSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        serializer = ProductReviewSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ReviewDetailAPIView(APIView):
    """
    API View to update or delete a specific review. Enforces ownership permission.
    """
    permission_classes = [IsAuthenticatedOrReadOnly, IsReviewOwnerOrReadOnly]

    def get_object(self, pk):
        review = get_object_or_404(ProductReview, pk=pk)
        # Explicitly invoke object permission check for APIView
        self.check_object_permissions(self.request, review)
        return review

    def put(self, request, pk, *args, **kwargs):
        review = self.get_object(pk)
        serializer = ProductReviewSerializer(review, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk, *args, **kwargs):
        review = self.get_object(pk)
        serializer = ProductReviewSerializer(review, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, pk, *args, **kwargs):
        review = self.get_object(pk)
        review.delete()
        return Response(
            {"message": "Review deleted successfully."}, 
            status=status.HTTP_204_NO_CONTENT
        )