from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('departments/', views.department_dashboard, name='department_dashboard'),

    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('pending-registrations/', views.pending_registrations, name='pending_registrations'),
    path('approve-registration/<int:id>/', views.approve_registration, name='approve_registration'),
    
    # User Profile URLs
    path('profile/', views.user_profile, name='user_profile'),
    path('profile/edit/', views.edit_user_profile, name='edit_user_profile'),

    path('create/', views.create_case, name='create_case'),
    path('update/<int:id>/', views.update_case, name='update_case'),
    path('delete/<int:id>/', views.delete_case, name='delete_case'),
    path('closed/', views.closed_cases_dashboard, name='closed_cases_dashboard'),
    path('deleted/', views.deleted_cases, name='deleted_cases'),
    path('restore/<int:id>/', views.restore_case, name='restore_case'),
    path('office/<str:office>/', views.office_cases, name='office_cases'),
    path('case/<int:id>/', views.case_detail, name='case_detail'),
]