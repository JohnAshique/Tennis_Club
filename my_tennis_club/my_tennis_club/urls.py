from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve


def media(request, path):
    # Serve uploaded member photos (fine for a small site; use proper file hosting in production)
    return serve(request, path, document_root=settings.MEDIA_ROOT)


urlpatterns = [
    path('', include('members.urls')),
    path('admin/', admin.site.urls),
    re_path(r'^media/(?P<path>.*)$', media),
]