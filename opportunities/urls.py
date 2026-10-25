from django.urls import path
from . import views

app_name = 'opportunities'

urlpatterns = [
    path('', views.opportunity_list_view, name='opportunity_list'),
    path('<int:opportunity_id>/', views.opportunity_detail_view, name='opportunity_detail'),
    path('<int:opportunity_id>/apply/', views.apply_opportunity, name='apply_opportunity'),
    path('my-participation/', views.my_participation_view, name='my_participation'),
    path('opportunity/add/', views.add_opportunity_view, name='add_opportunity'),
    path('ai/description/', views.ai_opportunity_description_view, name='ai_opportunity_description'),
    path('<int:opportunity_id>/delete/', views.delete_opportunity_view, name='delete_opportunity'),
    path('admin-delete/<int:opportunity_id>/',views.admin_delete_opportunity_view,name='admin_delete_opportunity'),
]
