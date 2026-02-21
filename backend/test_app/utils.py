import json
from datetime import datetime
from urllib.parse import parse_qsl

from django.http import JsonResponse, HttpRequest

from test_app.models import Department, Employee


def raise_400(message: str) -> JsonResponse:
    """Метод для вывода ошибки 400 с кастомным сообщением."""
    return JsonResponse(data={'error': message}, status=400)


def get_request_data(request: HttpRequest) -> dict:
    """Возвращает данные из запроса в виде словаря."""
    if request.content_type and 'multipart' in request.content_type.lower():
        return {k: v for k, v in request.POST.items()}
    try:
        return json.loads(request.body)
    except json.decoder.JSONDecodeError:
        return dict(parse_qsl(request.body.decode('utf-8'), keep_blank_values=True))


def create_employee(request: HttpRequest, dep: 'Department') -> tuple['Employee', str]:
    """
    Проверяется наличие в передаваемых данных полного имени,
    должности и правильной даты найма, при её наличии в данных.
    """
    full_name: str = request.POST.get('full_name')
    position: str = request.POST.get('position')
    hired_at: str | None = request.POST.get('hired_at')
    error = ''

    if not full_name:
        error = 'Необходимо указать полное имя'
    else:
        full_name = full_name.strip()
    if not position:
        error = 'Необходимо указать должность'
    else:
        position = position.strip()
    if hired_at:
        try:
            hired_at = datetime.strptime(hired_at, '%Y-%m-%d')
        except (TypeError, ValueError):
            error = 'Дата найма должна быть строкой в формате %Y-%m-%d'

    emp = Employee.objects.create(
        full_name=full_name, position=position, hired_at=hired_at, department=dep,
    )
    return emp, error


def update_department(request: HttpRequest, dep: 'Department') -> tuple['Department', str]:
    """
    Проверяет корректность названия и род. подразделения,
    а также обновляет их у департамента, при наличии изменений.
    """
    data: dict = get_request_data(request)
    print(data)
    update = False
    update_fields: list[str] = []
    error = ''

    if 'parent_id' in data:
        parent_id: str | None = data['parent_id']
        if parent_id != '' and parent_id is not None:
            try:
                parent_id = int(parent_id.strip())
            except (TypeError, ValueError):
                error = 'Подразделение должно быть указано цифрой'
                return None, error
            except AttributeError:
                pass
            if parent_id == dep.id:
                error = 'Подразделение не может быть родительским для самого себя'
                return None, error
            parent = Department.objects.filter(id=parent_id).first()
            if not parent:
                error = f'Нельзя привязать к подразделению с id = {parent_id}'
                return None, error
        else:
            parent = None
        if dep.parent != parent:
            dep.parent = parent
            update = True
            update_fields.append('parent')

    name: str | None = data.get('name')
    if name:
        name = name.strip()
        if dep.name != name:
            dep.name = name.strip()
            update = True
            update_fields.append('name')

    if update:
        dep.save(update_fields=update_fields)

    return dep, error


def create_department(request: HttpRequest) -> tuple['Department', str]:
    """
    Проверяет наличие названия и корректность id род. подразделения, при его наличии в данных.
    """
    error = ''
    name: str = request.POST.get('name')
    try:
        name = name.strip()
    except AttributeError:
        error = 'Название подразделения должно быть передано строкой'
        return None, error
    if not name:
        error = 'Необходимо указать название подразделения'
        return None, error

    parent_id: str = request.POST.get('parent_id')
    if parent_id:
        try:
            parent_id = int(parent_id.strip())
        except (TypeError, ValueError, AttributeError):
            error = 'ID родительского подразделения должно быть числом'
            return None, error
    parent = Department.objects.filter(id=parent_id).first() if parent_id else None

    return Department.objects.create(name=name.strip(), parent=parent if parent else None), error


def prepare_department_view_data(request: HttpRequest, dep: 'Department') -> tuple[dict[str], str]:
    """
    Проверяет наличие названия и корректность id род. подразделения, при его наличии в данных.
    """
    error = ''
    if 'depth' in request.GET:
        depth: str = request.GET['depth']
        try:
            depth = int(depth)
        except (TypeError, ValueError):
            error = 'Величина вложенности должна быть указана числом'
            return {}, error
        if not 0 <= depth <= 5:
            error = 'Величина вложенности должна быть от 0 и до 5'
            return {}, error
    else:
        depth = 1

    dep_data = dep.to_dict(depth)

    if request.GET.get('include_employees', True):
        dep_data['employees'] = [emp.to_dict() for emp in dep.employees.all()]

    return dep_data, error


def process_delete_request(request_data: dict, dep: 'Department') -> tuple[bool, str]:
    """Проводит удаление подразделения в соответствии с выбранным режимом."""
    mode: str = request_data.get('mode')
    if mode == 'cascade':
        dep.delete()
    elif mode == 'reassign':
        reassign_to_department_id: str = request_data.get('reassign_to_department_id')
        if not reassign_to_department_id:
            error = 'Необходимо указать id подразделения для перевода сотрудников'
            return False, error
        try:
            reassign_to_department_id = int(reassign_to_department_id)
        except (TypeError, ValueError):
            error = 'Id подразделения для перевода сотрудников должно быть указано числом'
            return False, error
        employees = dep.employees.all()
        reassign_dep = Department.objects.filter(id=reassign_to_department_id).first()
        if not reassign_dep:
            error = 'Подразделения с таким id нет'
            return False, error
        reassign_dep.employees.add(*employees)
        dep.delete()
    else:
        error = 'Необходимо указать режим удаления. Варианты: [cascade, reassign]'
        return False, error

    return True, ''

