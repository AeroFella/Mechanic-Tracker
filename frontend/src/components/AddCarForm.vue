<script setup>

import { ref } from 'vue'
import InputText from 'primevue/inputtext'
import InputNumber from 'primevue/inputnumber'
import Select from 'primevue/select'
import Button from 'primevue/button'
import Message from 'primevue/message'

const emit = defineEmits(['saved'])
const API = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const fuels = ['Petrol', 'Diesel', 'Hybrid', 'Electric']
const error = ref('')

const empty = () => ({
  manufacturer: '', model: '', registration_number: '',
  year: null, displacement: null, fuel: null, mileage: null,
})
const car = ref(empty())

async function save() {
  error.value = ''
  const res = await fetch(`${API}/cars/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(car.value),
  })
  if (res.ok) {
    car.value = empty()
    emit('saved')
  } else {
    const body = await res.json()
    error.value = typeof body.detail === 'string' ? body.detail : 'Please check the required fields.'
  }
}
</script>

<template>

  <div style="display: flex; flex-direction: column; gap: 0.75rem; max-width: 420px">
    <Message v-if="error" severity="error">{{ error }}</Message>
    <InputText v-model="car.manufacturer" placeholder="Manufacturer *" />
    <InputText v-model="car.model" placeholder="Model *" />
    <InputText v-model="car.registration_number" placeholder="Registration *" />
    <InputNumber v-model="car.year" placeholder="Year" :useGrouping="false" />
    <InputNumber v-model="car.displacement" placeholder="Engine Displacement (L)" :minFractionDigits="1" :maxFractionDigits="1" />
    <Select v-model="car.fuel" :options="fuels" placeholder="Fuel" />
    <InputNumber v-model="car.mileage" placeholder="Mileage (km)" />
    <Button label="Save car" icon="pi pi-check" @click="save" />
  </div>

</template>