from django.urls import re_path

from . import views

app_name = 'test_app'
urlpatterns = [
    re_path(r'^departments/(?P<pk>[\d]+)/$', views.DepartmentDetailView.as_view(), name='department_detail'),
    re_path(r'^departments/$', views.DepartmentCreateView.as_view(), name='department_create'),
    re_path(r'^departments/(?P<pk>[\d]+)/employees/$', views.EmployeeCreateView.as_view(), name='employee_create'),
]
