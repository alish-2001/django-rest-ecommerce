from django.shortcuts import get_object_or_404
from django.db.models import Count

from rest_framework.response import Response
from rest_framework.decorators import api_view,action
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.generics import ListCreateAPIView,RetrieveUpdateDestroyAPIView
from rest_framework.viewsets import ModelViewSet, ReadOnlyModelViewSet
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAdminUser,IsAuthenticated,AllowAny,DjangoModelPermissions

from .models import Category, Comment, Product, Customer
from .serializers import ProductSerializer,CategorySerializer,CommentSerializer,CustomerSerializer
from .paginations import DefaultPagination
from .permissions import CustomDjangoModelPermissions, IsAdminOrReadOnly, SendPrivateEmailToCustomerPermission

class ProductVeiwSet(ModelViewSet):

    serializer_class=ProductSerializer
    queryset=Product.objects.all()

    filter_backends=[DjangoFilterBackend]
    filterset_fields=['category_id','inventory',]

    pagination_class=DefaultPagination

    permission_classes=[CustomDjangoModelPermissions]

    def get_serializer_context(self):
        return {'request':self.request}
    
   
    #in ModelViewSet delitting is done by destroy function
    def destroy(self,request,pk):

        product=get_object_or_404(Product.objects.select_related('category'), pk=pk)
        if product.order_items.count() > 0:
            return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)
        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class CategoryViewSet(ModelViewSet):
    serializer_class=CategorySerializer
    queryset=Category.objects.prefetch_related('products').all()
    permission_classes=[IsAdminOrReadOnly]

    def destroy(self,request,pk):

        category=get_object_or_404(Category.objects.annotate(products_count=Count('products')), pk=pk)
        if category.products.count() > 0:
            return Response("This category has products, First delete its products")
        category.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class CommentViewSet(ModelViewSet):

    serializer_class=CommentSerializer

    def get_queryset(self):
        product_pk = self.kwargs['product_pk']
        return Comment.objects.filter(product_id=product_pk).all()
    
    def get_serializer_context(self):
        
        return {'product_pk':self.kwargs['product_pk']}
    
class CustomerViewSet(ModelViewSet):

    serializer_class=CustomerSerializer
    queryset=Customer.objects.all()
    permission_classes=[IsAdminUser]

    #detail=false: it means that an id is not needed for this action
    @action(detail=False,methods=['GET','PUT'],permission_classes=[IsAuthenticated])
    def me(self,request):

        if request.method == 'GET':
            user_id=request.user.id
            customer=Customer.objects.get(user_id=user_id)
            serializer=CustomerSerializer(customer)
            return Response(serializer.data)
        
        elif request.method == 'PUT':
            serializer=CustomerSerializer(customer,data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)

    #detail=True: this method needs to have id, so pk has to be sent: store/customers/pk:11/send_private_mail/
    @action(detail=True,permission_classes=[SendPrivateEmailToCustomerPermission])

    def send_private_mail(self,request,pk):
        return Response(f"sending email to user {pk=}")

