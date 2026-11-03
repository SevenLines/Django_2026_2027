from rest_framework import serializers

from marks.models import Discipline, Group, Lesson, Mark
from django.contrib.auth.models import User

class GroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = '__all__'


class DisciplineSerializer(serializers.ModelSerializer):
    class Meta:
        model = Discipline
        fields = '__all__'


class LessonSerializer(serializers.ModelSerializer):
    discipline_instance = DisciplineSerializer(source='discpline', read_only=True)
    class Meta:
        model = Lesson
        fields = '__all__'


class MarkSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mark
        fields = '__all__'                        


class StudentSerializer(serializers.ModelSerializer):
    # group = GroupSerializer(source="profile__group")
    group_id = serializers.SerializerMethodField("get_group_id")
    group_title = serializers.SerializerMethodField("get_group_title")

    class Meta:
        model = User
        fields = ['id', 'first_name', 'last_name', 'username', "group_id", 'group_title']

    def get_group_id(self, instance):
        return instance.profile.group_id


    def get_group_title(self, instance):
        return instance.profile.group.title   