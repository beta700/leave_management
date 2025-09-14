from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from datetime import date, timedelta
from core.models import Role
from .models import LeaveType, LeaveRequest

User = get_user_model()

class LeaveTypeAndRequestAPITest(TestCase):
    def setUp(self):
        # Create roles
        self.admin_role = Role.objects.create(name='Admin')
        self.hr_role = Role.objects.create(name='HR')
        self.manager_role = Role.objects.create(name='Manager')
        self.employee_role = Role.objects.create(name='Employee')

        # Create users
        self.admin_user = User.objects.create_superuser('admin', 'admin@test.com', 'password', role=self.admin_role)
        self.hr_user = User.objects.create_user('hruser', 'hr@test.com', 'password', role=self.hr_role)
        self.manager_user = User.objects.create_user('manager', 'manager@test.com', 'password', role=self.manager_role)
        self.employee_user = User.objects.create_user('employee', 'employee@test.com', 'password', role=self.employee_role, manager=self.manager_user)

        # Create leave type
        self.annual_leave = LeaveType.objects.create(name='Annual Leave', max_days_per_year=20)

        # API Client
        self.client = APIClient()

    def test_admin_can_create_leave_type(self):
        self.client.force_authenticate(user=self.admin_user)
        url = '/api/leave-types/'
        data = {'name': 'Compassionate Leave', 'is_paid': True}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(LeaveType.objects.filter(name='Compassionate Leave').exists())

    def test_employee_cannot_create_leave_type(self):
        self.client.force_authenticate(user=self.employee_user)
        url = '/api/leave-types/'
        data = {'name': 'Personal Day', 'is_paid': True}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_employee_can_create_leave_request(self):
        self.client.force_authenticate(user=self.employee_user)
        url = '/api/leave-requests/'
        data = {
            'leave_type_id': self.annual_leave.id,
            'start_date': date.today() + timedelta(days=10),
            'end_date': date.today() + timedelta(days=15),
            'reason': 'Vacation'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(LeaveRequest.objects.count(), 1)
        self.assertEqual(LeaveRequest.objects.first().employee, self.employee_user)

    def test_manager_can_approve_leave_request(self):
        # Employee creates a request first
        leave_request = LeaveRequest.objects.create(
            employee=self.employee_user,
            leave_type=self.annual_leave,
            start_date=date.today() + timedelta(days=5),
            end_date=date.today() + timedelta(days=7),
            num_days=3,
            status='Pending'
        )

        # Manager approves it
        self.client.force_authenticate(user=self.manager_user)
        url = f'/api/leave-requests/{leave_request.id}/approve/'
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        leave_request.refresh_from_db()
        self.assertEqual(leave_request.status, 'Approved')

    def test_employee_cannot_approve_leave_request(self):
        leave_request = LeaveRequest.objects.create(
            employee=self.employee_user,
            leave_type=self.annual_leave,
            start_date=date.today() + timedelta(days=20),
            end_date=date.today() + timedelta(days=22),
            num_days=3,
            status='Pending'
        )

        # Employee tries to approve their own request
        self.client.force_authenticate(user=self.employee_user)
        url = f'/api/leave-requests/{leave_request.id}/approve/'
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


