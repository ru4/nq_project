<template>

    <div><div>{{ $t('hello') }}</div> <div>{{ username }}</div></div>
    <button v-if="isLoggedIn" @click="logout">{{$t('logout')}}</button>
    <button v-else @click="$router.push('/login/')">{{$t('login')}}</button>

</template>


<script>
    export default {
        
        data() {
            return {
                msg:'',
                username: '',
                isLoggedIn:''
            }
        },
      
        methods: {
            logout() {

                this.$store.dispatch('logout');
                this.$router.push('/login/');
             
                },
        },
       

        created() {
            this.username = this.$store.getters.getUser;
            this.isLoggedIn = this.$store.getters.isLoggedIn;
        },

        };
    
</script>