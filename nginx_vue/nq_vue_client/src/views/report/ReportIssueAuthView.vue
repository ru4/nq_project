<template>

    <div class="page page-center">
        <div class="container-tight py-4">
            <div class="text-center mb-4"><img src="@/assets/logo.png" height="80" alt="" class="navbar-brand-autodark">
            </div>
            <form v-on:submit.prevent="submitForm" class="card card-md" autocomplete="off">
                <div class="card-body">
                    <h2 class="card-title text-center mb-4">معاينة تقرير طبي</h2>
                    <div class="mb-3"><label class="form-label">ID</label>
                        <input :class="form_errors.detail ? 'is-invalid' : ''" v-model="form.issue_uid" type="number"
                            class="form-control mb-2" placeholder="أدخل معرّف التقرير المكون من 14 أرقام">
                    </div>
                    <div class="mb-2"><label class="form-label">PIN</label>
                        <input type="number" :class="form_errors.detail ? 'is-invalid' : ''" v-model="form.pin" 
                            class="form-control mb-2" placeholder="أدخل رمز الأمان المكون من 5 أرقام"
                            autocomplete="off">
                        <div class="invalid-feedback">{{ form_errors.detail }}</div>
                    </div>
                    <div class="form-footer"><button type="submit" class="btn btn-primary w-100">معاينة</button></div>
                </div>
            </form>
        </div>
    </div>
</template>


<style>
    /* Chrome, Safari, Edge, Opera */
input::-webkit-outer-spin-button,
input::-webkit-inner-spin-button {
-webkit-appearance: none;
margin: 0;
}



</style>

<script>

export default {
    components: {

    },
    data() {
        return {
            form: {
                issue_uid: '',
                pin: '',
            },
            form_errors: {
                detail: ''
            },

            issue: {},

        }

    },
    methods:
    {
        async submitForm() {
            if (!this.form.issue_uid || !this.form.pin) {this.form_errors.detail = "الكود ورمز التحقق لايمكن ان يكونا فارغين!"; return;}

            const authReportPin = this.form.pin;
            await this.axios.post(`/api/report-issue/${this.form.issue_uid || 0}/`, 
                    { pin: authReportPin, auth: 1 })
                    .then(() => {                    //Perform Success Action
                    if (this.$store.getters.getHttpError) {

                        let error_obj = this.$store.getters.getHttpError
                        if (error_obj.response.data) this.form_errors = error_obj.response.data;

                    }

                    else {
                            this.$store.dispatch('authReportPin', authReportPin);

                            this.$router.push({ 
                                name: 'report_issue_with_pin_outer',
                                params: { issue_uid: this.form.issue_uid } // Passing response data as a prop
                            })
                        }                
                    }); 
        },

    },

    async created() {
        this.form.issue_uid = this.$route.params.uid;

    },
}
</script>
