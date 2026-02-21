import factory

from test_app.models import Department, Employee


class DepartmentFactory(factory.django.DjangoModelFactory):
    name = factory.Faker('name')

    class Meta:
        model = Department


class EmployeeFactory(factory.django.DjangoModelFactory):
    full_name = factory.Faker('name')
    department = factory.SubFactory(DepartmentFactory)
    position = factory.Faker('word')
    hired_at = factory.Faker('date')

    class Meta:
        model = Employee
