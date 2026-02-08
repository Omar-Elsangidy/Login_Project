from django.urls import path
from . import views

urlpatterns = [

    path('', views.LoginPage, name='login'),
    path('register/', views.RegisterPage, name='register'),
    path('logout/', views.logoutPage, name='logout'),
    path('user-home/', views.UserHome, name='UserHome'),
    path('view-data/', views.view_data, name='view_data'),
    path('choose-role/', views.RoleChooser, name='rolechooser'),
]
