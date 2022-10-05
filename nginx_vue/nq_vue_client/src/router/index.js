import { createRouter, createWebHistory } from 'vue-router';
import HomeView from '@/views/HomeView.vue';
import ClientView from '@/views/client/ClientView.vue';
import ClientAddView from '@/views/client/ClientAddView.vue';
import ClientDetailView from '@/views/client/ClientDetailView.vue';
import DoctorView from '@/views/doctor/DoctorView.vue';
import DoctorAddView from '@/views/doctor/DoctorAddView.vue';
import ReportView from '@/views/report/ReportView.vue';
import ReportIssueView from '@/views/report/ReportIssueView.vue';
import ReportIssueAuthView from '@/views/report/ReportIssueAuthView.vue';
import ReportAddView from '@/views/report/ReportAddView.vue';
import LogsView from '@/views/admin/LogsView.vue';
import ModerationsView from '@/views/admin/ModerationsView.vue';
import UserAddView from '@/views/admin/UserAddView.vue';
import UserView from '@/views/admin/UserView.vue';
import LoginOTPView from '@/views/LoginOTPView.vue';
import PageNotFound from '@/views/PageNotFound.vue';
import store from '@/store';

const routes = [
  {
    path: '/admin/users/:id/',
    name: 'edit_user',
    component: UserAddView,
    meta: {
      requiresAuth: true,
    }
  },  
  {
    path: '/admin/users/add/',
    name: 'add_user',
    component: UserAddView,
    meta: {
      requiresAuth: true,
    }
  },  

  {
    path: '/admin/users/',
    name: 'users',
    component: UserView,
    meta: {
      requiresAuth: true,
    }
  },
  {
    path: '/admin/logs/',
    name: 'logs',
    component: LogsView,
    meta: {
      requiresAuth: true,
    }
  },
  {
    path: '/admin/moderations/',
    name: 'moderations',
    component: ModerationsView,
    meta: {
      requiresAuth: true,
    }
  },
  {
    path: '/reports/:uid/',
    name: 'report_issue_issue_uid',
    component: ReportIssueAuthView,
   
  },  
  {
    path: '/reports/',
    name: 'report_issue_issue',
    component: ReportIssueAuthView,
   
  },  
  
  {
    path: '/login/',
    name: 'login',
    component: LoginOTPView
  },
  {
    path: '/',
    name: 'home',
    component: HomeView,
    meta: {
      requiresAuth: true,
    }
  },

  {
    path: '/client/',
    name: 'client',
    component: ClientView,
    meta: {
      requiresAuth: true,
    }
  },
  {
    path: '/client/add/',
    name: 'add_client',
    component: ClientAddView,
    meta: {
      requiresAuth: true,
    }
  },
  {
    path: '/client/detail/:id/',
    name: 'detail_client',
    component: ClientDetailView,
    meta: {
      requiresAuth: true,
    }
  },

  {
    path: '/client/:id/',
    name: 'edit_client',
    component: ClientAddView,
    meta: {
      requiresAuth: true,
    }
  },
  {
    path: '/report/add/',
    name: 'add_report',
    component: ReportAddView,
    meta: {
      requiresAuth: true,
    }
  }, 
  {
    path: '/report/issue/:issue_uid/:pin/',
    name: 'report_issue_with_pin',
    component: ReportIssueView,

  },    
  {
    path: '/report/client/:client_id/add/',
    name: 'add_report_for_client',
    component: ReportAddView,
    meta: {
      requiresAuth: true,
    }
  },    
  {
  path: '/report/',
  name: 'report',
  component: ReportView,
  meta: {
    requiresAuth: true,
  }
},
  {
    path: '/report/:id/',
    name: 'edit_report',
    component: ReportAddView,
    meta: {
      requiresAuth: true,
    }
  },

  {
    path: '/doctor/:id/',
    name: 'edit_doctor',
    component: DoctorAddView,
    meta: {
      requiresAuth: true,
    }
  },
  {
    path: '/doctor/',
    name: 'doctor',
    component: DoctorView,
    meta: {
      requiresAuth: true,
    }
  },
  {
    path: '/doctor/add/',
    name: 'add_doctor',
    component: DoctorAddView,
    meta: {
      requiresAuth: true,
    }
  },
  { path: '/:pathMatch(.*)*', component: PageNotFound },
]

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes
})



router.beforeEach((to, from, next) => {
  if (to.matched.some((record) => record.meta.requiresAuth) && !store.getters.isLoggedIn) next({ name: 'login' })
  else next()
})

export default router