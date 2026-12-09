import datetime

import pyotp
from django.http import HttpResponse, FileResponse
from docxtpl import DocxTemplate
from django.conf import settings
from openpyxl import  Workbook
from rest_framework.viewsets import GenericViewSet
from rest_framework import mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import pagination
from rest_framework import serializers

from django.contrib.auth.models import User
from django.contrib.auth import logout as django_logout
from django.contrib.auth import login as django_login
from django.contrib.auth import authenticate

from marks.models import Discipline, Group, Lesson, Mark, Profile
from marks.permissions import TotpRequired
from marks.serializers import DisciplineSerializer, GroupSerializer, LessonSerializer, MarkSerializer, StudentSerializer


class StudentsViewSet(
    mixins.ListModelMixin,
    GenericViewSet
):
    queryset = User.objects.filter(profile__role=Profile.Role.student)\
        .select_related('profile', 'profile__group')
    serializer_class = StudentSerializer
    pagination_class = pagination.PageNumberPagination

    @action(methods=['GET'], detail=False, url_path='generate-word')
    def generate_word(self, request, *args, **kwargs):
        path = settings.BASE_DIR / 'templates' / 'marks' / "Шаблон.docx"
        doc = DocxTemplate(path)

        students = self.get_queryset().select_related('profile', 'profile__group')

        name = "Первый шаблон"
        context = {
            "name": name,
            "items": [
                {
                    "fio": f"{s.first_name} {s.last_name}",
                    "username": s.username,
                    "group": s.profile.group.title
                 }
                for s in students
            ]
        }

        doc.render(context)

        import io
        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)

        response =  FileResponse(
            buffer,
            as_attachment=True,
            filename=f"{name}.docx"
        )
        return response

    @action(methods=['GET'], detail=False, url_path='generate-excel')
    def generate_excel(self, request, *args, **kwargs):
        wb = Workbook()
        ws = wb.active
        students = self.get_queryset().select_related('profile', 'profile__group')

        for s in students:
            ws.append([
                f"{s.first_name} {s.last_name}",
                s.username,
                s.profile.group.title,
            ])

        import io
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)

        response = FileResponse(
            buffer,
            as_attachment=True,
            filename=f"Выгрузка.xlsx"
        )
        return response

class GroupViewSet(
    mixins.CreateModelMixin, 
    mixins.DestroyModelMixin, 
    mixins.RetrieveModelMixin, 
    mixins.UpdateModelMixin, 
    mixins.ListModelMixin, 
    GenericViewSet
):
    queryset = Group.objects.all()
    serializer_class = GroupSerializer


    @action(methods=['GET'], detail=True, url_path='students')
    def get_students(self, *args, **kwargs):
        group = self.get_object()
        students = group.students.all().select_related('user')
        serializer = StudentSerializer([i.user for i in students], many=True)
        return Response(serializer.data)
    

    @action(methods=['GET'], detail=True, url_path="disciplines")
    def get_disciplines(self, *args, **kwargs):
        group = self.get_object()
        disciplines = DisciplineSerializer(group.disciplines.all(), many=True)

        return Response(disciplines.data)


class LessonViewSet(
    mixins.CreateModelMixin, 
    mixins.DestroyModelMixin, 
    mixins.RetrieveModelMixin, 
    mixins.UpdateModelMixin, 
    mixins.ListModelMixin, 
    GenericViewSet
):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer


class DisciplineViewSet(
    mixins.CreateModelMixin, 
    mixins.DestroyModelMixin, 
    mixins.RetrieveModelMixin, 
    mixins.UpdateModelMixin, 
    mixins.ListModelMixin, 
    GenericViewSet
):
    queryset = Discipline.objects.all()
    serializer_class = DisciplineSerializer

    @action(methods=['GET'], detail=False, url_path="my")
    def get_my(self, *args, **kwargs):
        disciplines = Discipline.objects.filter(teacher=self.request.user)
        serializer = DisciplineSerializer(disciplines, many=True)
        return Response(serializer.data)

    @action(methods=['GET'], detail=True, url_path="lessons")
    def get_lessons(self, *args, **kwargs):
        discipline = self.get_object()
        lessons = discipline.lessons.all()
        serializer = LessonSerializer(lessons, many=True)

        return Response(serializer.data)

    @action(methods=['GET'], detail=True, url_path="marks")
    def get_marks(self, *args, **kwargs):
        discipline = self.get_object()
        marks = Mark.objects.filter(
            lesson__in=Lesson.objects.filter(discipline_id=discipline.id)
        )
        serializer = MarkSerializer(marks, many=True)

        return Response(serializer.data)
    
    @action(methods=['GET'], detail=True, url_path="groups")
    def get_groups(self, *args, **kwargs):
        discipline = self.get_object()

        serialzer = GroupSerializer(discipline.group)
        return Response([serialzer.data])


