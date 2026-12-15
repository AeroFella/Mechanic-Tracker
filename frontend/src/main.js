import { createApp } from 'vue'
import PrimeVue from 'primevue/config'
import Aura from '@primeuix/themes/aura'
import 'primeicons/primeicons.css'
import App from './App.vue'
import './style.css'

const app = createApp(App)
app.use(PrimeVue, {
    theme: { preset: Aura },
    license: import.meta.env.VITE_PRIMEUI_LICENSE
})
app.mount('#app')