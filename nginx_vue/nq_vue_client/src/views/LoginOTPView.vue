<template>
    <div class="page page-center">
      <div class="container-tight py-4">
        <div class="text-center mb-4">
          <img src="@/assets/logo.png" height="80" alt="" class="navbar-brand-autodark">
        </div>
        <form class="card card-md"  v-on:submit.prevent autocomplete="off">

          <div class="card-body">
            <h2 class="card-title text-center mb-4">الدخول إلى النظام</h2>
            <div v-if="form_errors" class="invalid-feedback">{{ form_errors.non_field_errors }}</div>
            <div v-if="!user" class="mb-3">
              <label class="form-label">اسم المستخدم</label>
              <input type="text" class="form-control mb-2" :class="form_errors.username ? 'is-invalid' : ''"
                placeholder="أدخل اسم المستخدم" v-model="username" />
              <div v-if="form_errors" class="invalid-feedback">{{ form_errors.username?.[0] }}</div>
  
            </div>
            <div v-if="!user" class="mb-2">
              <label class="form-label">كلمة المرور</label>
              <input type="password" class="form-control mb-2"  :class="form_errors.password ? 'is-invalid' : ''" 
              placeholder="أدخل كلمة المرور" autocomplete="off" v-model="password" />
              <div v-if="form_errors" class="invalid-feedback">{{ form_errors.password?.[0] }}</div>
            </div>

            <div v-if="user && !is_add_device" class="mb-3">
              <label class="form-label">رمز OTP </label>
              <input type="text" class="form-control mb-2" :class="form_errors.otp ? 'is-invalid' : ''"
                v-model="otp" />
              <div v-if="form_errors" class="invalid-feedback">{{ form_errors.otp?.[0] }}</div>
  
            </div>
            
            <div v-if="qr" class="mb-3">
              <img :src="qr" alt="otp qr" />
            </div>

            <div class="form-footer">
              <button v-if="!user" type="submit" @click="login" class="is-invalid btn btn-primary w-100">دخول</button>
              <button v-if="user && !is_add_device" type="submit" @click="device_confirm" class="btn btn-primary w-100">دخول</button>
              <button v-if="is_add_device" type="submit" @click="add_device" class="btn btn-primary w-100">اضف جهاز+</button>
              <div v-if="form_errors" class=" invalid-feedback">{{ form_errors.non_field_errors }}</div>



            </div>
          </div>
        </form>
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
        otp:'',
        form_errors:[],
        token: '',
        user:'',
        role:'',

        is_add_device:false,
        qr:'',
      };
    },
    methods: {
      async login() {
          this.$store.dispatch('logout');

          const credentials = {
            username: this.username,
            password: this.password
          };
          const response = await AuthService.login(credentials, this.axios);
           if (this.$store.getters.getHttpError) 
              {
                let error_obj = this.$store.getters.getHttpError
                if(error_obj.response.data) this.form_errors = error_obj.response.data;
              
              }
          else
          {
          this.token = response?.data?.token;
          this.user = response?.data?.user;
          this.role = response?.data?.role;

          this.is_add_device = response?.data?.is_add_device;
            
          }
      },
      async device_confirm() {
        
        const credentials = {
          token: this.token,
          otp: this.otp,

        };
        await AuthService.device_confirm(credentials, this.axios);
         if (this.$store.getters.getHttpError) 
            {
              let error_obj = this.$store.getters.getHttpError
              if(error_obj.response.data) this.form_errors = error_obj.response.data;
            
            }
        else
        {
          const token = this.token;
          const user = this.user;
          const role = this.role;
          this.$store.dispatch('login', { token , user, role});
          this.$router.push('/');
          
        }
    },
    async add_device() {
        
        const credentials = {
          token: this.token,

        };
        const response = await AuthService.add_device(credentials, this.axios);
         if (this.$store.getters.getHttpError) 
            {
              let error_obj = this.$store.getters.getHttpError
              if(error_obj.response.data) this.form_errors = error_obj.response.data;
            
            }
        else
        {
          this.qr = "https://chart.googleapis.com/chart?chs=200x200&cht=qr&chl="+response;
          this.is_add_device=false;
          
        }
    }
    }
  };
  </script>