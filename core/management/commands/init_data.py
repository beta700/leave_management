
from django.core.management.base import BaseCommand
from core.models import Role, User
from leaves.models import LeaveType

class Command(BaseCommand):
    help = 'Initializes roles, a default admin user, and common leave types.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Initializing roles...'))
        roles_to_create = ['Admin', 'HR', 'Manager', 'Employee']
        for role_name in roles_to_create:
            role, created = Role.objects.get_or_create(name=role_name)
            if created:
                self.stdout.write(self.style.SUCCESS(f'Successfully created role: {role_name}'))
            else:
                self.stdout.write(self.style.WARNING(f'Role already exists: {role_name}'))

        # Create a default admin user if not exists
        admin_role = Role.objects.get(name='Admin')
        if not User.objects.filter(username='superadmin').exists():
            User.objects.create_superuser(
                username='superadmin',
                email='superadmin@example.com',
                password='superadminpassword',
                role=admin_role
            )
            self.stdout.write(self.style.SUCCESS('Successfully created superadmin user.'))
        else:
            self.stdout.write(self.style.WARNING('Superadmin user already exists.'))

        self.stdout.write(self.style.SUCCESS('Initializing leave types...'))
        leave_types_to_create = [
            {'name': 'Annual Leave', 'is_paid': True, 'is_accumulative': True, 'max_days_per_year': 21, 'requires_document': False},
            {'name': 'Sick Leave', 'is_paid': True, 'is_accumulative': False, 'max_days_per_year': 15, 'requires_document': True},
            {'name': 'Unpaid Leave', 'is_paid': False, 'is_accumulative': False, 'max_days_per_year': None, 'requires_document': False},
            {'name': 'Emergency Leave', 'is_paid': True, 'is_accumulative': False, 'max_days_per_year': 3, 'requires_document': False},
            {'name': 'Maternity Leave', 'is_paid': True, 'is_accumulative': False, 'max_days_per_year': 90, 'requires_document': True},
        ]

        for leave_type_data in leave_types_to_create:
            leave_type, created = LeaveType.objects.get_or_create(name=leave_type_data['name'], defaults=leave_type_data)
            if created:
                self.stdout.write(self.style.SUCCESS(f'Successfully created leave type: {leave_type.name}'))
            else:
                self.stdout.write(self.style.WARNING(f'Leave type already exists: {leave_type.name}'))

        self.stdout.write(self.style.SUCCESS('Initial data setup complete.'))


