import { createRouter, createWebHistory } from 'vue-router';
import HomeView from '@/views/HomeView.vue';
import ClientView from '@/views/client/ClientView.vue';
import ClientAddView from '@/views/client/ClientAddView.vue';
import ClientDetailView from '@/views/client/ClientDetailView.vue';

import ClientExaminationLabelView from '@/views/client/ClientExaminationLabelView.vue';


import ClientHeightView from '@/views/sample/ClientHeightView.vue';


import DoctorView from '@/views/doctor/DoctorView.vue';
import DoctorAddView from '@/views/doctor/DoctorAddView.vue';

import SampleView from '@/views/sample/SampleView.vue';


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
      title: 'مستشفى صابر | تعديل مستخدم',
    }
  },  
  {
    path: '/admin/users/add/',
    name: 'add_user',
    component: UserAddView,
    meta: {
      requiresAuth: true,
      title: 'مستشفى صابر | اضافة مستخدم',

    }
  },  

  {
    path: '/admin/users/',
    name: 'users',
    component: UserView,
    meta: {
      requiresAuth: true,
      title: 'مستشفى صابر | المستخدمين ',

    }
  },
  {
    path: '/admin/logs/',
    name: 'logs',
    component: LogsView,
    meta: {
      requiresAuth: true,
      title: 'مستشفى صابر |  السجلات',

    }
  },
  {
    path: '/admin/moderations/',
    name: 'moderations',
    component: ModerationsView,
    meta: {
      requiresAuth: true,
      title: 'مستشفى صابر | عمليات التعديل ',

    }
  },
  {
    path: '/reports/:uid/',
    name: 'report_issue_issue_uid',
    component: ReportIssueAuthView,
    meta: {
      title: 'مستشفى صابر | تقرير ',

    }
  },  
  {
    path: '/reports/',
    name: 'report_issue_issue',
    component: ReportIssueAuthView,
   meta: {
      title: 'مستشفى صابر | التقاير ',

    }
  },  
  
  {
    path: '/login/',
    name: 'login',
    component: LoginOTPView,
    meta: {
      title: 'مستشفى صابر | تجسل الدخول ',

    }
  },
  {
    path: '/',
    name: 'home',
    component: HomeView,
    meta: {
      requiresAuth: true,
      title: 'مستشفى صابر | الشهادات الصحية ',

    }
  },

  {
    path: '/client/',
    name: 'client',
    component: ClientView,
    meta: {
      requiresAuth: true,
      title: 'مستشفى صابر | العملاء ',

    }
  },
  {
    path: '/client/add/',
    name: 'add_client',
    component: ClientAddView,
    meta: {
      requiresAuth: true,
      title: 'مستشفى صابر | اضافة عميل ',

    }
  },
  {
    path: '/client/detail/:id/',
    name: 'detail_client',
    component: ClientDetailView,
    meta: {
      requiresAuth: true,
      title: 'مستشفى صابر | بيانات العميل ',

    }
  },
  {
    path: '/client/:id/',
    name: 'edit_client',
    component: ClientAddView,
    meta: {
      requiresAuth: true,
      title: 'مستشفى صابر | تعديل عميل ',

    }
  },
  {
    path: '/client/height/:id/',
    name: 'height_client',
    component: ClientHeightView,
    meta: {
      requiresAuth: true,
      title: 'مستشفى صابر | اضافة طول عميل ',

    }
  },
  {
    path: '/client/height/:id/:blood_test_uid',
    name: 'edit_height_client',
    component: ClientHeightView,
    meta: {
      requiresAuth: true,
      title: 'مستشفى صابر | تعديل طول العميل',
    }
  },  

  {
    path: '/client/detail/:height_blood_sample_uid/examination-label/',
    name: 'examination_label',
    component: ClientExaminationLabelView,
    meta: {
      requiresAuth: true,
      title: 'مستشفى صابر | ملصق الفحص ',

    }
  },

  {
    path: '/report/add/',
    name: 'add_report',
    component: ReportAddView,
    meta: {
      requiresAuth: true,
      title: 'مستشفى صابر | اضافة فحص ',

    }
  }, 
  {
    path: '/report/issue/:issue_uid/:pin/',
    name: 'report_issue_with_pin',
    component: ReportIssueView,
    meta: {
      title: 'مستشفى صابر | تقرير ',

    }

  },    
  {
    path: '/report/client/:height_blood_sample_uid/add/',
    name: 'add_report_for_blood_sample',
    component: ReportAddView,
    meta: {
      requiresAuth: true,
      title: 'مستشفى صابر | اضافة فحص ',

    }
  },    
  {
  path: '/report/',
  name: 'report',
  component: ReportView,
  meta: {
    requiresAuth: true,
    title: 'مستشفى صابر | الفحوصات ',

  }
},
  {
    path: '/report/:id/',
    name: 'edit_report',
    component: ReportAddView,
    meta: {
      requiresAuth: true,
      title: 'مستشفى صابر | تعديل الفحص ',

    }
  },

  {
    path: '/sample/',
    name: 'sample',
    component: SampleView,
    meta: {
      requiresAuth: true,
      title: 'مستشفى صابر | الفحوصات ',
  
    }
  },
  

  {
    path: '/doctor/:id/',
    name: 'edit_doctor',
    component: DoctorAddView,
    meta: {
      requiresAuth: true,
      title: 'مستشفى صابر | تعديل طبيب ',

    }
  },
  {
    path: '/doctor/',
    name: 'doctor',
    component: DoctorView,
    meta: {
      requiresAuth: true,
      title: 'مستشفى صابر | الاطباء ',

    }
  },
  {
    path: '/doctor/add/',
    name: 'add_doctor',
    component: DoctorAddView,
    meta: {
      requiresAuth: true,
      title: 'مستشفى صابر | اضافة طبيب ',

    }
  },
  { path: '/:pathMatch(.*)*', 
  component: PageNotFound,
  meta: {
    requiresAuth: true,
    title: 'مستشفى صابر | صفحة غير موجودة 404',

  }
 },
]

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes
})





