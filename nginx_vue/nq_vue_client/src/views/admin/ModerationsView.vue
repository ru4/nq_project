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
                            إدارة عمليات التعديل
                            </h2>
                        </div>
                    </div>
                </div>
            </div>
            <div class="page-body">
                <div class="container-xl">

                    <div class="col-12">
                        <div class="card">
                            <!-- <div class="card-header"> -->
                            <!-- <h3 class="card-title">العملاء</h3> -->
                            <!-- </div> -->
                            <div class="card-body border-bottom py-3">
                                <div class="d-flex">
                                    <!-- <div class="text-muted"> -->
                                    <!-- عرض -->
                                    <!-- <div class="mx-2 d-inline-block"> -->
                                    <!-- <input type="text" class="form-control form-control-sm" value="10" size="3" aria-label=""> -->
                                    <!-- </div> -->
                                    <!-- عملاء -->
                                    <!-- </div> -->

                                </div>
                            </div>
                            <div class="table-responsive scroll-x">
                                <table class="table table-vcenter text-nowrap">
                                    <thead>
                                        <tr>
                                            <th class="text-right">المستخدم</th>
                                            <th class="text-right">العميل</th>
                                            <th class="text-right">الفحص</th>
                                            <th>الوقت</th>
                                            <th></th>
                                            <th></th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        <tr>
                                            <td class="text-right">
                                                hani
                                            </td>
                                            <td class="text-right">
                                                <a href="#">محمد سالم علي</a>
                                            </td>
                                            <td class="text-right">
                                                <a href="#">#12323465465 (24-5-2022)</a>
                                            </td>
                                            <td class="text-right">
                                                <svg xmlns="http://www.w3.org/2000/svg"
                                                    class="icon icon-tabler icon-tabler-calendar-event text-muted"
                                                    width="24" height="24" viewBox="0 0 24 24" stroke-width="2"
                                                    stroke="currentColor" fill="none" stroke-linecap="round"
                                                    stroke-linejoin="round">
                                                    <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                    <rect x="4" y="5" width="16" height="16" rx="2"></rect>
                                                    <line x1="16" y1="3" x2="16" y2="7"></line>
                                                    <line x1="8" y1="3" x2="8" y2="7"></line>
                                                    <line x1="4" y1="11" x2="20" y2="11"></line>
                                                    <rect x="8" y="15" width="2" height="2"></rect>
                                                </svg>
                                                12-8-2022
                                                <br />
                                                <svg xmlns="http://www.w3.org/2000/svg"
                                                    class="icon icon-tabler icon-tabler-clock text-muted" width="24"
                                                    height="24" viewBox="0 0 24 24" stroke-width="2"
                                                    stroke="currentColor" fill="none" stroke-linecap="round"
                                                    stroke-linejoin="round">
                                                    <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                    <circle cx="12" cy="12" r="9"></circle>
                                                    <polyline points="12 7 12 12 15 15"></polyline>
                                                </svg>
                                                20:54:10
                                            </td>
                                            <td>
                                                <div class="btn-list flex-nowrap">
                                                    <a class="btn btn-light d-sm-inline-block" data-bs-toggle="collapse"
                                                        data-bs-target="#edit-view-1" aria-expanded="false" role="tab">
                                                        <span class="">عرض تفاصيل التعديل..</span>
                                                    </a>
                                                </div>
                                            </td>
                                            <td>
                                                <div class="btn-list flex-nowrap">
                                                    <a class="btn btn-primary d-sm-inline-block">
                                                        <svg xmlns="http://www.w3.org/2000/svg"
                                                            class="icon icon-tabler icon-tabler-check" width="24"
                                                            height="24" viewBox="0 0 24 24" stroke-width="2"
                                                            stroke="currentColor" fill="none" stroke-linecap="round"
                                                            stroke-linejoin="round">
                                                            <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                            <path d="M5 12l5 5l10 -10"></path>
                                                        </svg>
                                                        <span class="">قبول التعديل</span>
                                                    </a>
                                                    <a class="btn btn-outline-danger d-sm-inline-block"
                                                        onclick="confirm('هل تريد رفض التعديلات الجديدة والاحتفاظ بالبيانات السابقة؟')">
                                                        <svg xmlns="http://www.w3.org/2000/svg"
                                                            class="icon icon-tabler icon-tabler-ban" width="24"
                                                            height="24" viewBox="0 0 24 24" stroke-width="2"
                                                            stroke="currentColor" fill="none" stroke-linecap="round"
                                                            stroke-linejoin="round">
                                                            <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                            <circle cx="12" cy="12" r="9"></circle>
                                                            <line x1="5.7" y1="5.7" x2="18.3" y2="18.3"></line>
                                                        </svg>
                                                        <span class="">رفض</span>
                                                    </a>
                                                </div>
                                            </td>
                                        </tr>
                                        <tr>
                                            <td colspan="6" class="p-0">
                                                <div class="card card-sm accordion-collapse collapse" id="edit-view-1"
                                                    role="tabpanel">
                                                    <div class="card-status-start bg-blue"></div>
                                                    <div class="card-body">
                                                        <div class="">
                                                            <table class="table table-borderless w-50">
                                                                <thead>
                                                                    <td></td>
                                                                    <td>القيمة السابقة</td>
                                                                    <td class="fw-bold">القيمة الجديدة</td>
                                                                </thead>
                                                                <tbody>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                </tbody>
                                                            </table>
                                                        </div>

                                                    </div>
                                                </div>
                                            </td>
                                        </tr>

                                        <tr>
                                            <td class="text-right">
                                                hani
                                            </td>
                                            <td class="text-right">
                                                <a href="#">محمد سالم علي</a>
                                            </td>
                                            <td class="text-right">
                                                <a href="#">#12323465465 (24-5-2022)</a>
                                            </td>
                                            <td class="text-right">
                                                <svg xmlns="http://www.w3.org/2000/svg"
                                                    class="icon icon-tabler icon-tabler-calendar-event text-muted"
                                                    width="24" height="24" viewBox="0 0 24 24" stroke-width="2"
                                                    stroke="currentColor" fill="none" stroke-linecap="round"
                                                    stroke-linejoin="round">
                                                    <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                    <rect x="4" y="5" width="16" height="16" rx="2"></rect>
                                                    <line x1="16" y1="3" x2="16" y2="7"></line>
                                                    <line x1="8" y1="3" x2="8" y2="7"></line>
                                                    <line x1="4" y1="11" x2="20" y2="11"></line>
                                                    <rect x="8" y="15" width="2" height="2"></rect>
                                                </svg>
                                                12-8-2022
                                                <br />
                                                <svg xmlns="http://www.w3.org/2000/svg"
                                                    class="icon icon-tabler icon-tabler-clock text-muted" width="24"
                                                    height="24" viewBox="0 0 24 24" stroke-width="2"
                                                    stroke="currentColor" fill="none" stroke-linecap="round"
                                                    stroke-linejoin="round">
                                                    <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                    <circle cx="12" cy="12" r="9"></circle>
                                                    <polyline points="12 7 12 12 15 15"></polyline>
                                                </svg>
                                                20:54:10
                                            </td>
                                            <td>
                                                <div class="btn-list flex-nowrap">
                                                    <a class="btn btn-light d-sm-inline-block" data-bs-toggle="collapse"
                                                        data-bs-target="#edit-view-2" aria-expanded="false" role="tab">
                                                        <span class="">عرض تفاصيل التعديل..</span>
                                                    </a>
                                                </div>
                                            </td>
                                            <td>
                                                <div class="btn-list flex-nowrap">
                                                    <a class="btn btn-primary d-sm-inline-block">
                                                        <svg xmlns="http://www.w3.org/2000/svg"
                                                            class="icon icon-tabler icon-tabler-check" width="24"
                                                            height="24" viewBox="0 0 24 24" stroke-width="2"
                                                            stroke="currentColor" fill="none" stroke-linecap="round"
                                                            stroke-linejoin="round">
                                                            <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                            <path d="M5 12l5 5l10 -10"></path>
                                                        </svg>
                                                        <span class="">قبول التعديل</span>
                                                    </a>
                                                    <a class="btn btn-outline-danger d-sm-inline-block"
                                                        onclick="confirm('هل تريد رفض التعديلات الجديدة والاحتفاظ بالبيانات السابقة؟')">
                                                        <svg xmlns="http://www.w3.org/2000/svg"
                                                            class="icon icon-tabler icon-tabler-ban" width="24"
                                                            height="24" viewBox="0 0 24 24" stroke-width="2"
                                                            stroke="currentColor" fill="none" stroke-linecap="round"
                                                            stroke-linejoin="round">
                                                            <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                            <circle cx="12" cy="12" r="9"></circle>
                                                            <line x1="5.7" y1="5.7" x2="18.3" y2="18.3"></line>
                                                        </svg>
                                                        <span class="">رفض</span>
                                                    </a>
                                                </div>
                                            </td>
                                        </tr>
                                        <tr>
                                            <td colspan="6" class="p-0">
                                                <div class="card card-sm accordion-collapse collapse" id="edit-view-2"
                                                    role="tabpanel">
                                                    <div class="card-status-start bg-blue"></div>
                                                    <div class="card-body">
                                                        <div class="">
                                                            <table class="table table-borderless w-50">
                                                                <thead>
                                                                    <td></td>
                                                                    <td>القيمة السابقة</td>
                                                                    <td class="fw-bold">القيمة الجديدة</td>
                                                                </thead>
                                                                <tbody>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                </tbody>
                                                            </table>
                                                        </div>

                                                    </div>
                                                </div>
                                            </td>
                                        </tr>

                                        <tr>
                                            <td class="text-right">
                                                hani
                                            </td>
                                            <td class="text-right">
                                                <a href="#">محمد سالم علي</a>
                                            </td>
                                            <td class="text-right">
                                                <a href="#">#12323465465 (24-5-2022)</a>
                                            </td>
                                            <td class="text-right">
                                                <svg xmlns="http://www.w3.org/2000/svg"
                                                    class="icon icon-tabler icon-tabler-calendar-event text-muted"
                                                    width="24" height="24" viewBox="0 0 24 24" stroke-width="2"
                                                    stroke="currentColor" fill="none" stroke-linecap="round"
                                                    stroke-linejoin="round">
                                                    <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                    <rect x="4" y="5" width="16" height="16" rx="2"></rect>
                                                    <line x1="16" y1="3" x2="16" y2="7"></line>
                                                    <line x1="8" y1="3" x2="8" y2="7"></line>
                                                    <line x1="4" y1="11" x2="20" y2="11"></line>
                                                    <rect x="8" y="15" width="2" height="2"></rect>
                                                </svg>
                                                12-8-2022
                                                <br />
                                                <svg xmlns="http://www.w3.org/2000/svg"
                                                    class="icon icon-tabler icon-tabler-clock text-muted" width="24"
                                                    height="24" viewBox="0 0 24 24" stroke-width="2"
                                                    stroke="currentColor" fill="none" stroke-linecap="round"
                                                    stroke-linejoin="round">
                                                    <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                    <circle cx="12" cy="12" r="9"></circle>
                                                    <polyline points="12 7 12 12 15 15"></polyline>
                                                </svg>
                                                20:54:10
                                            </td>
                                            <td>
                                                <div class="btn-list flex-nowrap">
                                                    <a class="btn btn-light d-sm-inline-block" data-bs-toggle="collapse"
                                                        data-bs-target="#edit-view-3" aria-expanded="false" role="tab">
                                                        <span class="">عرض تفاصيل التعديل..</span>
                                                    </a>
                                                </div>
                                            </td>
                                            <td>
                                                <div class="btn-list flex-nowrap">
                                                    <a class="btn btn-primary d-sm-inline-block">
                                                        <svg xmlns="http://www.w3.org/2000/svg"
                                                            class="icon icon-tabler icon-tabler-check" width="24"
                                                            height="24" viewBox="0 0 24 24" stroke-width="2"
                                                            stroke="currentColor" fill="none" stroke-linecap="round"
                                                            stroke-linejoin="round">
                                                            <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                            <path d="M5 12l5 5l10 -10"></path>
                                                        </svg>
                                                        <span class="">قبول التعديل</span>
                                                    </a>
                                                    <a class="btn btn-outline-danger d-sm-inline-block"
                                                        onclick="confirm('هل تريد رفض التعديلات الجديدة والاحتفاظ بالبيانات السابقة؟')">
                                                        <svg xmlns="http://www.w3.org/2000/svg"
                                                            class="icon icon-tabler icon-tabler-ban" width="24"
                                                            height="24" viewBox="0 0 24 24" stroke-width="2"
                                                            stroke="currentColor" fill="none" stroke-linecap="round"
                                                            stroke-linejoin="round">
                                                            <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                            <circle cx="12" cy="12" r="9"></circle>
                                                            <line x1="5.7" y1="5.7" x2="18.3" y2="18.3"></line>
                                                        </svg>
                                                        <span class="">رفض</span>
                                                    </a>
                                                </div>
                                            </td>
                                        </tr>
                                        <tr>
                                            <td colspan="6" class="p-0">
                                                <div class="card card-sm accordion-collapse collapse" id="edit-view-3"
                                                    role="tabpanel">
                                                    <div class="card-status-start bg-blue"></div>
                                                    <div class="card-body">
                                                        <div class="">
                                                            <table class="table table-borderless w-50">
                                                                <thead>
                                                                    <td></td>
                                                                    <td>القيمة السابقة</td>
                                                                    <td class="fw-bold">القيمة الجديدة</td>
                                                                </thead>
                                                                <tbody>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                </tbody>
                                                            </table>
                                                        </div>

                                                    </div>
                                                </div>
                                            </td>
                                        </tr>

                                        <tr>
                                            <td class="text-right">
                                                hani
                                            </td>
                                            <td class="text-right">
                                                <a href="#">محمد سالم علي</a>
                                            </td>
                                            <td class="text-right">
                                                <a href="#">#12323465465 (24-5-2022)</a>
                                            </td>
                                            <td class="text-right">
                                                <svg xmlns="http://www.w3.org/2000/svg"
                                                    class="icon icon-tabler icon-tabler-calendar-event text-muted"
                                                    width="24" height="24" viewBox="0 0 24 24" stroke-width="2"
                                                    stroke="currentColor" fill="none" stroke-linecap="round"
                                                    stroke-linejoin="round">
                                                    <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                    <rect x="4" y="5" width="16" height="16" rx="2"></rect>
                                                    <line x1="16" y1="3" x2="16" y2="7"></line>
                                                    <line x1="8" y1="3" x2="8" y2="7"></line>
                                                    <line x1="4" y1="11" x2="20" y2="11"></line>
                                                    <rect x="8" y="15" width="2" height="2"></rect>
                                                </svg>
                                                12-8-2022
                                                <br />
                                                <svg xmlns="http://www.w3.org/2000/svg"
                                                    class="icon icon-tabler icon-tabler-clock text-muted" width="24"
                                                    height="24" viewBox="0 0 24 24" stroke-width="2"
                                                    stroke="currentColor" fill="none" stroke-linecap="round"
                                                    stroke-linejoin="round">
                                                    <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                    <circle cx="12" cy="12" r="9"></circle>
                                                    <polyline points="12 7 12 12 15 15"></polyline>
                                                </svg>
                                                20:54:10
                                            </td>
                                            <td>
                                                <div class="btn-list flex-nowrap">
                                                    <a class="btn btn-light d-sm-inline-block" data-bs-toggle="collapse"
                                                        data-bs-target="#edit-view-4" aria-expanded="false" role="tab">
                                                        <span class="">عرض تفاصيل التعديل..</span>
                                                    </a>
                                                </div>
                                            </td>
                                            <td>
                                                <div class="btn-list flex-nowrap">
                                                    <a class="btn btn-primary d-sm-inline-block">
                                                        <svg xmlns="http://www.w3.org/2000/svg"
                                                            class="icon icon-tabler icon-tabler-check" width="24"
                                                            height="24" viewBox="0 0 24 24" stroke-width="2"
                                                            stroke="currentColor" fill="none" stroke-linecap="round"
                                                            stroke-linejoin="round">
                                                            <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                            <path d="M5 12l5 5l10 -10"></path>
                                                        </svg>
                                                        <span class="">قبول التعديل</span>
                                                    </a>
                                                    <a class="btn btn-outline-danger d-sm-inline-block"
                                                        onclick="confirm('هل تريد رفض التعديلات الجديدة والاحتفاظ بالبيانات السابقة؟')">
                                                        <svg xmlns="http://www.w3.org/2000/svg"
                                                            class="icon icon-tabler icon-tabler-ban" width="24"
                                                            height="24" viewBox="0 0 24 24" stroke-width="2"
                                                            stroke="currentColor" fill="none" stroke-linecap="round"
                                                            stroke-linejoin="round">
                                                            <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                            <circle cx="12" cy="12" r="9"></circle>
                                                            <line x1="5.7" y1="5.7" x2="18.3" y2="18.3"></line>
                                                        </svg>
                                                        <span class="">رفض</span>
                                                    </a>
                                                </div>
                                            </td>
                                        </tr>
                                        <tr>
                                            <td colspan="6" class="p-0">
                                                <div class="card card-sm accordion-collapse collapse" id="edit-view-4"
                                                    role="tabpanel">
                                                    <div class="card-status-start bg-blue"></div>
                                                    <div class="card-body">
                                                        <div class="">
                                                            <table class="table table-borderless w-50">
                                                                <thead>
                                                                    <td></td>
                                                                    <td>القيمة السابقة</td>
                                                                    <td class="fw-bold">القيمة الجديدة</td>
                                                                </thead>
                                                                <tbody>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                </tbody>
                                                            </table>
                                                        </div>

                                                    </div>
                                                </div>
                                            </td>
                                        </tr>

                                        <tr>
                                            <td class="text-right">
                                                hani
                                            </td>
                                            <td class="text-right">
                                                <a href="#">محمد سالم علي</a>
                                            </td>
                                            <td class="text-right">
                                                <a href="#">#12323465465 (24-5-2022)</a>
                                            </td>
                                            <td class="text-right">
                                                <svg xmlns="http://www.w3.org/2000/svg"
                                                    class="icon icon-tabler icon-tabler-calendar-event text-muted"
                                                    width="24" height="24" viewBox="0 0 24 24" stroke-width="2"
                                                    stroke="currentColor" fill="none" stroke-linecap="round"
                                                    stroke-linejoin="round">
                                                    <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                    <rect x="4" y="5" width="16" height="16" rx="2"></rect>
                                                    <line x1="16" y1="3" x2="16" y2="7"></line>
                                                    <line x1="8" y1="3" x2="8" y2="7"></line>
                                                    <line x1="4" y1="11" x2="20" y2="11"></line>
                                                    <rect x="8" y="15" width="2" height="2"></rect>
                                                </svg>
                                                12-8-2022
                                                <br />
                                                <svg xmlns="http://www.w3.org/2000/svg"
                                                    class="icon icon-tabler icon-tabler-clock text-muted" width="24"
                                                    height="24" viewBox="0 0 24 24" stroke-width="2"
                                                    stroke="currentColor" fill="none" stroke-linecap="round"
                                                    stroke-linejoin="round">
                                                    <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                    <circle cx="12" cy="12" r="9"></circle>
                                                    <polyline points="12 7 12 12 15 15"></polyline>
                                                </svg>
                                                20:54:10
                                            </td>
                                            <td>
                                                <div class="btn-list flex-nowrap">
                                                    <a class="btn btn-light d-sm-inline-block" data-bs-toggle="collapse"
                                                        data-bs-target="#edit-view-5" aria-expanded="false" role="tab">
                                                        <span class="">عرض تفاصيل التعديل..</span>
                                                    </a>
                                                </div>
                                            </td>
                                            <td>
                                                <div class="btn-list flex-nowrap">
                                                    <a class="btn btn-primary d-sm-inline-block">
                                                        <svg xmlns="http://www.w3.org/2000/svg"
                                                            class="icon icon-tabler icon-tabler-check" width="24"
                                                            height="24" viewBox="0 0 24 24" stroke-width="2"
                                                            stroke="currentColor" fill="none" stroke-linecap="round"
                                                            stroke-linejoin="round">
                                                            <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                            <path d="M5 12l5 5l10 -10"></path>
                                                        </svg>
                                                        <span class="">قبول التعديل</span>
                                                    </a>
                                                    <a class="btn btn-outline-danger d-sm-inline-block"
                                                        onclick="confirm('هل تريد رفض التعديلات الجديدة والاحتفاظ بالبيانات السابقة؟')">
                                                        <svg xmlns="http://www.w3.org/2000/svg"
                                                            class="icon icon-tabler icon-tabler-ban" width="24"
                                                            height="24" viewBox="0 0 24 24" stroke-width="2"
                                                            stroke="currentColor" fill="none" stroke-linecap="round"
                                                            stroke-linejoin="round">
                                                            <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                            <circle cx="12" cy="12" r="9"></circle>
                                                            <line x1="5.7" y1="5.7" x2="18.3" y2="18.3"></line>
                                                        </svg>
                                                        <span class="">رفض</span>
                                                    </a>
                                                </div>
                                            </td>
                                        </tr>
                                        <tr>
                                            <td colspan="6" class="p-0">
                                                <div class="card card-sm accordion-collapse collapse" id="edit-view-5"
                                                    role="tabpanel">
                                                    <div class="card-status-start bg-blue"></div>
                                                    <div class="card-body">
                                                        <div class="">
                                                            <table class="table table-borderless w-50">
                                                                <thead>
                                                                    <td></td>
                                                                    <td>القيمة السابقة</td>
                                                                    <td class="fw-bold">القيمة الجديدة</td>
                                                                </thead>
                                                                <tbody>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                </tbody>
                                                            </table>
                                                        </div>

                                                    </div>
                                                </div>
                                            </td>
                                        </tr>

                                        <tr>
                                            <td class="text-right">
                                                hani
                                            </td>
                                            <td class="text-right">
                                                <a href="#">محمد سالم علي</a>
                                            </td>
                                            <td class="text-right">
                                                <a href="#">#12323465465 (24-5-2022)</a>
                                            </td>
                                            <td class="text-right">
                                                <svg xmlns="http://www.w3.org/2000/svg"
                                                    class="icon icon-tabler icon-tabler-calendar-event text-muted"
                                                    width="24" height="24" viewBox="0 0 24 24" stroke-width="2"
                                                    stroke="currentColor" fill="none" stroke-linecap="round"
                                                    stroke-linejoin="round">
                                                    <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                    <rect x="4" y="5" width="16" height="16" rx="2"></rect>
                                                    <line x1="16" y1="3" x2="16" y2="7"></line>
                                                    <line x1="8" y1="3" x2="8" y2="7"></line>
                                                    <line x1="4" y1="11" x2="20" y2="11"></line>
                                                    <rect x="8" y="15" width="2" height="2"></rect>
                                                </svg>
                                                12-8-2022
                                                <br />
                                                <svg xmlns="http://www.w3.org/2000/svg"
                                                    class="icon icon-tabler icon-tabler-clock text-muted" width="24"
                                                    height="24" viewBox="0 0 24 24" stroke-width="2"
                                                    stroke="currentColor" fill="none" stroke-linecap="round"
                                                    stroke-linejoin="round">
                                                    <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                    <circle cx="12" cy="12" r="9"></circle>
                                                    <polyline points="12 7 12 12 15 15"></polyline>
                                                </svg>
                                                20:54:10
                                            </td>
                                            <td>
                                                <div class="btn-list flex-nowrap">
                                                    <a class="btn btn-light d-sm-inline-block" data-bs-toggle="collapse"
                                                        data-bs-target="#edit-view-6" aria-expanded="false" role="tab">
                                                        <span class="">عرض تفاصيل التعديل..</span>
                                                    </a>
                                                </div>
                                            </td>
                                            <td>
                                                <div class="btn-list flex-nowrap">
                                                    <a class="btn btn-primary d-sm-inline-block">
                                                        <svg xmlns="http://www.w3.org/2000/svg"
                                                            class="icon icon-tabler icon-tabler-check" width="24"
                                                            height="24" viewBox="0 0 24 24" stroke-width="2"
                                                            stroke="currentColor" fill="none" stroke-linecap="round"
                                                            stroke-linejoin="round">
                                                            <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                            <path d="M5 12l5 5l10 -10"></path>
                                                        </svg>
                                                        <span class="">قبول التعديل</span>
                                                    </a>
                                                    <a class="btn btn-outline-danger d-sm-inline-block"
                                                        onclick="confirm('هل تريد رفض التعديلات الجديدة والاحتفاظ بالبيانات السابقة؟')">
                                                        <svg xmlns="http://www.w3.org/2000/svg"
                                                            class="icon icon-tabler icon-tabler-ban" width="24"
                                                            height="24" viewBox="0 0 24 24" stroke-width="2"
                                                            stroke="currentColor" fill="none" stroke-linecap="round"
                                                            stroke-linejoin="round">
                                                            <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                            <circle cx="12" cy="12" r="9"></circle>
                                                            <line x1="5.7" y1="5.7" x2="18.3" y2="18.3"></line>
                                                        </svg>
                                                        <span class="">رفض</span>
                                                    </a>
                                                </div>
                                            </td>
                                        </tr>
                                        <tr>
                                            <td colspan="6" class="p-0">
                                                <div class="card card-sm accordion-collapse collapse" id="edit-view-6"
                                                    role="tabpanel">
                                                    <div class="card-status-start bg-blue"></div>
                                                    <div class="card-body">
                                                        <div class="">
                                                            <table class="table table-borderless w-50">
                                                                <thead>
                                                                    <td></td>
                                                                    <td>القيمة السابقة</td>
                                                                    <td class="fw-bold">القيمة الجديدة</td>
                                                                </thead>
                                                                <tbody>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                </tbody>
                                                            </table>
                                                        </div>

                                                    </div>
                                                </div>
                                            </td>
                                        </tr>

                                        <tr>
                                            <td class="text-right">
                                                hani
                                            </td>
                                            <td class="text-right">
                                                <a href="#">محمد سالم علي</a>
                                            </td>
                                            <td class="text-right">
                                                <a href="#">#12323465465 (24-5-2022)</a>
                                            </td>
                                            <td class="text-right">
                                                <svg xmlns="http://www.w3.org/2000/svg"
                                                    class="icon icon-tabler icon-tabler-calendar-event text-muted"
                                                    width="24" height="24" viewBox="0 0 24 24" stroke-width="2"
                                                    stroke="currentColor" fill="none" stroke-linecap="round"
                                                    stroke-linejoin="round">
                                                    <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                    <rect x="4" y="5" width="16" height="16" rx="2"></rect>
                                                    <line x1="16" y1="3" x2="16" y2="7"></line>
                                                    <line x1="8" y1="3" x2="8" y2="7"></line>
                                                    <line x1="4" y1="11" x2="20" y2="11"></line>
                                                    <rect x="8" y="15" width="2" height="2"></rect>
                                                </svg>
                                                12-8-2022
                                                <br />
                                                <svg xmlns="http://www.w3.org/2000/svg"
                                                    class="icon icon-tabler icon-tabler-clock text-muted" width="24"
                                                    height="24" viewBox="0 0 24 24" stroke-width="2"
                                                    stroke="currentColor" fill="none" stroke-linecap="round"
                                                    stroke-linejoin="round">
                                                    <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                    <circle cx="12" cy="12" r="9"></circle>
                                                    <polyline points="12 7 12 12 15 15"></polyline>
                                                </svg>
                                                20:54:10
                                            </td>
                                            <td>
                                                <div class="btn-list flex-nowrap">
                                                    <a class="btn btn-light d-sm-inline-block" data-bs-toggle="collapse"
                                                        data-bs-target="#edit-view-7" aria-expanded="false" role="tab">
                                                        <span class="">عرض تفاصيل التعديل..</span>
                                                    </a>
                                                </div>
                                            </td>
                                            <td>
                                                <div class="btn-list flex-nowrap">
                                                    <a class="btn btn-primary d-sm-inline-block">
                                                        <svg xmlns="http://www.w3.org/2000/svg"
                                                            class="icon icon-tabler icon-tabler-check" width="24"
                                                            height="24" viewBox="0 0 24 24" stroke-width="2"
                                                            stroke="currentColor" fill="none" stroke-linecap="round"
                                                            stroke-linejoin="round">
                                                            <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                            <path d="M5 12l5 5l10 -10"></path>
                                                        </svg>
                                                        <span class="">قبول التعديل</span>
                                                    </a>
                                                    <a class="btn btn-outline-danger d-sm-inline-block"
                                                        onclick="confirm('هل تريد رفض التعديلات الجديدة والاحتفاظ بالبيانات السابقة؟')">
                                                        <svg xmlns="http://www.w3.org/2000/svg"
                                                            class="icon icon-tabler icon-tabler-ban" width="24"
                                                            height="24" viewBox="0 0 24 24" stroke-width="2"
                                                            stroke="currentColor" fill="none" stroke-linecap="round"
                                                            stroke-linejoin="round">
                                                            <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                            <circle cx="12" cy="12" r="9"></circle>
                                                            <line x1="5.7" y1="5.7" x2="18.3" y2="18.3"></line>
                                                        </svg>
                                                        <span class="">رفض</span>
                                                    </a>
                                                </div>
                                            </td>
                                        </tr>
                                        <tr>
                                            <td colspan="6" class="p-0">
                                                <div class="card card-sm accordion-collapse collapse" id="edit-view-7"
                                                    role="tabpanel">
                                                    <div class="card-status-start bg-blue"></div>
                                                    <div class="card-body">
                                                        <div class="">
                                                            <table class="table table-borderless w-50">
                                                                <thead>
                                                                    <td></td>
                                                                    <td>القيمة السابقة</td>
                                                                    <td class="fw-bold">القيمة الجديدة</td>
                                                                </thead>
                                                                <tbody>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                </tbody>
                                                            </table>
                                                        </div>

                                                    </div>
                                                </div>
                                            </td>
                                        </tr>

                                        <tr>
                                            <td class="text-right">
                                                hani
                                            </td>
                                            <td class="text-right">
                                                <a href="#">محمد سالم علي</a>
                                            </td>
                                            <td class="text-right">
                                                <a href="#">#12323465465 (24-5-2022)</a>
                                            </td>
                                            <td class="text-right">
                                                <svg xmlns="http://www.w3.org/2000/svg"
                                                    class="icon icon-tabler icon-tabler-calendar-event text-muted"
                                                    width="24" height="24" viewBox="0 0 24 24" stroke-width="2"
                                                    stroke="currentColor" fill="none" stroke-linecap="round"
                                                    stroke-linejoin="round">
                                                    <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                    <rect x="4" y="5" width="16" height="16" rx="2"></rect>
                                                    <line x1="16" y1="3" x2="16" y2="7"></line>
                                                    <line x1="8" y1="3" x2="8" y2="7"></line>
                                                    <line x1="4" y1="11" x2="20" y2="11"></line>
                                                    <rect x="8" y="15" width="2" height="2"></rect>
                                                </svg>
                                                12-8-2022
                                                <br />
                                                <svg xmlns="http://www.w3.org/2000/svg"
                                                    class="icon icon-tabler icon-tabler-clock text-muted" width="24"
                                                    height="24" viewBox="0 0 24 24" stroke-width="2"
                                                    stroke="currentColor" fill="none" stroke-linecap="round"
                                                    stroke-linejoin="round">
                                                    <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                    <circle cx="12" cy="12" r="9"></circle>
                                                    <polyline points="12 7 12 12 15 15"></polyline>
                                                </svg>
                                                20:54:10
                                            </td>
                                            <td>
                                                <div class="btn-list flex-nowrap">
                                                    <a class="btn btn-light d-sm-inline-block" data-bs-toggle="collapse"
                                                        data-bs-target="#edit-view-8" aria-expanded="false" role="tab">
                                                        <span class="">عرض تفاصيل التعديل..</span>
                                                    </a>
                                                </div>
                                            </td>
                                            <td>
                                                <div class="btn-list flex-nowrap">
                                                    <a class="btn btn-primary d-sm-inline-block">
                                                        <svg xmlns="http://www.w3.org/2000/svg"
                                                            class="icon icon-tabler icon-tabler-check" width="24"
                                                            height="24" viewBox="0 0 24 24" stroke-width="2"
                                                            stroke="currentColor" fill="none" stroke-linecap="round"
                                                            stroke-linejoin="round">
                                                            <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                            <path d="M5 12l5 5l10 -10"></path>
                                                        </svg>
                                                        <span class="">قبول التعديل</span>
                                                    </a>
                                                    <a class="btn btn-outline-danger d-sm-inline-block"
                                                        onclick="confirm('هل تريد رفض التعديلات الجديدة والاحتفاظ بالبيانات السابقة؟')">
                                                        <svg xmlns="http://www.w3.org/2000/svg"
                                                            class="icon icon-tabler icon-tabler-ban" width="24"
                                                            height="24" viewBox="0 0 24 24" stroke-width="2"
                                                            stroke="currentColor" fill="none" stroke-linecap="round"
                                                            stroke-linejoin="round">
                                                            <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                            <circle cx="12" cy="12" r="9"></circle>
                                                            <line x1="5.7" y1="5.7" x2="18.3" y2="18.3"></line>
                                                        </svg>
                                                        <span class="">رفض</span>
                                                    </a>
                                                </div>
                                            </td>
                                        </tr>
                                        <tr>
                                            <td colspan="6" class="p-0">
                                                <div class="card card-sm accordion-collapse collapse" id="edit-view-8"
                                                    role="tabpanel">
                                                    <div class="card-status-start bg-blue"></div>
                                                    <div class="card-body">
                                                        <div class="">
                                                            <table class="table table-borderless w-50">
                                                                <thead>
                                                                    <td></td>
                                                                    <td>القيمة السابقة</td>
                                                                    <td class="fw-bold">القيمة الجديدة</td>
                                                                </thead>
                                                                <tbody>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                </tbody>
                                                            </table>
                                                        </div>

                                                    </div>
                                                </div>
                                            </td>
                                        </tr>

                                        <tr>
                                            <td class="text-right">
                                                hani
                                            </td>
                                            <td class="text-right">
                                                <a href="#">محمد سالم علي</a>
                                            </td>
                                            <td class="text-right">
                                                <a href="#">#12323465465 (24-5-2022)</a>
                                            </td>
                                            <td class="text-right">
                                                <svg xmlns="http://www.w3.org/2000/svg"
                                                    class="icon icon-tabler icon-tabler-calendar-event text-muted"
                                                    width="24" height="24" viewBox="0 0 24 24" stroke-width="2"
                                                    stroke="currentColor" fill="none" stroke-linecap="round"
                                                    stroke-linejoin="round">
                                                    <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                    <rect x="4" y="5" width="16" height="16" rx="2"></rect>
                                                    <line x1="16" y1="3" x2="16" y2="7"></line>
                                                    <line x1="8" y1="3" x2="8" y2="7"></line>
                                                    <line x1="4" y1="11" x2="20" y2="11"></line>
                                                    <rect x="8" y="15" width="2" height="2"></rect>
                                                </svg>
                                                12-8-2022
                                                <br />
                                                <svg xmlns="http://www.w3.org/2000/svg"
                                                    class="icon icon-tabler icon-tabler-clock text-muted" width="24"
                                                    height="24" viewBox="0 0 24 24" stroke-width="2"
                                                    stroke="currentColor" fill="none" stroke-linecap="round"
                                                    stroke-linejoin="round">
                                                    <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                    <circle cx="12" cy="12" r="9"></circle>
                                                    <polyline points="12 7 12 12 15 15"></polyline>
                                                </svg>
                                                20:54:10
                                            </td>
                                            <td>
                                                <div class="btn-list flex-nowrap">
                                                    <a class="btn btn-light d-sm-inline-block" data-bs-toggle="collapse"
                                                        data-bs-target="#edit-view-9" aria-expanded="false" role="tab">
                                                        <span class="">عرض تفاصيل التعديل..</span>
                                                    </a>
                                                </div>
                                            </td>
                                            <td>
                                                <div class="btn-list flex-nowrap">
                                                    <a class="btn btn-primary d-sm-inline-block">
                                                        <svg xmlns="http://www.w3.org/2000/svg"
                                                            class="icon icon-tabler icon-tabler-check" width="24"
                                                            height="24" viewBox="0 0 24 24" stroke-width="2"
                                                            stroke="currentColor" fill="none" stroke-linecap="round"
                                                            stroke-linejoin="round">
                                                            <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                            <path d="M5 12l5 5l10 -10"></path>
                                                        </svg>
                                                        <span class="">قبول التعديل</span>
                                                    </a>
                                                    <a class="btn btn-outline-danger d-sm-inline-block"
                                                        onclick="confirm('هل تريد رفض التعديلات الجديدة والاحتفاظ بالبيانات السابقة؟')">
                                                        <svg xmlns="http://www.w3.org/2000/svg"
                                                            class="icon icon-tabler icon-tabler-ban" width="24"
                                                            height="24" viewBox="0 0 24 24" stroke-width="2"
                                                            stroke="currentColor" fill="none" stroke-linecap="round"
                                                            stroke-linejoin="round">
                                                            <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                            <circle cx="12" cy="12" r="9"></circle>
                                                            <line x1="5.7" y1="5.7" x2="18.3" y2="18.3"></line>
                                                        </svg>
                                                        <span class="">رفض</span>
                                                    </a>
                                                </div>
                                            </td>
                                        </tr>
                                        <tr>
                                            <td colspan="6" class="p-0">
                                                <div class="card card-sm accordion-collapse collapse" id="edit-view-9"
                                                    role="tabpanel">
                                                    <div class="card-status-start bg-blue"></div>
                                                    <div class="card-body">
                                                        <div class="">
                                                            <table class="table table-borderless w-50">
                                                                <thead>
                                                                    <td></td>
                                                                    <td>القيمة السابقة</td>
                                                                    <td class="fw-bold">القيمة الجديدة</td>
                                                                </thead>
                                                                <tbody>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                </tbody>
                                                            </table>
                                                        </div>

                                                    </div>
                                                </div>
                                            </td>
                                        </tr>

                                        <tr>
                                            <td class="text-right">
                                                hani
                                            </td>
                                            <td class="text-right">
                                                <a href="#">محمد سالم علي</a>
                                            </td>
                                            <td class="text-right">
                                                <a href="#">#12323465465 (24-5-2022)</a>
                                            </td>
                                            <td class="text-right">
                                                <svg xmlns="http://www.w3.org/2000/svg"
                                                    class="icon icon-tabler icon-tabler-calendar-event text-muted"
                                                    width="24" height="24" viewBox="0 0 24 24" stroke-width="2"
                                                    stroke="currentColor" fill="none" stroke-linecap="round"
                                                    stroke-linejoin="round">
                                                    <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                    <rect x="4" y="5" width="16" height="16" rx="2"></rect>
                                                    <line x1="16" y1="3" x2="16" y2="7"></line>
                                                    <line x1="8" y1="3" x2="8" y2="7"></line>
                                                    <line x1="4" y1="11" x2="20" y2="11"></line>
                                                    <rect x="8" y="15" width="2" height="2"></rect>
                                                </svg>
                                                12-8-2022
                                                <br />
                                                <svg xmlns="http://www.w3.org/2000/svg"
                                                    class="icon icon-tabler icon-tabler-clock text-muted" width="24"
                                                    height="24" viewBox="0 0 24 24" stroke-width="2"
                                                    stroke="currentColor" fill="none" stroke-linecap="round"
                                                    stroke-linejoin="round">
                                                    <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                    <circle cx="12" cy="12" r="9"></circle>
                                                    <polyline points="12 7 12 12 15 15"></polyline>
                                                </svg>
                                                20:54:10
                                            </td>
                                            <td>
                                                <div class="btn-list flex-nowrap">
                                                    <a class="btn btn-light d-sm-inline-block" data-bs-toggle="collapse"
                                                        data-bs-target="#edit-view-10" aria-expanded="false" role="tab">
                                                        <span class="">عرض تفاصيل التعديل..</span>
                                                    </a>
                                                </div>
                                            </td>
                                            <td>
                                                <div class="btn-list flex-nowrap">
                                                    <a class="btn btn-primary d-sm-inline-block">
                                                        <svg xmlns="http://www.w3.org/2000/svg"
                                                            class="icon icon-tabler icon-tabler-check" width="24"
                                                            height="24" viewBox="0 0 24 24" stroke-width="2"
                                                            stroke="currentColor" fill="none" stroke-linecap="round"
                                                            stroke-linejoin="round">
                                                            <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                            <path d="M5 12l5 5l10 -10"></path>
                                                        </svg>
                                                        <span class="">قبول التعديل</span>
                                                    </a>
                                                    <a class="btn btn-outline-danger d-sm-inline-block"
                                                        onclick="confirm('هل تريد رفض التعديلات الجديدة والاحتفاظ بالبيانات السابقة؟')">
                                                        <svg xmlns="http://www.w3.org/2000/svg"
                                                            class="icon icon-tabler icon-tabler-ban" width="24"
                                                            height="24" viewBox="0 0 24 24" stroke-width="2"
                                                            stroke="currentColor" fill="none" stroke-linecap="round"
                                                            stroke-linejoin="round">
                                                            <path stroke="none" d="M0 0h24v24H0z" fill="none"></path>
                                                            <circle cx="12" cy="12" r="9"></circle>
                                                            <line x1="5.7" y1="5.7" x2="18.3" y2="18.3"></line>
                                                        </svg>
                                                        <span class="">رفض</span>
                                                    </a>
                                                </div>
                                            </td>
                                        </tr>
                                        <tr>
                                            <td colspan="6" class="p-0">
                                                <div class="card card-sm accordion-collapse collapse" id="edit-view-10"
                                                    role="tabpanel">
                                                    <div class="card-status-start bg-blue"></div>
                                                    <div class="card-body">
                                                        <div class="">
                                                            <table class="table table-borderless w-50">
                                                                <thead>
                                                                    <td></td>
                                                                    <td>القيمة السابقة</td>
                                                                    <td class="fw-bold">القيمة الجديدة</td>
                                                                </thead>
                                                                <tbody>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                    <tr>
                                                                        <td>نسبة السكر في الدم (Bl. Sugar)</td>
                                                                        <td>125 mg/dl</td>
                                                                        <td class="fw-bold">140 mg/dl</td>
                                                                    </tr>
                                                                </tbody>
                                                            </table>
                                                        </div>

                                                    </div>
                                                </div>
                                            </td>
                                        </tr>
                                    </tbody>
                                </table>
                            </div>
                            <div class="card-footer d-flex align-items-center">
                                <p class="m-0 text-muted">عرض عمليات التعديل من <span>1</span> إلى <span>8</span> من
                                    مجموع <span>16</span> عملية تعديل</p>
                                <ul class="pagination m-0 ms-auto">
                                    <li class="page-item disabled">
                                        <a class="page-link" href="#" tabindex="-1" aria-disabled="true">
                                            <svg xmlns="http://www.w3.org/2000/svg" class="icon" width="24" height="24"
                                                viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" fill="none"
                                                stroke-linecap="round" stroke-linejoin="round">
                                                <path stroke="none" d="M0 0h24v24H0z" fill="none" />
                                                <polyline points="9 6 15 12 9 18" />
                                            </svg>
                                            السابق
                                        </a>
                                    </li>
                                    <li class="page-item active"><a class="page-link" href="#">1</a></li>
                                    <li class="page-item"><a class="page-link" href="#">2</a></li>
                                    <li class="page-item"><a class="page-link" href="#">3</a></li>
                                    <li class="page-item"><a class="page-link" href="#">4</a></li>
                                    <li class="page-item"><a class="page-link" href="#">5</a></li>
                                    <li class="page-item">
                                        <a class="page-link" href="#">التالي
                                            <svg xmlns="http://www.w3.org/2000/svg" class="icon" width="24" height="24"
                                                viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" fill="none"
                                                stroke-linecap="round" stroke-linejoin="round">
                                                <path stroke="none" d="M0 0h24v24H0z" fill="none" />
                                                <polyline points="15 6 9 12 15 18" />
                                            </svg>
                                        </a>
                                    </li>
                                </ul>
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
            form: {
                id: '',
                name: '',
                title: '',
                moderation_status: ''
            },

            msg: '',
            form_errors: []
        }
    },

    methods: {

        async submitForm() {
            let post_method = this.axios.post;
            let url = `/api/doctor/`
            if (this.form.id) {
                post_method = this.axios.put;
                url = `/api/doctor/${this.form.id}/`
            }

            await post_method(url, this.form).then(() => {
                //Perform Success Action
                if (this.$store.getters.getHttpError) {
                    let error_obj = this.$store.getters.getHttpError
                    this.msg = error_obj.message;
                    if (error_obj.response.data) this.form_errors = error_obj.response.data;

                }

                else this.$router.replace('/doctor/');
            });


        },
        async getData() {

            // set the data returned as tasks
            if (this.form.id) {
                const response = await this.axios.get(`/api/doctor/${this.form.id}/`);
                // set the data returned as tasks
                if (response) this.form = response.data;
            }
            if (this.$store.getters.getHttpError) this.msg = this.$store.getters.getHttpError.message;

        },
    },
    async created() {
        this.form.id = this.$route.params.id;
        this.getData();


    },
}
</script>
  