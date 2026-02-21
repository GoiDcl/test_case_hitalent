from django.db import models


class Department(models.Model):
    name: str = models.CharField(verbose_name='Название', max_length=200)
    parent: 'Department' = models.ForeignKey(
        verbose_name='Родительское подразделение',
        to='self',
        on_delete=models.CASCADE,
        related_name='children',
        blank=True,
        null=True,
    )
    created_at = models.DateTimeField(verbose_name='Дата создания', auto_now_add=True)

    class Meta:
        verbose_name: str = 'Подразделение'
        verbose_name_plural: str = 'Подразделения'
        ordering: list[str] = ['-created_at']

    def __str__(self):
        return self.name

    def to_dict(self, depth: int = 1) -> dict:
        """Сериализует объект в словарь, включая сериализацию вложенных объектов до уровня depth."""
        children_list: list[dict] = []
        children = self.children.all()
        if children and depth > 0:
            children_list = [child.to_dict(depth - 1) for child in children]
        return {
            'id': self.id,
            'name': self.name,
            'parent_id': self.parent.id if self.parent else None,
            'created_at': f'{self.created_at:%Y-%m-%d %H:%M:%S}',
            'children': children_list,
        }


class Employee(models.Model):
    department: 'Department' = models.ForeignKey(
        verbose_name='Подразделение',
        to=Department,
        on_delete=models.CASCADE,
        related_name='employees',
    )
    full_name: str = models.CharField(verbose_name='Полное имя', max_length=200)
    position: str = models.CharField(verbose_name='Должность', max_length=200)
    hired_at = models.DateField(verbose_name='Дата найма', blank=True, null=True)
    created_at = models.DateTimeField(verbose_name='Дата создания', auto_now_add=True)

    class Meta:
        verbose_name: str = 'Сотрудник'
        verbose_name_plural: str = 'Сотрудники'
        ordering: list[str] = ['-created_at']

    def __str__(self):
        return self.full_name

    def to_dict(self) -> dict:
        """Сериализует объект в словарь."""
        return {
            'id': self.id,
            'full_name': self.full_name,
            'position': self.position,
            'department_id': self.department.id,
            'hired_at': f'{self.hired_at:%Y-%m-%d}',
            'created_at': f'{self.created_at:%Y-%m-%d %H:%M:%S}',
        }