class MarkViewSet(
    mixins.CreateModelMixin, 
    mixins.DestroyModelMixin, 
    mixins.RetrieveModelMixin, 
    mixins.UpdateModelMixin, 
    mixins.ListModelMixin, 
    GenericViewSet
):
    queryset = Mark.objects.all()
    serializer_class = MarkSerializer

    @action(detail=False, methods=['POST'], url_path='toggle', permission_classes=[TotpRequired])
    def toggle(self, *args, **kwargs):
        class InnerSerializer(serializers.Serializer):
            student_id = serializers.IntegerField()
            lesson_id = serializers.IntegerField()

        serializer = InnerSerializer(data=self.request.data)
        serializer.is_valid()

        mark = Mark.objects.filter(
                    student_id=serializer.validated_data['student_id'], 
                    lesson_id=serializer.validated_data['lesson_id'], 
                ).first()

        if mark:
            mark.delete()
        else:
            Mark.objects.get_or_create(
                student_id=serializer.validated_data['student_id'], 
                lesson_id=serializer.validated_data['lesson_id'], 
                teacher_id=self.request.user.id,
            )

        return Response()


class ProfileViewSet(GenericViewSet):
    queryset = User.objects.all()

    @action(detail=False, url_path="refresh-totp", methods=['POST'])
    def refresh_totp(self, request, *args, **kwargs):
        random_str = pyotp.random_base32()
        self.request.user.profile.totp_key = random_str
        self.request.user.profile.save()

        k = pyotp.totp.TOTP(self.request.user.profile.totp_key)

        url  = k.provisioning_uri(name=self.request.user.username, issuer_name="Система отмечания")
        return Response({
            "url": url
        })

    @action(detail=False, url_path="validate-totp", methods=["POST"])
    def validate_totp(self, request, *args, **kwargs):
        class InnerSerializer(serializers.Serializer):
            key = serializers.CharField()
        
        serializer = InnerSerializer(data=self.request.data)
        serializer.is_valid()
        
        k = pyotp.totp.TOTP(self.request.user.profile.totp_key)

        if k.verify(serializer.validated_data['key']):
            request.session["totp_activated"] = True
            request.session['totp_timeout'] = datetime.now() + datetime.timedelta(seconds=30)
            return Response({'status': 'ok'})

        request.session["totp_activated"] = False
        return Response({'status': 'resticted'})
    

    @action(detail=False, url_path="me", methods=['GET'])
    def get_me(self, request, *args, **kwargs):
        data = {
            'is_authenticated': self.request.user.is_authenticated
        }

        if self.request.user.is_authenticated:
            data.update({
                "username": self.request.user.username,
                "id": self.request.user.id,
                "role": self.request.user.profile.role,
                "group": self.request.user.profile.group.title if self.request.user.profile.group else None,
            })

        return Response(data=data)

    @action(detail=False, url_path="logout", methods=['POST'])
    def logout(self, *args, **kwargs):
        django_logout(self.request)

        return Response()

    @action(detail=False, url_path="login", methods=['POST'])
    def login(self, *args, **kwargs):
        username = self.request.data['username']
        password = self.request.data['password']

        success = False
        status_code = 403
        
        user = authenticate(username=username, password=password)
        if user:
            success = True
            status_code = 200
            django_login(self.request, user)

        return Response({
            'success': success
        }, status=status_code)

    @action(detail=False, url_path="register", methods=['POST'])
    def register(self, *args, **kwargs):
        username = self.request.data['username']
        password = self.request.data['password']
        User.objects.create_user(
            
        )
        pass

    @action(detail=False, url_path="activate_user", methods=['POST'])
    def activate_user(self, *args, **kwargs):
        pass