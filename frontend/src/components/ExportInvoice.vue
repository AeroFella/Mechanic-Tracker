<script>
const API = import.meta.env.VITE_API_URL || 'http://localhost:8000'

</script>

<script setup>
import { ref, onMounted } from 'vue'
import Select from 'primevue/select'
import InputNumber from 'primevue/inputnumber'
import Button from 'primevue/button'
import Message from 'primevue/message'

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const cars = ref([])
const carId = ref(null)
const hourlyRate = ref(null)
const vat = ref(null)
const error = ref('')
const loading = ref(false)

//load cars for the dropdown
onMounted(async () => {
    const res = await fetch(`${API}/cars/`)
    cars.value = await res.json()
})

async function exportPdf() {
    error.value = ''
    if (!carId.value || hourlyRate.value == null || vat.value == null) {
    error.value = 'Choose a car and enter the hourly rate and VAT.'
    return
}

loading.value = true
const res = await fetch(`${API}/cars/${carId.value}/export`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ hourly_rate: hourlyRate.value, vat: vat.value }),
})
loading.value = false

if (!res.ok) {
    error.value = res.status === 422
    ? 'Hourly rate must be between 0 and 1000, and VAT between 0 and 100%.' : 'Could not create the invoice.'
    return
}
//turn the PDF response into a file and download it
const blob = await res.blob()
const url = URL.createObjectURL(blob)
const car = cars.value.find((c) => c.id === carId.value)
const link = document.createElement('a')
link.href = url
link.download = `invoice_${car.registration_number}.pdf`
link.click()
URL.revokeObjectURL(url)
}
</script>

<template>
    <div style="display: flex; flex-direction: column; gap: 1rem; max-width: 420px">
        <Message v-if="error" severity="error">{{ error }}</Message>

        <div style="display: flex; flex-direction: column; gap: 0.25rem">
            <label>Car</label>
            <Select v-model="carId" :options="cars" optionValue="id" placeholder="Choose a car"
            :optionLabel="(c) => `${c.manufacturer} ${c.model} (${c.registration_number})`" />
        </div>

        <div style="display: flex; flex-direction: column; gap: 0.25rem">
            <label>Hourly rate (€)</label>
            <InputNumber v-model="hourlyRate" mode="currency" currency="EUR" locale="en-IE" placeholder="€0.00" />
        </div>

        <div style="display: flex; flex-direction: column; gap: 0.25rem">
            <label>VAT (%)</label>
            <InputNumber v-model="vat" suffix="%" :maxFractionDigits="1" placeholder="0%" />
        </div>

        <Button label="Download invoice" icon="pi pi-file-pdf" :loading="loading" @click="exportPdf" />
    </div>
</template>