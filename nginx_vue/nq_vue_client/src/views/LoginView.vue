<template>
  <div class="page page-center">
    <div class="container-tight py-4">
      <div class="text-center mb-4">
        <img src="@/assets/logo.png" height="80" alt="" class="navbar-brand-autodark">
      </div>
      <form class="card card-md"  v-on:submit.prevent="login" autocomplete="off">
        <div class="card-body">
          <h2 class="card-title text-center mb-4">الدخول إلى النظام</h2>
          <div v-if="form_errors" class="invalid-feedback">{{ form_errors.non_field_errors }}</div>
          <div class="mb-3">
            <label class="form-label">اسم المستخدم</label>
            <input type="text" class="form-control mb-2" :class="form_errors.username ? 'is-invalid' : ''"
              placeholder="أدخل اسم المستخدم" v-model="username" />
            <div v-if="form_errors" class="invalid-feedback">{{ form_errors.username?.[0] }}</div>

          </div>
          <div class="mb-2">
            <label class="form-label">كلمة المرور</label>
            <input type="password" class="form-control mb-2"  :class="form_errors.password ? 'is-invalid' : ''" 
            placeholder="أدخل كلمة المرور" autocomplete="off" v-model="password" />
            <div v-if="form_errors" class="invalid-feedback">{{ form_errors.password?.[0] }}</div>
          </div>
          <div class="form-footer">
            <button type="submit" class="btn btn-primary w-100">دخول</button>
          </div>
        </div>
      </form>
      <p v-if="msg">{{ msg }}</p>
    </div>
  </div>
</template>
<script>
import AuthService from '@/services/AuthService.js';
export default {
  data() {
    return {
      username: '',
      password: '',
      msg: '',
      form_errors:[]
    };
  },
  methods: {
    async login() {
      
        const credentials = {
          username: this.username,
          password: this.password
        };
        const response = await AuthService.login(credentials, this.axios);
         if (this.$store.getters.getHttpError) 
            {
              let error_obj = this.$store.getters.getHttpError
              this.msg  = error_obj.message;
              if(error_obj.response.data) this.form_errors = error_obj.response.data;
            
            }
        else
        {
        const token = response?.data?.token;
        const user = response?.data?.user;

        this.$store.dispatch('login', { token , user});
        this.$router.push('/');
        }
    }
  }
};
</script>