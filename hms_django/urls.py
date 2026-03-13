from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # This forwards all traffic to your core/urls.py file
    path('', include('core.urls')), 
]