// ... 

// This callback runs before every route change, including on page load.
router.beforeEach((to, from, next) => {
    // check if token exists
    if (!store.state.token) {
      next('/login')
    }
  
    // check if user role exists
    if (!store.state.user.role) {
      next('/login') 
    }
  
   
  if (to.matched.some((record) => record.meta.requiresAuth) && !store.getters.isLoggedIn) next({ name: 'login' })
  // This goes through the matched routes from last to first, finding the closest route with a title.
  // e.g., if we have `/some/deep/nested/route` and `/some`, `/deep`, and `/nested` have titles,
  // `/nested`'s will be chosen.
  const nearestWithTitle = to.matched.slice().reverse().find(r => r.meta && r.meta.title);

  // Find the nearest route element with meta tags.
  const nearestWithMeta = to.matched.slice().reverse().find(r => r.meta && r.meta.metaTags);

  const previousNearestWithMeta = from.matched.slice().reverse().find(r => r.meta && r.meta.metaTags);

  // If a route with a title was found, set the document (page) title to that value.
  if(nearestWithTitle) {
    document.title = nearestWithTitle.meta.title;
  } else if(previousNearestWithMeta) {
    document.title = previousNearestWithMeta.meta.title;
  }

  // Remove any stale meta tags from the document using the key attribute we set below.
  Array.from(document.querySelectorAll('[data-vue-router-controlled]')).map(el => el.parentNode.removeChild(el));

  // Skip rendering meta tags if there are none.
  if(!nearestWithMeta) return next();

  // Turn the meta tag definitions into actual elements in the head.
  nearestWithMeta.meta.metaTags.map(tagDef => {
    const tag = document.createElement('meta');

    Object.keys(tagDef).forEach(key => {
      tag.setAttribute(key, tagDef[key]);
    });

    // We use this to track which meta tags we create so we don't interfere with other ones.
    tag.setAttribute('data-vue-router-controlled', '');

    return tag;
  })
  // Add the meta tags to the document head.
  .forEach(tag => document.head.appendChild(tag));

  next();
});

// ...
export default router