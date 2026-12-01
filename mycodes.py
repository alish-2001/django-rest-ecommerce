from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from rest_framework.generics import ListCreateAPIView,RetrieveUpdateDestroyAPIView

from django.shortcuts import get_object_or_404
from django.db.models import Count

from store.models import Category, Comment, Product, Customer, OrderItem, Order
from store.serializers import ProductSerializer,CategorySerializer

#functional views

@api_view(['GET','POST',])
def product_list(request):

    if request.method == 'GET':

        #get the data in the format of python objects from db
        product_queryset=Product.objects.select_related('category').all()

        #convert python objects to json format , many=true becuae we have more than one object
        serializer=ProductSerializer(product_queryset, many=True, context={'request':request})
        
        #serializer.data: enable us to get the json data from a serializer
        return Response(serializer.data)
    
    elif request.method == 'POST':

        serializer=ProductSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response('a new ojcet created succusfuly')

@api_view(['GET','PUT','DELETE'])
def product_detail(request, pk):

    # try: 
    #     product=Product.objects.get(pk=id)
    # except Product.DoesNotExist:
    #     return Response(status=status.HTTP_404_NOT_FOUND

    #select_related is a must for preventing additional hitting of the db
    #context is needed for category hyperlink

    #get_object_ir_404 does as the try and excep above 
    product=get_object_or_404(Product.objects.select_related('category'), id=pk,)

    if request.method == 'GET':

        serializer=ProductSerializer(product, context={'request':request})
        return Response(serializer.data)
    
    elif request.method == 'PUT':
        #we have given serializer our objecet(product) and also the data from user(data=requsst.data) 
        # ,so drf identifys that we want to update this object

        serializer=ProductSerializer(product, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
    
    elif request.method == 'DELETE':
        if product.oredre_items.count() > 0:
            return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)
        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)



    #: to check if the sent data is valid(reaise_exceiptiono is much easier)
    # if serializer.is_valid():
    #     serializer.validated_data   
    #     return Response('everything ok')
    # else: 
    #     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

@api_view(['GET','PUT','DELETE',])
def category_detail(request, pk):

    category=get_object_or_404(Category.objects.annotate(products_count=Count('products')), pk=pk)

    if request.method == 'GET':
        serializer=CategorySerializer(category)
        return Response(serializer.data)
    
    elif request.method == 'PUT':
        serializer=CategorySerializer(category,data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
    
    elif request.method == 'DELETE':
        if category.products.count() > 0:
            return Response("This category has products, First delete its products")
        
        category.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['GET','POST',])
def category_list(request):
    
    category_queryset=Category.objects.annotate(products_count=Count('products')).all()

    if request.method == 'GET':

        serializer=CategorySerializer(category_queryset, many=True)

        return Response(serializer.data)
    
    elif request.method == 'POST':

        serializer=CategorySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


#class based views using APIVIEW

class ProductList(APIView):

    def get(self, request):

        product_queryset=Product.objects.select_related('category').all()
        serializer=ProductSerializer(
            product_queryset,
            many=True,
            context={'request':request})
        
        return Response(serializer.data)


    def post(self,request,pk):

        serializer=ProductSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response('a new ojcet created succusfuly')


class ProductDetail(APIView):

    def get(self,request,pk):
        product=get_object_or_404(Product.objects.select_related('category'), pk=pk)
        serializer=ProductSerializer(product, context={'request':request})
        return Response(serializer.data)
    
    def post(self,request,pk):

        product=get_object_or_404(Product.objects.select_related('category'), pk=pk)
        serializer=ProductSerializer(product, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
    
    def delete(self,request,pk):

        product=get_object_or_404(Product.objects.select_related('category'), pk=pk)
        if product.order_items.count() > 0:
            return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)
        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class CategoryList(APIView):

    def get(self,request):

        category_queryset=Category.objects.annotate(products_count=Count('products')).all()
        serializer=CategorySerializer(category_queryset, many=True)
        return Response(serializer.data)
    
    def post(self,request):

        serializer=CategorySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class CategoryDetail(APIView):

    def get(self,request,pk):

        category=get_object_or_404(Category.objects.annotate(products_count=Count('products')), pk=pk)
        serializer=CategorySerializer(category)
        return Response(serializer.data)
    
    def post(self,request,pk):

        category=get_object_or_404(Category.objects.annotate(products_count=Count('products')), pk=pk)
        serializer=CategorySerializer(category,data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
    

    def delete(self,request,pk):

        category=get_object_or_404(Category.objects.annotate(products_count=Count('products')), pk=pk)
        if category.products.count() > 0:
            return Response("This category has products, First delete its products")
        category.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)



#class based with mixins and generic

class ProductList(ListCreateAPIView):

    #serializer_class=ProductSerializer
    def get_serializer_class(self):
        return ProductSerializer
    
    #queryset=Product.objects.select_related('category').all() 
    def get_queryset(self):

        return Product.objects.select_related('category').all()
    
    def get_serializer_context(self):
        return {'request':self.request}

class ProductDetail(RetrieveUpdateDestroyAPIView):

    serializer_class=ProductSerializer
    queryset=Product.objects.select_related('category')
    
    def get_serializer_context(self):
        return {'request':self.request}
    
    def delete(self,request,pk):

        product=get_object_or_404(Product.objects.select_related('category'), pk=pk)
        if product.order_items.count() > 0:
            return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)
        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class CategoryList(ListCreateAPIView):

    #prefetch('products') : the products inside () is the related name in the category field in the Product model
    queryset=Category.objects.prefetch_related('products').annotate(products_count=Count('products')).all()
    serializer_class=CategorySerializer

class CategoryDetail(RetrieveUpdateDestroyAPIView):

    serializer_class=CategorySerializer
    queryset=Category.objects.prefetch_related('products')


    def delete(self,request,pk):

        category=get_object_or_404(Category.objects.annotate(products_count=Count('products')), pk=pk)
        if category.products.count() > 0:
            return Response("This category has products, First delete its products")
        category.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

#class based with ModelViewSet
class ProductList(ListCreateAPIView):

    #serializer_class=ProductSerializer
    def get_serializer_class(self):
        return ProductSerializer
    
    #queryset=Product.objects.select_related('category').all()
    def get_queryset(self):

        return Product.objects.select_related('category').all()
    
    def get_serializer_context(self):
        return {'request':self.request}
    
class ProductDetail(RetrieveUpdateDestroyAPIView):

    serializer_class=ProductSerializer
    queryset=Product.objects.select_related('category')
    
    def get_serializer_context(self):
        return {'request':self.request}
    
    def delete(self,request,pk):

        product=get_object_or_404(Product.objects.select_related('category'), pk=pk)
        if product.order_items.count() > 0:
            return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)
        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class CategoryList(ListCreateAPIView):

    # queryset=Category.objects.annotate(products_count=Count('products')).all()
    queryset=Category.objects.prefetch_related('products').all()
    serializer_class=CategorySerializer

class CategoryDetail(RetrieveUpdateDestroyAPIView):

    serializer_class=CategorySerializer
    queryset=Category.objects.prefetch_related('products')


    def delete(self,request,pk):

        category=get_object_or_404(Category.objects.annotate(products_count=Count('products')), pk=pk)
        if category.products.count() > 0:
            return Response("This category has products, First delete its products")
        category.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

