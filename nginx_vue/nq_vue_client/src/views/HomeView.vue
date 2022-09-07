<template>
  <SideBar />

  <div class="page">
    <div class="page-wrapper">
      <div class="container-xl">
        <!-- Page title -->
        <div class="page-header d-print-none">
          <div class="row align-items-center">
            <div class="col">
              <!-- Page pre-title -->
              <div class="page-pretitle">
              </div>
              <h2 class="page-title">
                الرئيسية
              </h2>

            </div>
          </div>
        </div>
      </div>
      <div class="page-body">
        <div class="container-xl">
          <div class="row row-cards">
            <div class="col-12">

              <div class="mb-2 flex-grow-1">
                <form v-on:submit.prevent="searchForm">
                  <div class="input-icon">
                    <span class="input-icon-addon">
                      <svg xmlns="http://www.w3.org/2000/svg" class="icon" width="24" height="24" viewBox="0 0 24 24"
                        stroke-width="2" stroke="currentColor" fill="none" stroke-linecap="round"
                        stroke-linejoin="round">
                        <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                        <circle cx="10" cy="10" r="7"></circle>
                        <line x1="21" y1="21" x2="15" y2="15"></line>
                      </svg>
                    </span>
                    <input  v-model="searchTerm" type="text" class="form-control form-control-lg"
                      placeholder="بحث بالاسم أو برقم الجواز…" aria-label="البحث بالاسم أو برقم الجواز…">
                  </div>
                  <input type="submit" value="بحث" class="form-control invisible" data-bs-toggle="modal"
                    data-bs-target="#modal-search">
                </form>

              </div>

            </div>

            <div class="hr mb-1">
            </div>

            <div class="col-12">

              <div class="row row-cards">
                <div class="col-sm-6 col-lg-4">
                  <div class="card card-sm">
                    <div class="card-body">
                      <div class="row align-items-center">
                        <div class="col-auto">
                          <span class="bg-blue text-white avatar">
                            <!-- Download SVG icon from http://tabler-icons.io/i/currency-dollar -->
                            <svg xmlns="http://www.w3.org/2000/svg" class="icon icon-tabler icon-tabler-users"
                              width="24" height="24" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor"
                              fill="none" stroke-linecap="round" stroke-linejoin="round">
                              <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                              <circle cx="9" cy="7" r="4"></circle>
                              <path d="M3 21v-2a4 4 0 0 1 4 -4h4a4 4 0 0 1 4 4v2"></path>
                              <path d="M16 3.13a4 4 0 0 1 0 7.75"></path>
                              <path d="M21 21v-2a4 4 0 0 0 -3 -3.85"></path>
                            </svg>
                          </span>
                        </div>
                        <div class="col">
                          <div class="font-weight-medium font-lg">{{ client_count }}</div>
                          <div class="text-muted">عدد العملاء</div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
                <div class="col-sm-6 col-lg-4">
                  <div class="card card-sm">
                    <div class="card-body">
                      <div class="row align-items-center">
                        <div class="col-auto">
                          <span class="bg-green text-white avatar">
                            <!-- Download SVG icon from http://tabler-icons.io/i/shopping-cart -->
                            <svg xmlns="http://www.w3.org/2000/svg" class="icon icon-tabler icon-tabler-test-pipe"
                              width="24" height="24" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor"
                              fill="none" stroke-linecap="round" stroke-linejoin="round">
                              <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                              <path d="M20 8.04l-12.122 12.124a2.857 2.857 0 1 1 -4.041 -4.04l12.122 -12.124"></path>
                              <path d="M7 13h8"></path>
                              <path d="M19 15l1.5 1.6a2 2 0 1 1 -3 0l1.5 -1.6z"></path>
                              <path d="M15 3l6 6"></path>
                            </svg>
                          </span>
                        </div>
                        <div class="col">
                          <div class="font-weight-medium">{{ test_count }}</div>
                          <div class="text-muted">عدد الفحوصات</div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
                <div class="col-sm-6 col-lg-4">
                  <div class="card card-sm">
                    <div class="card-body">
                      <div class="row align-items-center">
                        <div class="col-auto">
                          <span class="bg-twitter text-white avatar">
                            <!-- Download SVG icon from http://tabler-icons.io/i/brand-twitter -->
                            <svg xmlns="http://www.w3.org/2000/svg" class="icon icon-tabler icon-tabler-certificate"
                              width="24" height="24" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor"
                              fill="none" stroke-linecap="round" stroke-linejoin="round">
                              <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                              <circle cx="15" cy="15" r="3"></circle>
                              <path d="M13 17.5v4.5l2 -1.5l2 1.5v-4.5"></path>
                              <path
                                d="M10 19h-5a2 2 0 0 1 -2 -2v-10c0 -1.1 .9 -2 2 -2h14a2 2 0 0 1 2 2v10a2 2 0 0 1 -1 1.73">
                              </path>
                              <line x1="6" y1="9" x2="18" y2="9"></line>
                              <line x1="6" y1="12" x2="9" y2="12"></line>
                              <line x1="6" y1="15" x2="8" y2="15"></line>
                            </svg>
                          </span>
                        </div>
                        <div class="col">
                          <div class="font-weight-medium">
                            {{ report_count }}
                          </div>
                          <div class="text-muted">
                            عدد التقارير الصادرة
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>

                <!-- <div class="col-sm-6 col-lg-12">
                  <div class="card">
                    <div class="card-body">
                      <h3 class="card-title">الإحصائيات (آخر 30 يوم)</h3>
                      <div id="chart-clients"></div>
                    </div>
                  </div>
                </div> -->
              </div>

              <div class="row row-cards">

                <div class="col-md-4">

                </div>

              </div>
            </div>
          </div>


        </div>
      </div>

      <FooterBar />
      <!-- footer -->
    </div>
  </div>
</template>


<script>
import FooterBar from '@/components/FooterBar.vue';
import SideBar from '@/components/SideBar.vue';

export default {
  components: {
    FooterBar,
    SideBar
  },
  data() {
        return {
          client_count: '',
          test_count: '',
          report_count:'',
          searchTerm:'',
        }
    },
  methods: {
      searchForm() {
            if (this.searchTerm) {
                this.$router.push(`/client/?search=${this.searchTerm}`);

            }
        },
       
        async getData() {

            const client_response = await this.axios.get('/api/client/');
            const test_response = await this.axios.get('/api/report/');
            const report_response = await this.axios.get('/api/report-issue/');
            // set the data returned as tasks
            this.client_count = client_response?.data.count
            this.test_count = test_response?.data.count
            this.report_count = report_response?.data.count
           

        },

    },
    async created() {
        this.getData();
    },
}
</script>
