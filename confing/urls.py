from django.contrib import admin
from django.urls import path,include
from django.shortcuts import redirect


urlpatterns = [
    path('admin/', lambda request: redirect('https://www.vizion.com/wp-content/uploads/2018/09/shutterstock_479042983.jpg')),
    path('user/', admin.site.urls),
]
 