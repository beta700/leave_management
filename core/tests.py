from django.test import TestCase
from django.contrib.auth import get_user_model
from core.models import Role

User = get_user_model()

class RoleModelTest(TestCase):
    def test_role_creation(self):
        role = Role.objects.create(name='Employee', description='Standard employee role')
        self.assertEqual(role.name, 'Employee')
        self.assertEqual(role.description, 'Standard employee role')

    def test_role_str_representation(self):
        role = Role.objects.create(name='Manager')
        self.assertEqual(str(role), 'Manager')

class UserModelTest(TestCase):
    def setUp(self):
        self.employee_role = Role.objects.create(name='Employee')
        self.manager_role = Role.objects.create(name='Manager')

    def test_user_creation(self):
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='password123',
            role=self.employee_role
        )
        self.assertEqual(user.username, 'testuser')
        self.assertTrue(user.check_password('password123'))
        self.assertEqual(user.role, self.employee_role)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_superuser_creation(self):
        admin_user = User.objects.create_superuser(
            username='adminuser',
            email='admin@example.com',
            password='adminpassword',
            role=self.manager_role # Assigning manager role for testing purposes
        )
        self.assertEqual(admin_user.username, 'adminuser')
        self.assertTrue(admin_user.check_password('adminpassword'))
        self.assertTrue(admin_user.is_staff)
        self.assertTrue(admin_user.is_superuser)
        self.assertEqual(admin_user.role, self.manager_role)

    def test_user_str_representation(self):
        user = User.objects.create_user(
            username='anotheruser',
            email='another@example.com',
            password='password123',
            role=self.employee_role
        )
        self.assertEqual(str(user), 'anotheruser')

    def test_user_manager_relationship(self):
        manager = User.objects.create_user(
            username='manager1',
            email='manager1@example.com',
            password='pass123',
            role=self.manager_role
        )
        employee = User.objects.create_user(
            username='employee1',
            email='employee1@example.com',
            password='pass123',
            role=self.employee_role,
            manager=manager
        )
        self.assertEqual(employee.manager, manager)
        self.assertIn(employee, manager.subordinates.all())

