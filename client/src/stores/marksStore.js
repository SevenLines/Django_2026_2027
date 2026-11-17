import axios from "axios";
import { defineStore } from "pinia";
import { onBeforeMount, ref, computed, watch } from "vue";

const useMarksStore = defineStore("MarksStore", () => {
    const currentDiscipline = ref();
    const currentGroup = ref();

    const disciplines = ref([]);
    const groups = ref([]);
    const students = ref([]);
    const lessons = ref([]);
    const marks = ref([]);

    const marksByStudentLesson = computed(() => {
        let result = {};
        for(let m of marks.value) {
            if (!result[m.student]) {
                result[m.student] = {}
            }
            result[m.student][m.lesson] = 1;
        }
        return result;
    })

    async function fetchDisciplines() {
        const r = await axios.get('/api/disciplines/my/');
        disciplines.value = r.data;
        if (disciplines.value.length > 0) {
            let defauleDiscipline = localStorage.currentDiscipline;
            let realDiscipline = disciplines.value.find(x => x.id == defauleDiscipline);
            if (realDiscipline) {
                currentDiscipline.value = defauleDiscipline;
            } else {
                currentDiscipline.value = disciplines.value[0].id;
            }
        }
    }

    async function fetchGroups() {
        if (currentDiscipline.value) {
            const r = await axios.get(`/api/disciplines/${currentDiscipline.value}/groups/`);
            groups.value = r.data;
            if (groups.value.length>0) {
                currentGroup.value = groups.value[0].id;
            }
        }
    }

    async function fetchStudents() {
        if (currentGroup.value) {
            const r = await axios.get(`/api/groups/${currentGroup.value}/students/`);
            students.value = r.data
        }
    }

    async function fetchLessons() {
        if (currentDiscipline.value) {
            const r = await axios.get(`/api/disciplines/${currentDiscipline.value}/lessons/`);
            lessons.value = r.data
        }
    }

    async function fetchMarks() {
        if (currentDiscipline.value) {
            const r = await axios.get(`/api/disciplines/${currentDiscipline.value}/marks/`);
            marks.value = r.data
        }
    }

    async function toggleMark(lessonId, studentId) {
        await axios.post(`/api/marks/toggle/`, {
            lesson_id: lessonId,
            student_id: studentId
        });
        fetchMarks();
    }

    watch(currentDiscipline, async () => {
        fetchGroups();
        fetchLessons();
        fetchMarks();
        localStorage.currentDiscipline = currentDiscipline.value
    })

    watch(currentGroup, () => {
        fetchStudents();
    })

    onBeforeMount(() => {
        fetchDisciplines();
    })

    return {
        currentDiscipline,
        currentGroup,
        disciplines,
        groups,
        students,
        lessons,

        marksByStudentLesson,

        toggleMark,
    }
})

export default useMarksStore;