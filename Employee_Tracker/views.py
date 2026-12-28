from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone
from datetime import datetime, timedelta, date

from rest_framework import viewsets, filters
from rest_framework.authentication import SessionAuthentication, TokenAuthentication
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
<<<<<<< HEAD
=======
from django.http import HttpResponse
from rest_framework import status
>>>>>>> tracker

from accounts.models import Employee, Department
from accounts.permissions import UserTypeReportPermission, UserShiftPermission, CanEditOwnProfile, DepartmentViewPermission
from .models import Shift, ActivityReport, Attendance
from .serializers import (
    EmployeeProfileSerializer, ShiftSerializer, DepartmentSerializer,
    ActivityReportSerializer, AttendanceStatsSerializer, AttendanceUpdateSerializer,
    AttendanceSupervisorSerializer, AttendanceListSerializer
)

User = get_user_model()
today = timezone.localdate()


# ===========================
# DEPARTMENT VIEWS
# ===========================
class DepartmentAPIViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    authentication_classes = [SessionAuthentication, TokenAuthentication]
    permission_classes = [IsAuthenticated, DepartmentViewPermission]

    def get_queryset(self):
        return Department.objects.all()


# ===========================
# EMPLOYEE PROFILE VIEWS
# ===========================
class EmployeeProfileViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.all()
    serializer_class = EmployeeProfileSerializer
    authentication_classes = [SessionAuthentication, TokenAuthentication]
    permission_classes = [IsAuthenticated, CanEditOwnProfile]

    def get_queryset_getattr(self):
        user = self.request.user
        if user.is_superuser or user.is_staff:
            return Employee.objects.all()
        profile = getattr(user, 'employee_profile', None)
        if profile and profile.department:
            return Employee.objects.filter(department=profile.department)
        return Employee.objects.none()

    @action(detail=False, methods=['GET', 'PUT', 'PATCH'], url_path='me')
    def me(self, request):
        try:
            profile = request.user.employee_profile
        except AttributeError:
            return Response({"error": "User has no employee profile"})

        if request.method == 'GET':
            serializer = self.get_serializer(profile)
        else:
            serializer = self.get_serializer(profile, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
        return Response(serializer.data)


<<<<<<< HEAD
=======

# ===========================
# STATIC SHIFT VIEWSET TEMPLATE
# ===========================
class StaticShiftViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = StaticShiftSerializer
    authentication_classes = [SessionAuthentication,TokenAuthentication]
    queryset = StaticShift.objects.all()
    serializer_class = StaticShiftSerializer
    permission_classes = [IsAuthenticated]


    def get_queryset(self):
        return StaticShift.objects.all()


>>>>>>> tracker
# ===========================
# SHIFT VIEWS
# ===========================
class ShiftAPIViewSet(viewsets.ModelViewSet):
    serializer_class = ShiftSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['shift_agent__user__username', 'shift_type', 'shift_status']
    ordering_fields = ['shift_date', 'shift_start_time', 'shift_created_at']
    authentication_classes = [SessionAuthentication, TokenAuthentication]
    permission_classes = [IsAuthenticated, UserShiftPermission]

    def get_queryset(self):
        user = self.request.user
        try:
            employee_profile = user.employee_profile
        except Employee.DoesNotExist:
            return Shift.objects.none()

<<<<<<< HEAD
        qs = Shift.objects.select_related(
            'shift_agent__user', 'shift_agent__department', 'created_by__user'
        ).prefetch_related('attendances')
=======
    def perform_create(self, serializer):
        try:
            employee = self.request.user.employee_profile
            if 'shift_agent' in serializer.validated_data:
                serializer.save(created_by=employee)
            else:
                serializer.save(shift_agent=employee, created_by=employee)
        except Employee.DoesNotExist:
            serializer.save()

    @action(detail=False, methods=['get'])
    def status(self,request):
        """Get the current status of the shift"""
        status = self.get_queryset().filter(shift_status='shift_completed')
        #status = self.get_queryset().all()
        serializer = self.get_serializer(status, many=True)
        return Response(serializer.data)


    @action(detail=False, methods=['get'])
    def today_shifts(self, request):
        """Get user's shifts for today"""
        today = timezone.now().date()
        shifts = self.get_queryset().filter(shift_date=today)
        serializer = self.get_serializer(shifts, many=True)
        return Response(serializer.data)
>>>>>>> tracker

        if employee_profile.user_type in ['admin','superuser','staff']:
            return qs.all()
        elif employee_profile.user_type in ['supervisor', 'manager']:
            return qs.filter(models.Q(shift_agent__supervisor=employee_profile) | models.Q(shift_agent=employee_profile))
        else:
            return qs.filter(shift_agent=employee_profile)

    def perform_create(self, serializer):
        user = self.request.user
        try:
            employee_profile = user.employee_profile
        except Employee.DoesNotExist:
            raise ValidationError({'error': 'Employee profile not found'})

        shift_agent_id = self.request.data.get('shift_agent')
        if employee_profile.user_type in ['supervisor', 'manager', 'admin'] and shift_agent_id:
            try:
                shift_agent = Employee.objects.get(id=shift_agent_id)
                if employee_profile.user_type != 'Admin' and shift_agent.supervisor != employee_profile:
                    raise ValidationError({'error': 'Can only create shifts for your team'})
            except Employee.DoesNotExist:
                raise ValidationError({'error': 'Employee not found'})
        else:
            shift_agent = employee_profile

        if Shift.objects.filter(shift_agent=shift_agent, shift_status='shift_in_progress').exists():
            raise ValidationError({'error': 'You already have an active shift'})

        shift = serializer.save(
            shift_agent=shift_agent,
            shift_date=today,
            shift_start_time=timezone.now().time(),
            shift_status='shift_in_progress',
            created_by=employee_profile
        )

        Attendance.objects.create(
            employee=shift_agent,
            shift=shift,
            clock_in_time=timezone.now(),
            status='clocked_in'
        )

    def perform_update(self, serializer):
        shift = self.get_object()
        user = self.request.user
        try:
            employee_profile = user.employee_profile
        except Employee.DoesNotExist:
            raise ValidationError({'error': 'Employee profile not found'})

        if shift.shift_status == 'shift_completed':
            raise ValidationError({'error': 'Cannot modify a completed shift'})

        if employee_profile.user_type != 'Admin':
            if shift.shift_agent != employee_profile and shift.shift_agent.supervisor != employee_profile:
                raise ValidationError({'error': 'Can only modify your shifts or your team shifts'})

        serializer.save()

    def perform_destroy(self, instance):
        user = self.request.user
        try:
            employee_profile = user.employee_profile
        except Employee.DoesNotExist:
            raise ValidationError({'error': 'Employee profile not found'})

        if instance.shift_status in ['shift_in_progress', 'shift_completed']:
            raise ValidationError({'error': 'Cannot delete an active or completed shift'})

        if employee_profile.user_type != 'Admin':
            if instance.shift_agent != employee_profile and instance.shift_agent.supervisor != employee_profile:
                raise ValidationError({'error': 'Can only delete your shifts or your team shifts'})

        instance.delete()

    # Extra endpoints: today, upcoming, cancel, my-shifts
    @action(detail=False, methods=['get'], url_path='today')
    def today_shifts(self, request):
        user = request.user
        try:
            employee = user.employee_profile
        except Employee.DoesNotExist:
            return Response({'error': 'Employee profile not found'}, status=404)

        today = today
        if employee.user_type in ['Admin','staff']:
            shifts = Shift.objects.filter(shift_date=today)
        elif employee.user_type in ['Supervisor', 'Manager']:
            shifts = Shift.objects.filter(shift_date=today).filter(models.Q(shift_agent__supervisor=employee) | models.Q(shift_agent=employee))
        else:
            shifts = Shift.objects.filter(shift_date=today, shift_agent=employee)

        serializer = self.get_serializer(shifts, many=True)
        return Response({'date': today, 'count': shifts.count(), 'shifts': serializer.data})

    @action(detail=False, methods=['get'], url_path='upcoming')
    def upcoming_shifts(self, request):
        user = request.user
        try:
            employee = user.employee_profile
        except Employee.DoesNotExist:
            return Response({'error': 'Employee profile not found'}, status=404)

        today = today
        next_week = today + timedelta(days=7)

        if employee.user_type == 'Admin':
            shifts = Shift.objects.filter(shift_date__range=[today, next_week], shift_status='shift_scheduled')
        elif employee.user_type in ['Supervisor', 'Manager']:
            shifts = Shift.objects.filter(shift_date__range=[today, next_week]).filter(models.Q(shift_agent__supervisor=employee) | models.Q(shift_agent=employee), shift_status='shift_scheduled')
        else:
            shifts = Shift.objects.filter(shift_date__range=[today, next_week], shift_agent=employee, shift_status='shift_scheduled')

        serializer = self.get_serializer(shifts.order_by('shift_date', 'shift_start_time'), many=True)
        return Response({'start_date': today, 'end_date': next_week, 'count': shifts.count(), 'shifts': serializer.data})

    @action(detail=True, methods=['patch'], url_path='cancel')
    def cancel_shift(self, request, pk=None):
        shift = self.get_object()
        try:
            employee = request.user.employee_profile
        except Employee.DoesNotExist:
            return Response({'error': 'Employee profile not found'}, status=404)

        if employee.user_type not in ['Supervisor', 'Manager', 'Admin']:
            return Response({'error': 'Only supervisors/admins can cancel shifts'}, status=403)

        if shift.shift_status in ['shift_in_progress', 'shift_completed']:
            return Response({'error': 'Cannot cancel an active or completed shift'}, status=400)

        if employee.user_type != 'Admin' and shift.shift_agent.supervisor != employee:
            return Response({'error': 'Can only cancel shifts of your team'}, status=403)

        shift.shift_status = 'shift_cancelled'
        shift.save()
        serializer = self.get_serializer(shift)
        return Response({'message': 'Shift cancelled', 'shift': serializer.data})

    @action(detail=False, methods=['get'], url_path='my-shifts')
    def my_shifts(self, request):
        try:
            employee = request.user.employee_profile
        except Employee.DoesNotExist:
            return Response({'error': 'Employee profile not found'}, status=404)

        today = today
        past_30 = today - timedelta(days=30)
        next_30 = today + timedelta(days=30)

        shifts = Shift.objects.filter(shift_agent=employee, shift_date__range=[past_30, next_30]).order_by('-shift_date')
        serializer = self.get_serializer(shifts, many=True)
        return Response({'employee': employee.user.username, 'count': shifts.count(), 'shifts': serializer.data})


# ===========================
# REPORTS VIEW
# ===========================
class ReportsViewSet(viewsets.ModelViewSet):
    serializer_class = ActivityReportEmployeeSerializer
    queryset = ActivityReport.objects.all()
    serializer_class = ActivityReportSerializer
    permission_classes = [IsAuthenticated, UserTypeReportPermission]
    authentication_classes = [SessionAuthentication, TokenAuthentication]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['activity_type', 'activity_status']
    ordering_fields = ['activity_type', 'activity_status']
    pagination_class = PageNumberPagination
<<<<<<< HEAD
=======
    authentication_classes = [TokenAuthentication,SessionAuthentication]
    ordering = ['-activity_submitted_at']

    def is_supervisor(self):
        """Check if current user is a supervisor"""
        try:
            employee = self.request.user.employee_profile
            # Debug: Print the user type
            print(f"DEBUG: User {self.request.user} is type: {employee.user_type}")
            return employee.user_type == 'supervisor'
        except Exception as e:
            print(f"DEBUG: Error checking supervisor: {e}")
            return False

    def get_serializer_class(self):
        """Return different serializers based on user role"""
        if self.is_supervisor():
            print("DEBUG: Using SupervisorSerializer")
            return ActivityReportSupervisorSerializer
        else:
            print("DEBUG: Using EmployeeSerializer")
            return ActivityReportEmployeeSerializer


    def get_serializer_class(self):
        """Return different serializers based on user role"""
        try:
            employee = self.request.user.employee_profile
            if employee.user_type == 'supervisor':
                return ActivityReportSupervisorSerializer
        except Employee.DoesNotExist:
            pass

        return ActivityReportEmployeeSerializer
>>>>>>> tracker

    def get_queryset(self):
        employee_profile = self.request.user.employee_profile
        if employee_profile.user_type == 'Supervisor':
            return ActivityReport.objects.filter(employee__supervisor=employee_profile)
        return ActivityReport.objects.filter(employee=employee_profile)

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        report = self.get_object()
        current_supervisor = request.user.employee_profile

        if report.employee.supervisor != current_supervisor and current_supervisor.user_type != 'Admin':
            return Response({'detail': 'Can only approve reports from direct reports'}, status=403)

        report.is_approved = True
        report.approved_by = current_supervisor
        report.activity_approved_at = timezone.now()
        report.save()
        return Response({'status': 'approved'})


# ===========================
# ATTENDANCE VIEWSET (all endpoints merged)
# ===========================
class AttendanceViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, UserTypeReportPermission]
    serializer_class = AttendanceListSerializer
    queryset = Attendance.objects.all()

    def get_queryset(self):
        user = self.request.user
        try:
            employee_profile = user.employee_profile
        except Employee.DoesNotExist:
            return Attendance.objects.none()

        qs = Attendance.objects.select_related('shift_attendance', 'employee__user')

        if employee_profile.user_type in ['Admin','Staff','Supervisor']:
            return qs.all()
        elif employee_profile.user_type in ['Supervisor', 'Manager']:
            return qs.filter(employee__supervisor=employee_profile) | qs.filter(employee=employee_profile)
        return qs.filter(employee=employee_profile)

    def get_serializer_class(self):
        return AttendanceListSerializer

    # =========================
    # Clock-in / Clock-out / Status / Today-summary
    # =========================
    @action(detail=False, methods=['GET'], url_path='status')
    def status(self, request):
        try:
            employee = request.user.employee_profile
        except Employee.DoesNotExist:
            return Response({'detail': 'Employee profile not found'}, status=404)

        active = Attendance.objects.filter(
            employee=employee,
            status='clocked_in',
            clock_out_time__isnull=True
        ).select_related('shift_attendance').first()

        today_shift = Shift.objects.filter(
            shift_agent=employee,shift_date=today).first()
        print(today_shift)

