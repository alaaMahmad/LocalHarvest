
from django.urls import path
from . import views

app_name = 'farms'

urlpatterns = [
    path('produces/', views.produce_list_view, name='produce_list'),
    path('produces/<int:produce_id>/', views.produce_detail_view, name='produce_detail'),
    path('farm/<int:farm_id>/', views.farm_detail_view, name='farm_detail'),
    path('dashboard/', views.farmer_dashboard_view, name='farmer_dashboard'),
    path('farm/<int:farm_id>/produce/add/', views.add_produce_view, name='add_produce'),
    path('farm/add/', views.add_farm_view, name='add_farm'),
    path('produces/<int:produce_id>/delete/', views.delete_produce_view, name='delete_produce'),
    path('farm/<int:farm_id>/delete/', views.delete_farm_view, name='delete_farm'),
    path('admin-dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    path('admin-dashboard/farm/<int:farm_id>/approve/', views.approve_farm_view, name='approve_farm'),
    path('admin-dashboard/farm/<int:farm_id>/delete/', views.admin_delete_farm_view, name='admin_delete_farm'),
    path('admin-dashboard/farmer/<int:farmer_id>/delete/', views.admin_delete_farmer_account_view, name='admin_delete_farmer_account'),
    path('admin-dashboard/produce/<int:produce_id>/delete/', views.admin_delete_produce_view, name='admin_delete_produce'),
    path('ai/farm-description/', views.ai_farm_description_view, name='ai_farm_description'),
    path('ai/produce-description/', views.ai_produce_description_view, name='ai_produce_description'),
    path('ai/produce-category/', views.ai_produce_category_view, name='ai_produce_category'),
    path('api/commons/produce-search/', views.wikimedia_produce_search_view, name='wikimedia_produce_search'),
    path('admin-dashboard/customer/<int:customer_id>/delete/', views.admin_delete_customer_account_view, name='admin_delete_customer_account'),
    path('api/commons/farm-search/', views.wikimedia_farm_search_view, name='wikimedia_farm_search'),
]
