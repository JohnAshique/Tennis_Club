from django.urls import path
from . import views

urlpatterns = [
    path('', views.main, name='main'),
    path('signup/', views.signup, name='signup'),
    path('signup/thanks/', views.signup_done, name='signup_done'),
    path('members/', views.members, name='members'),
    path('members/details/<int:id>', views.details, name='details'),
    path('members/details/<int:id>/details1', views.details1, name='details1'),
    path('testing/', views.testing, name='testing'), 

]