<<<<<<< HEAD
        # Base response always includes these
        response = {
            'is_clocked_in': bool(active),
            'attendance_status': active.status if active else 'not_clocked_in',
            'attendance_id': active.id if active else None,
            'clock_in_time': active.clock_in_time if active else None,
            'clock_out_time': active.clock_out_time if active else None,
            'duration_so_far': calculate_current_duration(active.clock_in_time) if active else None,
        }

        # Attach shift info if available
        if active and active.shift_attendance:
            response['shift'] = {
                'id': active.shift_attendance.id,
                'shift_type': active.shift_attendance.shift_type,
                'shift_type_display': active.shift_attendance.get_shift_type_display(),
                'scheduled_start': active.shift_attendance.shift_start_time,
                'scheduled_end': active.shift_attendance.shift_end_time,
                'shift_status': active.shift_attendance.shift_status,
            }
        elif today_shift:
            response['upcoming_shift'] = {
                'id': today_shift.id,
                'shift_type': today_shift.shift_type,
                'shift_type_display': today_shift.get_shift_type_display(),
                'scheduled_start': today_shift.shift_start_time,
                'scheduled_end': today_shift.shift_end_time,
                'shift_status': today_shift.shift_status,
            }

        return Response(response)

    @action(detail=False, methods=['POST'], url_path='clock-in')
    def clock_in(self, request):
        try:
            employee = request.user.employee_profile
        except Employee.DoesNotExist:
            return Response({'detail': 'Employee profile not found'}, status=404)

        active = Attendance.objects.filter(employee=employee, status='clocked_in', clock_out_time__isnull=True).first()
        if active:
            return Response({'detail': 'Already clocked in', 'attendance_id': active.id, 'clock_in_time': active.clock_in_time}, status=400)

        today_shift = Shift.objects.filter(shift_agent=employee, shift_date=today).first()
        attendance = Attendance.objects.create(
            employee=employee,
            shift_attendance=today_shift,
            clock_in_time=timezone.now(),
            status='clocked_in',
        )
        if today_shift:
            today_shift.shift_status = 'shift_in_progress'
            today_shift.save()

        response = {
            'message': 'Clocked in successfully',
            'attendance_id': attendance.id,
            'clock_in_time': attendance.clock_in_time,
            'status': attendance.status,
            'is_scheduled': bool(today_shift)
        }
        if today_shift:
            response['shift'] = {
                'id': today_shift.id,
                'shift_type': today_shift.shift_type,
                'shift_type_display': today_shift.get_shift_type_display(),
                'scheduled_start': today_shift.shift_start_time,
                'scheduled_end': today_shift.shift_end_time
            }
        else:
            response['note'] = 'Unscheduled work - no shift assigned'

        return Response(response, status=201)

    @action(detail=False, methods=['POST'], url_path='clock-out')
    def clock_out(self, request):
        try:
            employee = request.user.employee_profile
        except Employee.DoesNotExist:
            return Response({'detail': 'Employee profile not found'}, status=404)

        active = Attendance.objects.filter(
            employee=employee,
            status='clocked_in',
            clock_out_time__isnull=True
        ).select_related('shift_attendance').first()

        if not active:
            return Response({'detail': 'Not clocked in'}, status=400)

        active.clock_out_time = timezone.now()
        active.status = 'clocked_out'
        active.save()

        if active.shift_attendance:
            active.shift_attendance.shift_status = 'shift_completed'
            active.shift_attendance.save()

        response = {
            'message': 'Clocked out successfully',
            'attendance_id': active.id,
            'clock_in_time': active.clock_in_time,
            'clock_out_time': active.clock_out_time,
            'duration_hours': active.duration_hours,
            'attendance_status': active.status,
            'prompt_report': True
        }

        if active.shift_attendance:
            scheduled_duration = calculate_scheduled_duration(active.shift_attendance)
            variance = float(active.duration_hours) - scheduled_duration if scheduled_duration else 0
            response['shift'] = {
                'id': active.shift_attendance.id,
                'shift_type': active.shift_attendance.shift_type,
                'shift_type_display': active.shift_attendance.get_shift_type_display(),
                'scheduled_start': active.shift_attendance.shift_start_time,
                'scheduled_end': active.shift_attendance.shift_end_time,
                'shift_status': active.shift_attendance.shift_status,
                'scheduled_duration': scheduled_duration,
                'variance_hours': round(variance, 2)
            }

        return Response(response)

    @action(detail=False, methods=['GET'], url_path='today')
    def today(self, request):
        try:
            employee = request.user.employee_profile
        except Employee.DoesNotExist:
            return Response({'detail': 'Employee profile not found'}, status=404)

        today = date.today()
        attendances = Attendance.objects.filter(
            employee=employee,
            clock_in_time__date=today
        ).select_related('shift_attendance')

        today_shift = Shift.objects.filter(
            shift_agent=employee,
            shift_date=today
        ).first()

        summary = {
            'date': today,
            'has_shift': bool(today_shift),  # scheduled shift exists
            'has_attendance': attendances.exists(),
            'attendances': []
        }

        if today_shift:
            summary['shift'] = {
                'id': today_shift.id,
                'shift_type': today_shift.shift_type,
                'shift_type_display': today_shift.get_shift_type_display(),
                'scheduled_start': today_shift.shift_start_time,
                'scheduled_end': today_shift.shift_end_time,
                'status': today_shift.shift_status
            }

        for a in attendances:
            summary['attendances'].append({
                'id': a.id,
                'clock_in_time': a.clock_in_time,
                'clock_out_time': a.clock_out_time,
                'duration_hours': a.duration_hours,
                'status': a.status,
                'shift_attendance': a.shift_attendance.shift_type if a.shift_attendance else None,
                'shift_type_display': a.shift_attendance.get_shift_type_display() if a.shift_attendance else None
            })

        return Response(summary)


