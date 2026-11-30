<script setup>
import {computed} from 'vue'
import { Notyf } from 'notyf';
// import { toast } from 'vue3-toastify';
import useMarksStore from '@/stores/marksStore';

const notyf = new Notyf();

const props = defineProps({
    checked: {
        default: 0,
        required: true
    },
    lessonId: {
        required: true,
    },
    studentId: {
        required: true,
    }
})

const emit = defineEmits(['check', 'uncheck'])

const klass = computed(() => {
    return {
        'active': props.checked
    }
})

const marksStore = useMarksStore();

function onCellClick() {
    marksStore.toggleMark(props.lessonId, props.studentId);
    notyf.success({
        duration: 1000,
        message: 'Успешно отметил', 
        position: {
            x: 'right',
            y: 'top',
        },
    });
    // toast("Успешно отметил", {
    //     autoClose: 1000,
    // });
}

</script>

<template>
    <div :class="klass" class="mark-cell" @click="onCellClick">
        <span v-if="checked">+ {{ checked }}</span>
    </div>
</template>

<style scoped lang="scss">
.mark-cell {
    cursor: pointer;
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    top: 0;

    display: flex;
    align-items: center;
    justify-content: center;

    transition: all .3s;

    &.active {
        background-color: rgb(208, 235, 155);
    }

    &:hover {
        box-shadow: 0 0 0 4px blue;
        z-index: 1000;
    }
}
</style>