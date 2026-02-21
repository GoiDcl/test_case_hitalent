from datetime import datetime

import pytest
from django.urls import reverse

from test_app.models import Department
from test_app.tests.factories import DepartmentFactory, EmployeeFactory


@pytest.mark.django_db
def test_department_create(api_client):
    url = reverse('test_app:department_create')
    # Сначала просто создание подразделения
    data = {
        'name': 'test',
        'parent_id': '',
    }
    resp = api_client.post(url, data=data)
    assert resp.status_code == 201
    resp_data = resp.json()
    assert resp_data['name'] == data['name']
    # Потом с привязкой к другому подразделению
    data_1 = {
        'name': 'test_1',
        'parent_id': 1,
    }
    resp = api_client.post(url, data=data_1)
    assert resp.status_code == 201
    resp_data = resp.json()
    assert resp_data['name'] == data_1['name']
    assert resp_data['parent_id'] == data_1['parent_id']


@pytest.mark.django_db
def test_department_retrieve(api_client):
    dep = DepartmentFactory()
    emps = [EmployeeFactory(department=dep) for _ in range(5)]
    url = reverse('test_app:department_detail', kwargs={'pk': dep.id})

    resp = api_client.get(url)
    assert resp.status_code == 200
    resp_data = resp.json()
    assert resp_data['id'] == dep.id
    assert resp_data['name'] == dep.name
    assert len(resp_data['employees']) == len(emps)


@pytest.mark.django_db
def test_department_retrieve_nested(api_client):
    grand_parent = DepartmentFactory()
    parent = DepartmentFactory(parent=grand_parent)
    dep = DepartmentFactory(parent=parent)
    url = reverse('test_app:department_detail', kwargs={'pk': grand_parent.id}, query={'depth': 2})

    resp = api_client.get(url)
    assert resp.status_code == 200
    resp_data = resp.json()
    assert resp_data['id'] == grand_parent.id
    assert resp_data['name'] == grand_parent.name
    assert resp_data['children'] == [parent.to_dict()]


@pytest.mark.django_db
def test_department_update(api_client):
    dep = DepartmentFactory()
    parent = DepartmentFactory()
    url = reverse('test_app:department_detail', kwargs={'pk': dep.id})

    data = {
        'name': 'test',
        'parent_id': parent.id,
    }

    resp = api_client.patch(url, data=data, content_type="application/json")
    dep.refresh_from_db()
    assert resp.status_code == 200
    resp_data = resp.json()
    assert resp_data['id'] == dep.id
    assert resp_data['name'] == data['name']
    assert resp_data['parent_id'] == data['parent_id']


@pytest.mark.django_db
def test_department_delete_cascade(api_client):
    dep = DepartmentFactory()
    url = reverse('test_app:department_detail', kwargs={'pk': dep.id})

    data = {"mode": "cascade"}

    resp = api_client.delete(url, data, content_type="application/json")
    assert resp.status_code == 204, f'{resp.json()}'
    assert Department.objects.count() == 0


@pytest.mark.django_db
def test_department_delete_reassign(api_client):
    dep = DepartmentFactory()
    parent = DepartmentFactory()
    emps = [EmployeeFactory(department=dep) for _ in range(5)]
    url = reverse('test_app:department_detail', kwargs={'pk': dep.id})

    data = {
        "mode": "reassign",
        "reassign_to_department_id": parent.id,
    }

    resp = api_client.delete(url, data, content_type="application/json")
    assert resp.status_code == 204, f'{resp.json()}'
    assert Department.objects.count() == 1
    assert Department.objects.get(id=parent.id).employees.count() == len(emps)


@pytest.mark.django_db
def test_employee_create(api_client):
    dep = DepartmentFactory()
    url = reverse('test_app:employee_create', kwargs={'pk': dep.id})
    now = datetime.now().strftime('%Y-%m-%d')
    data = {
        'full_name': 'test testovich',
        'position': 'super chel',
        'hired_at': now,
    }

    resp = api_client.post(url, data=data)
    assert resp.status_code == 201, f'{resp.json()} {now}'
    resp_data = resp.json()
    assert resp_data['full_name'] == data['full_name']
    assert resp_data['position'] == data['position']
    assert resp_data['hired_at'] == data['hired_at']
