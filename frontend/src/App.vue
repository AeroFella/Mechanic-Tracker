<script setup>
import { ref } from 'vue'
import SidebarLayout from 'primevue/sidebarlayout'
import Sidebar from 'primevue/sidebar'
import SidebarSpacer from 'primevue/sidebarspacer'
import SidebarAside from 'primevue/sidebaraside'
import SidebarPanel from 'primevue/sidebarpanel'
import SidebarHeader from 'primevue/sidebarheader'
import SidebarContent from 'primevue/sidebarcontent'
import SidebarGroup from 'primevue/sidebargroup'
import SidebarGroupLabel from 'primevue/sidebargrouplabel'
import SidebarGroupContent from 'primevue/sidebargroupcontent'
import SidebarMenu from 'primevue/sidebarmenu'
import SidebarMenuItem from 'primevue/sidebarmenuitem'
import SidebarMenuButton from 'primevue/sidebarmenubutton'
import SidebarMain from 'primevue/sidebarmain'
import SidebarTrigger from 'primevue/sidebartrigger'

import Car from '@primeicons/vue/car'
import List from '@primeicons/vue/list'
import Plus from '@primeicons/vue/plus'
import SidebarIcon from '@primeicons/vue/sidebar'

import CarTable from './components/CarTable.vue'
import AddCarForm from './components/AddCarForm.vue'
import ExportInvoice from './components/ExportInvoice.vue'

const view = ref('read')
const open = ref(true)
</script>

<template>

  <SidebarLayout style="min-height: 100vh">
    <Sidebar id="nav" collapsible="icon" v-model:open="open" width="14rem">
      <SidebarSpacer />
      <SidebarAside>
        <SidebarPanel>
          <SidebarHeader>
            <SidebarMenu>
              <SidebarMenuItem>
                <SidebarMenuButton>
                  <Car />
                  <span style="font-weight: 600">Maintenance Tracker</span>
                </SidebarMenuButton>
              </SidebarMenuItem>
            </SidebarMenu>
          </SidebarHeader>

          <SidebarContent>
            <SidebarGroup>
              <SidebarGroupLabel>Menu</SidebarGroupLabel>
              <SidebarGroupContent>
                <SidebarMenu>
                  <SidebarMenuItem>
                    <SidebarMenuButton :isActive="view === 'read'" @click="view = 'read'">
                      <List />
                      <span>View Cars</span>
                    </SidebarMenuButton>
                  </SidebarMenuItem>
                  <SidebarMenuItem>
                    <SidebarMenuButton :isActive="view === 'create'" @click="view = 'create'">
                      <Plus />
                      <span>Add Car</span>
                    </SidebarMenuButton>
                  </SidebarMenuItem>
                  <SidebarMenuItem>
                    <SidebarMenuButton :isActive="view === 'export'" @click="view = 'export'">
                      <i class="pi pi-file-pdf" />
                      <span>Export Invoice</span>
                    </SidebarMenuButton>
                  </SidebarMenuItem>
                </SidebarMenu>
              </SidebarGroupContent>
            </SidebarGroup>
          </SidebarContent>
        </SidebarPanel>
      </SidebarAside>
    </Sidebar>

    <SidebarMain>
      <header style="display: flex; align-items: center; gap: 0.5rem; height: 3rem; padding: 0 1rem; border-bottom: 1px solid #e5e7eb">
        <SidebarTrigger severity="secondary" target="nav" :text="true" size="small">
          <SidebarIcon />
        </SidebarTrigger>
        <span style="font-weight: 500">{{ { read: 'Cars', create: 'Add Car', export: 'Export Invoice' }[view] }}</span>
      </header>

      <div style="padding: 1.5rem">
        <CarTable v-if="view === 'read'" />
        <AddCarForm v-else-if="view === 'create'" @saved="view = 'read'" />
        <ExportInvoice v-else-if="view === 'export'" />
      </div>
    </SidebarMain>
  </SidebarLayout>

</template>