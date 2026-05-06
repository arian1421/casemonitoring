from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),

    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('create/', views.create_case, name='create_case'),
    path('update/<int:id>/', views.update_case, name='update_case'),
    path('delete/<int:id>/', views.delete_case, name='delete_case'),
    path('office/<str:office>/', views.office_cases, name='office_cases'),
    path('case/<int:id>/', views.case_detail, name='case_detail'),
]