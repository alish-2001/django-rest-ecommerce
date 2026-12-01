from django.urls import path,include
from rest_framework_nested import routers
from . import views

router=routers.DefaultRouter()
router.register('products', views.ProductVeiwSet, basename='product')
router.register('categories',views.CategoryViewSet, basename='category')

product_router = routers.NestedDefaultRouter(router, 'products', lookup='product')
product_router.register('comments', views.CommentViewSet, basename='product-comments')
#products/553:product_pk/comments/8:pk


router.register('customers',views.CustomerViewSet)

urlpatterns = router.urls + product_router.urls     


# urlpatterns = [
#     path('products/', views.ProductList.as_view()),
#     path('products/<int:pk>/', views.ProductDetail.as_view()),
#     path('categories/', views.CategoryList.as_view(), name='categories'),
#     path('categories/<int:pk>/', views.CategoryDetail.as_view(), name='category-detail'),
# ]

