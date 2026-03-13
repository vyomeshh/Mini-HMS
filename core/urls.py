from django.urls import path
from django.shortcuts import redirect
from . import views

urlpatterns = [
    # Redirect the empty URL to the login page automatically
    path('', lambda request: redirect('login'), name='home'),
    
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    path('doctor/', views.doctor_dashboard, name='doctor_dashboard'),
    path('patient/', views.patient_dashboard, name='patient_dashboard'),
    path('book/<int:slot_id>/', views.book_appointment, name='book_appointment'),
]