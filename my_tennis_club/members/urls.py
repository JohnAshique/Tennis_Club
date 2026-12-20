from django.contrib.auth import views as auth_views
from django.urls import path
from . import views
from .forms import MemberLoginForm, MemberPasswordResetForm

# Login pages use templates in templates/accounts/. The admin app ships its own
# templates/registration/ pages, which would take priority over ours there.
urlpatterns = [
    path('', views.main, name='main'),
    path('signup/', views.signup, name='signup'),
    path('signup/thanks/', views.signup_done, name='signup_done'),
    path('members/', views.members, name='members'),
    path('members/details/<int:id>', views.details, name='details'),
    path('profile/', views.profile, name='profile'),

    path('login/', auth_views.LoginView.as_view(
        template_name='accounts/login.html',
        authentication_form=MemberLoginForm,
        redirect_authenticated_user=True,
    ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('password-reset/', auth_views.PasswordResetView.as_view(
        template_name='accounts/password_reset_form.html',
        email_template_name='accounts/password_reset_email.txt',
        subject_template_name='accounts/password_reset_subject.txt',
        form_class=MemberPasswordResetForm,
    ), name='password_reset'),
    path('password-reset/sent/', auth_views.PasswordResetDoneView.as_view(
        template_name='accounts/password_reset_done.html',
    ), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='accounts/password_reset_confirm.html',
    ), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(
        template_name='accounts/password_reset_complete.html',
    ), name='password_reset_complete'),
]
