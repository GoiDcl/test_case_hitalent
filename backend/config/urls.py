from django.conf import settings, urls
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import re_path, include


urlpatterns = [
    re_path(r'admin/', admin.site.urls),
    re_path(r'', include('test_app.urls')),
]

if settings.DEBUG:
    import debug_toolbar

    urlpatterns = [re_path(r'^__debug__/', urls.include(debug_toolbar.urls))] + urlpatterns
    urlpatterns = static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT) + urlpatterns
