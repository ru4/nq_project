<template>
<TopBar/>

    <div>
    <h1>Hi {{ username }}</h1>
    <p>{{ secretMessage }}</p>
    <input type="button" value="Logout" @click="logout" />
  </div>

    <div class="clients_container">
        <div class="clients_content">
            <h1>clientsd</h1>
            <h1>{{ msg }}</h1>
            <ul class="clients_list">
                <li v-for="client in clients" :key="client.id">
                    <h2>{{ client.name }}</h2>
                    <p>{{ client.passport_no }}</p>
                    <button @click="toggleclient(client)">
                        {{ client.completed ? 'Undo' : 'Complete' }}
                    </button>
                    <button @click="deleteclient(client)">Delete</button>
                </li>
            </ul>
        </div>
    </div>
</template>


<script>
import TopBar from './components/TopBar.vue'

    export default {
          components: {
    TopBar
  },
        data() {
            return {
                // tasks
                clients: [''],
                secretMessage: '',
                username: ''
            }
        },
         props: {
            msg: String
        },
        methods: {
            logout() {
                this.$store.dispatch('logout');
                this.$router.push('/login/');
                },

            async getData() {
                try {
                  
                    // fetch tasks
                    const response = await this.axios.get('/api/client/');
                    // set the data returned as tasks
                    this.clients = response.data; 
                } catch (error) {
                    // log the error
                    console.log(error);
                }
            },
        },
        async created() {
 
            this.username = this.$store.getters.getUser;
            this.getData();
        },

        };
    
</script>