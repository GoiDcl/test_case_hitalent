from django.contrib import admin

from test_app.models import Department, Employee


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'parent', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name',)


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'department', 'hired_at', 'created_at')
    list_filter = ('created_at', 'hired_at', 'department')
    search_fields = ('full_name',)
