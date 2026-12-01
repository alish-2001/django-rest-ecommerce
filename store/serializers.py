from rest_framework import serializers
from django.utils.text import slugify
from decimal import Decimal

from .models import Category, Product, Comment, Customer


class CategorySerializer(serializers.ModelSerializer):

    #readonly means that we wont get value for this field from user and this is only for get method
    #source menas that filed nam on model is different with the name of the field of json output
    category_products=serializers.IntegerField(source='products.count', read_only=True,)

    class Meta:
        model=Category
        fields=['title','description','category_products',]


    # def get_category_products(self, category):

    #     try: 
    #         return category.products_count
    #     except:
    #         return 0

    

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model=Product

        # fields='__all__'
        fields=['id','title','price','category','tax','inventory',]


    price=serializers.DecimalField(max_digits=6, decimal_places=2, source='unit_price')
    title=serializers.CharField(max_length=500, source='name')
    # category=serializers.HyperlinkedRelatedField(
    #     queryset=Category.objects.all(),
    #     view_name='category-detail'
    #     )
    tax=serializers.SerializerMethodField()

    def get_tax(self, product):
        return round(product.unit_price * Decimal(1.09), 4)
    
    def validate(self, data):

        if len(data['name']) < 6 : 
            raise serializers.ValidationError('Producat name length should be at least 6 letters')
        return data
        

    def create(self, validated_data):

        #this method is override when we are adding a "new" object to the database
        #by this overrided method we do sth more to the data before saving to database
        #validated_data: data sent from user for us
        # **: make a product object from validated_data(** unpacks data and gives data to procut model)

        product=Product(**validated_data)
        Product.slug=slugify(product.name)

        product.save()
        return product



    #upadtat is used when we have a put request to update an object, it overrides before updating
    # def update(self, instance, validated_data):
    #     instance.slug=validated_data.get('name')
    #     instance.save()
    #     return instance


    # category=CategorySerializer(): nested serilizer


    # category=serializers.PrimaryKeyRelatedField(
    #     queryset=Category.objects.all()
    # ) : shows the id of category

    # category=StringRelatedField(): shows the __str__ of the category model


class CommentSerializer(serializers.ModelSerializer):

    class Meta:
        model=Comment
        fields=['id', 'name', 'body', 'datetime_created',]

    def create(self, validated_data):
        product_id=self.context['product_pk']
        return Comment.objects.create(product_id=product_id, **validated_data)
    
class CustomerSerializer(serializers.ModelSerializer):

    class Meta:
        model=Customer
        fields=['id','user','birth_date',]

    read_only_fields=['user']