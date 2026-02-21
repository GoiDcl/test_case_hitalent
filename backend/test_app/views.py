from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.generic import DetailView, CreateView

from test_app.constants import dep_fields
from test_app.models import Department
from test_app.utils import (
    raise_400,
    get_request_data,
    create_employee,
    update_department,
    create_department,
    prepare_department_view_data,
    process_delete_request,
)


class PrefetchEmployeesMixin(object):
    """Миксин с оптимизацией get_queryset() с помощью prefetch_related()."""

    def get_queryset(self):
        return Department.objects.prefetch_related('employees')


class DepartmentDetailView(PrefetchEmployeesMixin, DetailView):
    """
    Вью для операций с одним подразделением.
    Позволяет получать, изменять и удалять объект подразделения.
    """

    def get(self, request, *args, **kwargs):
        """
        Показ данных подразделения.
        Принимает query параметр depth = 0..5.
        """
        return_data, error = prepare_department_view_data(request, self.get_object())
        if error:
            return raise_400(error)

        return JsonResponse(return_data)

    def patch(self, request, *args, **kwargs) -> HttpResponse:
        """
        Обновление данных подразделения.
        Принимает:
         - name: str = Новое название
         - parent_id: int | None = Новое родительское подразделение
        """
        template_name: str = 'department_move_form.html'
        if request.method == 'PATCH':
            dep, error = update_department(request, self.get_object())
            if error:
                return raise_400(error)

            dep_data = dep.to_dict()

            return JsonResponse(data={**dep_data}, status=200)

        return render(request, template_name)

    def delete(self, request, *args, **kwargs) -> HttpResponse:
        """
        Удаление подразделения.
        Принимает:
         - mode: str = режим удаления. Варианты [cascade, reassign]
         - reassign_to_department_id: int = id подразделения для перевода сотрудников. Обязательно при mode = reassign
        """
        request_data: dict = get_request_data(request)
        success, error = process_delete_request(request_data, self.get_object())
        if error:
            return raise_400(error)

        return JsonResponse(data={'success': success}, status=204)


class DepartmentCreateView(PrefetchEmployeesMixin, CreateView):
    """Вью для создания подразделения."""

    fields: list[str] = dep_fields
    template_name: str = 'department_create_form.html'

    def post(self, request, *args, **kwargs) -> HttpResponse:
        """
        Создание подразделения.
        Принимает:
         - name: str = Название
         - parent_id: int | None = Родительское подразделение
        """
        if request.method == 'POST':
            dep, error = create_department(request)
            if error:
                return raise_400(error)

            dep_data = dep.to_dict()

            return JsonResponse(data={**dep_data}, status=201)

        return render(request, self.template_name)


class EmployeeCreateView(PrefetchEmployeesMixin, CreateView):
    """Вью для создания сотрудника внутри подразделения."""

    fields: list[str] = dep_fields
    template_name: str = 'employee_create_form.html'

    def post(self, request, *args, **kwargs) -> HttpResponse:
        """
        Создание сотрудника внутри подразделения.
        Принимает:
         - full_name: str = Полное имя
         - position: str = Должность
         - hired_at: date = Дата найма в формате %Y-%m-%d
        """
        if request.method == 'POST':
            emp, error = create_employee(request, self.get_object())
            if error:
                return raise_400(error)

            return_data = emp.to_dict()

            return JsonResponse(data=return_data, status=201)

        return render(request, self.template_name)
