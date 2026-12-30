from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models

USER_TYPE = [
    ('supervisor', 'Supervisor'),
    ('employee_agent', 'Employee Agent'),
    ('admin', 'Admin'),
]

class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name', 'username']

    @property
    def user_type(self):
        # Delegate to profile. No profile = treat as agent, no dead fallback query.
        profile = getattr(self, 'employee_profile', None)
        return profile.user_type if profile else 'employee_agent'

    def __str__(self):
        return self.username

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        db_table = 'Users'

class Employee(models.Model):
    # One user = one profile. Reverse: user.employee_profile
    user = models.OneToOneField(
        CustomUser, on_delete=models.CASCADE, related_name='employee_profile'
    )
    hire_date = models.DateField(null=True, blank=True)
    bio = models.TextField(null=True, blank=True)

    # One employee = one department. Reverse: department.employees.all()
    # SET_NULL: deleting department must not delete employees.
    department = models.ForeignKey(
        'Department', on_delete=models.SET_NULL, blank=True, null=True,
        related_name='employees',
    )
    user_type = models.CharField(max_length=20, choices=USER_TYPE, default='employee_agent')

    # Reverse: supervisor.supervised_employees.all()
    supervisor = models.ForeignKey(
        'self', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='supervised_employees',
    )
    is_active = models.BooleanField(default=True)

    # Names live on CustomUser, delegate instead of duplicating fields
    @property
    def username(self):
        return self.user.username

    @property
    def first_name(self):
        return self.user.first_name

    @property
    def last_name(self):
        return self.user.last_name

    @property
    def email(self):
        return self.user.email

    @property
    def full_name(self):
        return f"{self.user.first_name} {self.user.last_name}".strip() or self.user.username

    @property
    def is_admin(self):
        return self.user_type == 'admin'

    def clean(self):
        # Agents and supervisors must have department. Admin exempt.
        if self.user_type != 'admin' and not self.department_id:
            raise ValidationError("Only admin can have no department.")

    def __str__(self):
        return f"{self.user.username}, {self.department}, {self.user_type}"

    class Meta:
        verbose_name = 'Employee'
        verbose_name_plural = 'Employees'
        ordering = ['user__id']
        # No unique_together: OneToOne already = one user, one department

class Department(models.Model):
    title = models.CharField(max_length=100)
    description = models.CharField(
        max_length=100, blank=True, null=True, default='Enterprise Support'
    )
    # Reverse: employee.managed_by.all() = departments he heads, kept per your preference
    head_node = models.ForeignKey(
        Employee, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='managed_by',
    )

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'Department'
        verbose_name_plural = 'Departments'
        db_table = 'Department'
        ordering = ['title']