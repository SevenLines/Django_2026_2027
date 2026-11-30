<script setup>
import useMarksStore from '@/stores/marksStore';
import MarkupTableCell from './MarkupPageComponents/MarkupTableCell.vue';
import { storeToRefs } from 'pinia';
import _ from 'lodash';

const marksStore = useMarksStore();
const {
    currentDiscipline,
    currentGroup,
    disciplines,
    groups,
    students,
    lessons,

    marksByStudentLesson,
} = storeToRefs(marksStore)

function toggleMark(lessonId, studentId) {
    marksStore.toggleMark(lessonId, studentId);
}
</script>

<template>
    дисциплина: 
    <select class="form-select" v-model="currentDiscipline">
        <option v-for="d in disciplines" :value="d.id">{{ d.title }}</option>
    </select>

    группа: 
    <select class="form-select" v-model="currentGroup">
        <option v-for="g in groups" :value="g.id">{{ g.title }}</option>
    </select>
    <br>

    <v-btn rounded="xl" size="x-large" icon="$vuetify"></v-btn>
  <table class="table table-bordered">
  <thead>
    <tr>
      <th scope="col">#</th>
      <th scope="col">First</th>
      <th scope="col">Last</th>
      <th v-for="l in lessons">
        {{l.id}} {{ l.date }} / {{ l.para }}
      </th>
    </tr>
  </thead>
  <tbody>
    <tr v-for="s in students">
      <th scope="row">{{ s.id }}</th>
      <td>{{ s.first_name }}</td>
      <td>{{s.last_name}}</td>
      <!-- @click="toggleMark(l.id, s.id)" -->
      <td style="padding: 1px; position: relative;" v-for="l in lessons" >
        <MarkupTableCell :checked="_.get(marksByStudentLesson, [s.id, l.id])" 
          :lesson-id="l.id"
          :student-id="s.id"
        />
      </td>
    </tr>
  </tbody>
  
</table>
</template>

<style></style>