# ===========================
# HELPER FUNCTIONS
# ===========================
def calculate_current_duration(clock_in_time):
    if clock_in_time:
        delta = timezone.now() - clock_in_time
        return round(delta.total_seconds() / 3600, 2)
    return 0


def calculate_scheduled_duration(shift):
    if shift and shift.shift_start_time and shift.shift_end_time:
        start = datetime.combine(today, shift.shift_start_time)
        end = datetime.combine(today, shift.shift_end_time)
        if end < start:
            end += timedelta(days=1)
        delta = end - start
        return round(delta.total_seconds() / 3600, 2)
    return None
=======
        # Create attendance record for validation
        attendance = Attendance(
            employee=request.user.employee_profile,
            shift_attendance=shift
        )

        # Validate clock-in time
        validation_result = attendance.validate_clock_in()

        if not validation_result['success']:
            return Response(validation_result, status=status.HTTP_400_BAD_REQUEST)

        # Save attendance after validation passes
        attendance.save()

        # Update shift status
        shift.shift_status = 'shift_in_progress'
        shift.save()

        serializer = self.get_serializer(attendance)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['post'])
    def clock_out(self, request):
        """User clocks out"""
        attendance_id = request.data.get('attendance_id')
        employee_profile = request.user.employee_profile

        active_attendances = Attendance.objects.filter(
            employee=employee_profile,
            clock_out_time__isnull=True
        ).order_by('-created_at')


        if attendance_id:
            active_attendances = active_attendances.filter(id=attendance_id)

            attendance = active_attendances.first()

        if not attendance:
            return Response({'error': 'No active clock-in found'}, status=status.HTTP_404_NOT_FOUND)

        # Set clock_out_time
        attendance.clock_out_time = timezone.now()

        # Validate clock-out (duration and hours check)
        validation_result = attendance.validate_clock_out()

        # Save attendance (status set by validate_clock_out)
        attendance.save()

        # Update shift status based on validation result
        if validation_result['success']:
            attendance.shift_attendance.shift_status = 'shift_completed'
        else:
            attendance.shift_attendance.shift_status = 'shift_incomplete'  # Didn't meet hours

        attendance.shift_attendance.save()

        # Return validation result with attendance data
        response_data = {
            **validation_result,
            'attendance': self.get_serializer(attendance).data
        }

        http_status = status.HTTP_200_OK if validation_result['success'] else status.HTTP_400_BAD_REQUEST
        return Response(response_data, status=status.HTTP_200_OK)


    @action(detail=False, methods=['get'])
    def status(self, request):
        """
        Dynamically extracts and evaluates the active logging status
        and time metrics for the currently authenticated agent profile.
        """
        employee_profile = request.user.employee_profile


        # 1. Fetch the absolute latest attendance tracking row for this employee
        attendance_record = Attendance.objects.filter(
            employee=request.user.employee_profile,
            clock_out_time__isnull=True
        ).order_by('-created_at').first()  # .first() converts the QuerySet into a single object or None

        # 2. Check if a profile history item exists to avoid serializing None values
        if not attendance_record:
            return Response({
                "is_clocked_in": False,
                "clock_in_time": None,
                "status": "clocked_out",
                "data": None,
                "message": "No active operational deployment logs found."
            }, status=status.HTTP_200_OK)

        # 3. Serialize the single flat data object instance securely
        serializer = self.get_serializer(attendance_record)

        # 4. Construct a clear custom dictionary structure matching your frontend framework expectation
        response_payload = {
            "is_clocked_in": attendance_record.status == 'clocked_in',
            "clock_in_time": attendance_record.clock_in_time,
            "status": attendance_record.status,
            "data": serializer.data
        }

        return Response(response_payload, status=status.HTTP_200_OK)

    @action(detail=False, methods=['get'])
    def today(self, request):
        """Get today's attendance log with optional search filtering"""
        today_date = timezone.now().date()
        employee_profile = request.user.employee_profile

        # 1. Base query: Filter for today's logs for this specific employee
        queryset = Attendance.objects.filter(
            employee=employee_profile,
            date=today_date
        )

        # 2. Extract and apply search parameter if provided
        search_query = request.query_params.get('search', None)
        if search_query:
            # Searches across status, clock_in_time, or shift name (if related)
            queryset = queryset.filter(
                Q(status__icontains=search_query) |
                Q(clock_in_time__icontains=search_query)
                # Add other fields here if needed, e.g., Q(shift__name__icontains=search_query)
            )

        # 3. Grab the most recent matching record
        attendance_record = queryset.order_by('-created_at').first()

        if not attendance_record:
            return Response({
                "is_clocked_in": False,
                "clock_in_time": None,
                "status": "clocked_out",
                "message": "No matching operational deployment logs found for today."
            }, status=status.HTTP_200_OK)

        # 4. Serialize and return payload
        serializer = self.get_serializer(attendance_record)
        is_currently_in = attendance_record.status == 'clocked_in'

        response_payload = {
            "is_clocked_in": is_currently_in,
            "clock_in_time": attendance_record.clock_in_time,
            "status": attendance_record.status,
            "data": serializer.data
        }
        return Response(response_payload, status=status.HTTP_200_OK)


>>>>>>> tracker
