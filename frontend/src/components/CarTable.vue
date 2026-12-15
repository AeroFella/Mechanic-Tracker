<script setup>
import { ref, onMounted } from 'vue'
import DataTable from 'primevue/datatable'
import Column from 'primevue/column'
import Tag from 'primevue/tag'
import Checkbox from 'primevue/checkbox'
import Button from 'primevue/button'
import InputText from 'primevue/inputtext'
import Select from 'primevue/select'
import Dialog from 'primevue/dialog'
import InputNumber from 'primevue/inputnumber'
import Textarea from 'primevue/textarea'

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const cars = ref([])
const expandedRows = ref({})
const tasks = ref({})
const newTask = ref({})
const priorities = ['low', 'medium', 'high']
const emptyTask = () => ({ title: '', description: '', priority: 'medium', price: null, hours: null })

async function loadCars() {
  const res = await fetch(`${API}/cars/`)
  cars.value = await res.json()
}
onMounted(loadCars)

//Load tasks upon expand
async function loadTasks(event) {
  const id = event.data.id
  newTask.value[id] = emptyTask()
  const res = await fetch(`${API}/cars/${id}/tasks`)
  tasks.value[id] = await res.json()
}

//Creating task
async function addTask(carId) {
  const t = newTask.value[carId]
  if (!t.title.trim()) return
  const res = await fetch(`${API}/cars/${carId}/tasks`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(t),
  })
  if (res.ok) {
    tasks.value[carId].push(await res.json())
    newTask.value[carId] = emptyTask
  }
}

//Dropdown
async function toggleTask(task) {
  const res = await fetch(`${API}/tasks/${task.id}/toggle`, { method: 'PATCH' })
  task.completed = (await res.json()).completed
}

async function deleteTask(carId, taskId) {
  await fetch(`${API}/tasks/${taskId}`, { method: 'DELETE' })
  tasks.value[carId] = tasks.value[carId].filter((t) => t.id !== taskId)
}

//Delete cars
async function deleteCar(car) {
  if (!confirm(`Delete ${car.registration_number} and all its jobs?`)) return
  await fetch(`${API}/cars/${car.id}`, { method: 'DELETE' })
  cars.value = cars.value.filter((c) => c.id !== car.id)
}

const editing = ref(null)

function startEdit(car) {
  editing.value = { ...car }
}

//Save car details edit
async function saveEdit() {
  const { id, ...body } = editing.value
  const res = await fetch(`${API}/cars/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (res.ok) {
    const updated = await res.json()
    const i = cars.value.findIndex((c) => c.id === id)
    cars.value[i] = updated
    editing.value = null
  }
}

const prioritySeverity = (p) =>
  ({ high: 'danger', medium: 'warn', low: 'success' }[p] ?? 'secondary')
</script>

<template>
  <DataTable v-model:expandedRows="expandedRows" :value="cars" dataKey="id" @row-expand="loadTasks">
    <template #empty>Add a car from the sidebar</template>
    <Column expander style="width: 3rem" />
    <Column field="manufacturer" header="Manufacturer" />
    <Column field="model" header="Model" />
    <Column field="registration_number" header="Reg" />
    <Column field="year" header="Year" />
    <Column field="displacement" header="Displacement (L)" />
    <Column field="mileage" header="Mileage (km)" />
    <Column field="fuel" header="Fuel" />
    <Column style="width: 7rem">
    <template #body="{ data }">
        <div style="display: flex; gap: 0.25rem; justify-content: center">
        <Button icon="pi pi-pencil" severity="secondary" text rounded @click="startEdit(data)" />
        <Button icon="pi pi-trash" severity="danger" text rounded @click="deleteCar(data)" />
        </div>
    </template>
    </Column>

    <template #expansion="{ data }">
      <div style="padding: 1rem; text-align:left">
        <h4 style="margin-top: 0">Jobs for {{ data.manufacturer }} {{ data.model }} {{ data.year }}</h4>

        <!--Add Tasks-->>
        <div v-if="newTask[data.id]" style="display: flex; flex-direction: column; gap: 0.75rem; margin-bottom: 1.5rem">
          <div style="display: flex; gap: 0.5rem; align-items: flex-end">
            <div style="display: flex; flex-direction: column; gap: 0.25rem; flex: 1">
              <label>Task</label>
              <InputText v-model="newTask[data.id].title" placeholder="e.g. Replace brake pads" @keyup.enter="addTask(data.id)" />
            </div>
            <div style="display: flex; flex-direction: column; gap: 0.25rem; width: 9rem">
              <label>Priority</label>
              <Select v-model="newTask[data.id].priority" :options="priorities" fluid />
            </div>
            <div style="display: flex; flex-direction: column; gap: 0.25rem; width: 9rem">
              <label>Price</label>
              <InputNumber v-model="newTask[data.id].price" mode="currency" currency="EUR" locale="en-IE" placeholder="€0.00" fluid />
            </div>
            <div style="display: flex; flex-direction: column; gap: 0.25rem; width: 7rem">
              <label>Hours</label>
              <InputNumber v-model="newTask[data.id].hours" :minFractionDigits="0" :maxFractionDigits="1" placeholder="0" fluid />
            </div>
          </div>

          <div style="display: flex; flex-direction: column; gap: 0.25rem">
            <label>Description</label>
            <Textarea v-model="newTask[data.id].description" rows="2" autoResize placeholder="Add notes (parts required?)" />
          </div>

          <div>
            <Button label="Add" icon="pi pi-plus" @click="addTask(data.id)" />
          </div>
        </div>

        <p v-if="!tasks[data.id]?.length">No jobs yet.</p>

        <!--Task List-->>
        <div v-for="task in tasks[data.id]" :key="task.id" style="display: flex; align-items: flex-start; gap: 0.75rem; padding: 0.5rem 0">
          <Checkbox :modelValue="task.completed" binary @update:modelValue="toggleTask(task)" />
          <div style="flex: 1">
            <div :style="{ fontWeight: 500, textDecoration: task.completed ? 'line-through' : 'none' }">
              {{ task.title }}
            </div>
            <div v-if="task.description" style="font-size: 0.85rem; opacity: 0.7">
              {{ task.description }}
            </div>
          </div>
          <span v-if="task.price != null">€{{ task.price.toFixed(2) }}</span>
          <span v-if="task.hours !=null">{{ task.hours }}h</span>
          <Tag :value="task.priority" :severity="prioritySeverity(task.priority)" />
          <Button icon="pi pi-times" severity="secondary" text rounded @click="deleteTask(data.id, task.id)" />
        </div>
      </div>
    </template>
  </DataTable>

    <Dialog :visible="editing !== null" @update:visible="(v) => { if (!v) editing = null }" header="Edit car" modal style="width: 28rem">
        <div v-if="editing" style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.75rem">
          <InputText v-model="editing.manufacturer" placeholder="Manufacturer" />
          <InputText v-model="editing.model" placeholder="Model" />
          <InputText v-model="editing.registration_number" placeholder="Registration" />
          <InputNumber v-model="editing.year" placeholder="Year" :useGrouping="false" />
          <InputNumber v-model="editing.displacement" placeholder="Engine size (L)" :minFractionDigits="1" :maxFractionDigits="1" />
          <Select v-model="editing.fuel" :options="['Petrol', 'Diesel', 'Hybrid', 'Electric']" placeholder="Fuel" />
          <InputNumber v-model="editing.mileage" placeholder="Mileage" />
        </div>
        <template #footer>
          <Button label="Cancel" severity="secondary" text @click="editing = null" />
          <Button label="Save" icon="pi pi-check" @click="saveEdit" />
        </template>
    </Dialog>

</template>