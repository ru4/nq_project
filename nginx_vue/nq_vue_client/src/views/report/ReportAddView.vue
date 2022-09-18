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
                            <h2 v-if="form.id" class="page-title">
                                تعديل فحص
                            </h2>
                            <h2 v-else class="page-title">
                                إضافة فحص جديد
                            </h2>
                            <h3 v-if="report_client_name" class="card-subtitle m-2">لـ: {{ report_client_name }}</h3>
                        </div>
                    </div>
                </div>
            </div>
            <div class="page-body">
                <div class="container-xl">
                    <div class="row row-cards">
                        <div class="col-12">
                            <form v-on:submit.prevent="submitForm" class="card">
                                <div v-if="form_errors" class="invalid-feedback">{{ form_errors.non_field_errors }}
                                </div>
                                <div class="card-header">
                                    <h4 class="card-title">بيانات الفحص </h4>
                                </div>
                                <div class="card-body">
                                    <div v-if="form?.moderation_status == 2" class="row">
                                        <div class="col-12">
                                            <div class="alert alert-info alert-dismissible" role="alert">
                                                <div class="d-flex">
                                                    <div>
                                                        <!-- Download SVG icon from http://tabler-icons.io/i/info-circle -->
                                                        <!-- SVG icon code with class="alert-icon" -->
                                                    </div>
                                                    <div>
                                                        <h4 class="alert-title">تحت الموافقة</h4>
                                                        <div class="text-muted">هذا العنصر لازال يتطلب موافقة المدير على
                                                            التعديلات</div>
                                                    </div>
                                                </div>
                                            </div>
                                        </div>
                                    </div>
                                    <div class="row">

                                        <div class="col-12 col-lg-6">
                                            <template v-if="!form.id && !form.report_client">
                                                <label class="form-label">بيانات العميل </label>
                                                <fieldset class="form-fieldset col-12 mb-4">
                                                    <div class="row divide-y">
                                                        <div class="col-12 mb-3">
                                                            <label class="form-label">الاسم</label>
                                                            <input class="form-control"
                                                                :class="form_errors?.name ? 'is-invalid' : ''"
                                                                v-model="form.name" placeholder="الأسم" />
                                                            <div class="invalid-feedback">{{ form_errors?.name?.[0]
                                                            }}</div>
                                                        </div>
                                                        <div class="col-12 mb-3">
                                                            <label class="form-label"> العمر</label>
                                                            <input type="number" class="form-control"
                                                                :class="form_errors?.age ? 'is-invalid' : ''"
                                                                v-model="form.age" />
                                                            <div class="invalid-feedback">{{ form_errors?.age?.[0]
                                                            }}</div>
                                                        </div>
                                                        <div class="col-6 mb-3">
                                                            <label class="form-label">الحالة الاجتماعية</label>
                                                            <select class="form-control"
                                                                :class="form_errors?.marital_status ? 'is-invalid' : ''"
                                                                v-model="form.marital_status"
                                                                placeholder="الحالةالإجتماعية ..">
                                                                <option value="" disabled hidden>الحالة الإجتماعية ..
                                                                </option>
                                                                <option v-for="choice in marital_status_choices"
                                                                    :value="choice.value" :key="choice.value">{{
                                                                    choice.display_name
                                                                    }}</option>
                                                            </select>
                                                            <div class="invalid-feedback">{{
                                                            form_errors?.marital_status?.[0]
                                                            }}</div>
                                                        </div>
                                                        <div class="col-6 mb-3">
                                                            <label class="form-label">الجنسية</label>
                                                            <select class="form-control"
                                                                :class="form_errors?.nationality ? 'is-invalid' : ''"
                                                                v-model="form.nationality">
                                                                <option value="" disabled hidden>الجنسية ..</option>
                                                                <option v-for="choice in nationality_choices"
                                                                    :value="choice.value" :key="choice.value">{{
                                                                    choice.display_name
                                                                    }}</option>
                                                            </select>
                                                            <div class="invalid-feedback">{{
                                                            form_errors?.nationality?.[0]
                                                            }}</div>
                                                        </div>
                                                        <div class="col-6 mb-3">
                                                            <label class="form-label">المهنة</label>
                                                            <input class="form-control"
                                                                :class="form_errors?.occupation ? 'is-invalid' : ''"
                                                                v-model="form.occupation" placeholder="المهنة" />
                                                            <div class="invalid-feedback">{{
                                                            form_errors?.occupation?.[0]
                                                            }}</div>
                                                        </div>
                                                        <div class="col-6 mb-3">
                                                            <label class="form-label">رقم الهاتف</label>
                                                            <input class="form-control"
                                                                :class="form_errors?.mobile ? 'is-invalid' : ''"
                                                                v-model="form.mobile" placeholder="رقم الهاتف" />
                                                            <div class="invalid-feedback">{{
                                                            form_errors?.mobile?.[0]
                                                            }}</div>
                                                        </div>
                                                        <div class="col-12">
                                                            <div class="form-label">الصورة الشخصية للعميل</div>
                                                            <input ref="file" type="file" class="form-control"
                                                                :class="form_errors.photo ? 'is-invalid' : ''"
                                                                @change="editImage" accept="image/*">
                                                            <div class="invalid-feedback">{{ form_errors.photo?.[0] }}
                                                            </div>
                                                            <a v-if="form.photo && !form.photo?.name" :href="form.photo"
                                                                target="_blank">{{ form.photo }}</a>

                                                        </div>

                                                    </div>
                                                </fieldset>

                                                <label class="form-label">جواز العميل</label>
                                                <fieldset class="form-fieldset col-12 mb-4">
                                                    <div class="row">
                                                        <div class="col-12 col-lg-6 mb-3">
                                                            <label class="form-label">رقم الجواز</label>
                                                            <input class="form-control"
                                                                :class="form_errors?.passport_no ? 'is-invalid' : ''"
                                                                v-model="form.passport_no" placeholder="رقم الجواز" />
                                                            <div class="invalid-feedback">{{
                                                            form_errors?.passport_no?.[0]
                                                            }}
                                                            </div>
                                                        </div>
                                                        <div class="col-12 col-lg-6 mb-3">
                                                            <label class="form-label">مكان الإصدار</label>
                                                            <select class="form-control"
                                                                :class="form_errors?.place_of_issue ? 'is-invalid' : ''"
                                                                v-model="form.place_of_issue">
                                                                <option value="" disabled hidden>مكان الإصدار ..
                                                                </option>
                                                                <option v-for="choice in place_of_issue_choices"
                                                                    :value="choice.value" :key="choice.value">{{
                                                                    choice.display_name
                                                                    }}</option>
                                                            </select>
                                                            <div class="invalid-feedback">{{
                                                            form_errors?.place_of_issue?.[0]
                                                            }}</div>
                                                        </div>
                                                        <div class="col-12 mb-3">
                                                            <label class="form-label">تاريخ الإصدار</label>
                                                            <input type="date" class="form-control"
                                                                :class="form_errors?.date_of_issue ? 'is-invalid' : ''"
                                                                v-model="form.date_of_issue" />
                                                            <div class="invalid-feedback">{{
                                                            form_errors?.date_of_issue?.[0]
                                                            }}
                                                            </div>
                                                        </div>
                                                    </div>
                                                </fieldset>
                                            </template>
                                            <label class="form-label">الفحـص الطــبي الـعـام</label>
                                            <fieldset class="form-fieldset col-12">
                                                <div class="row">
                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label">العين اليمنى</label>
                                                        <select class="form-control"
                                                            :class="form_errors.right_eye ? 'is-invalid' : ''"
                                                            v-model="form.right_eye">
                                                            <option value='0'>طبيعي</option>
                                                            <option value='1'>غير طبيغي</option>

                                                        </select>
                                                        <div class="invalid-feedback">{{ form_errors.right_eye?.[0] }}
                                                        </div>
                                                    </div>
                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label">العين اليسرى</label>
                                                        <select class="form-control"
                                                            :class="form_errors.left_eye ? 'is-invalid' : ''"
                                                            v-model="form.left_eye">
                                                            <option value='0'>طبيعي</option>
                                                            <option value='1'>غير طبيغي</option>

                                                        </select>
                                                        <div class="invalid-feedback">{{ form_errors.left_eye?.[0] }}
                                                        </div>
                                                    </div>
                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label">امراض العيون الأخرى </label>
                                                        <input class="form-control"
                                                            :class="form_errors.other_eyes_illnesses ? 'is-invalid' : ''"
                                                            v-model="form.other_eyes_illnesses" />

                                                        <div class="invalid-feedback">{{
                                                        form_errors.other_eyes_illnesses?.[0]
                                                        }}
                                                        </div>
                                                    </div>

                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label"> السمع</label>
                                                        <select class="form-control"
                                                            :class="form_errors.hearing ? 'is-invalid' : ''"
                                                            v-model="form.hearing">
                                                            <option value='0'>طبيعي</option>
                                                            <option value='1'>غير طبيغي</option>

                                                        </select>
                                                        <div class="invalid-feedback">{{ form_errors.hearing?.[0] }}
                                                        </div>
                                                    </div>
                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label"> أشعة الصدر C.X.R </label>
                                                        <select class="form-control"
                                                            :class="form_errors.chest_xray ? 'is-invalid' : ''"
                                                            v-model="form.chest_xray">
                                                            <option value='0'>طبيعي</option>
                                                            <option value='1'>غير طبيغي</option>

                                                        </select>
                                                        <div class="invalid-feedback">{{ form_errors.chest_xray?.[0] }}
                                                        </div>
                                                    </div>
                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label"> تخطيط القلب ECG </label>
                                                        <select class="form-control"
                                                            :class="form_errors.ecg ? 'is-invalid' : ''"
                                                            v-model="form.ecg">
                                                            <option value='0'>طبيعي</option>
                                                            <option value='1'>غير طبيغي</option>

                                                        </select>
                                                        <div class="invalid-feedback">{{ form_errors.ecg?.[0] }}
                                                        </div>
                                                    </div>
                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label"> السمع</label>
                                                        <select class="form-control"
                                                            :class="form_errors.hearing ? 'is-invalid' : ''"
                                                            v-model="form.hearing">
                                                            <option value='0'>طبيعي</option>
                                                            <option value='1'>غير طبيغي</option>

                                                        </select>
                                                        <div class="invalid-feedback">{{ form_errors.hearing?.[0] }}
                                                        </div>
                                                    </div>
                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label"> الفحص السريري للرئتين</label>
                                                        <select class="form-control"
                                                            :class="form_errors.clinical_examination_of_lungs ? 'is-invalid' : ''"
                                                            v-model="form.clinical_examination_of_lungs">
                                                            <option value='0'>طبيعي</option>
                                                            <option value='1'>غير طبيغي</option>

                                                        </select>
                                                        <div class="invalid-feedback">{{
                                                        form_errors.clinical_examination_of_lungs?.[0]
                                                        }}
                                                        </div>
                                                    </div>
                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label"> الفحص السريري للبطن</label>
                                                        <select class="form-control"
                                                            :class="form_errors.abdominal_clinical_examination ? 'is-invalid' : ''"
                                                            v-model="form.abdominal_clinical_examination">
                                                            <option value='0'>طبيعي</option>
                                                            <option value='1'>غير طبيغي</option>

                                                        </select>
                                                        <div class="invalid-feedback">{{
                                                        form_errors.abdominal_clinical_examination?.[0]
                                                        }}
                                                        </div>
                                                    </div>
                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label"> الفحص السريري للأطراف</label>
                                                        <select class="form-control"
                                                            :class="form_errors.clinical_examination_of_limbs ? 'is-invalid' : ''"
                                                            v-model="form.clinical_examination_of_limbs">
                                                            <option value='0'>طبيعي</option>
                                                            <option value='1'>غير طبيغي</option>

                                                        </select>
                                                        <div class="invalid-feedback">{{
                                                        form_errors.clinical_examination_of_limbs?.[0]
                                                        }}
                                                        </div>
                                                    </div>
                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label"> الفحص السريري للجلد</label>
                                                        <select class="form-control"
                                                            :class="form_errors.clinical_examination_of_skin ? 'is-invalid' : ''"
                                                            v-model="form.clinical_examination_of_skin">
                                                            <option value='0'>طبيعي</option>
                                                            <option value='1'>غير طبيغي</option>

                                                        </select>
                                                        <div class="invalid-feedback">{{
                                                        form_errors.clinical_examination_of_skin?.[0]
                                                        }}
                                                        </div>
                                                    </div>

                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label">طول العميل</label>
                                                        <div class="input-group mb-2">
                                                            <input class="form-control"
                                                                :class="form_errors.height ? 'is-invalid' : ''"
                                                                v-model="form.height" />
                                                            <span class="input-group-text">
                                                                سنتيمتر
                                                            </span>
                                                            <div class="invalid-feedback">{{ form_errors.height?.[0] }}
                                                            </div>
                                                        </div>
                                                    </div>

                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label">ضغط الدم</label>
                                                        <div class="input-group mb-2">
                                                            <input class="form-control"
                                                                :class="form_errors.blood_pressure ? 'is-invalid' : ''"
                                                                v-model="form.blood_pressure" />
                                                            <span class="input-group-text">
                                                                ملم زئبقي
                                                            </span>
                                                            <div class="invalid-feedback">{{
                                                            form_errors.blood_pressure?.[0]
                                                            }}</div>
                                                        </div>
                                                    </div>
                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label">ملاحظة</label>
                                                        <textarea class="form-control"
                                                            :class="form_errors.general_examination_notes ? 'is-invalid' : ''"
                                                            v-model="form.general_examination_notes" />

                                                        <div class="invalid-feedback">{{
                                                        form_errors.general_examination_notes?.[0]
                                                        }}</div>
                                                    </div>
                                                </div>
                                            </fieldset>

                                        </div>
                                        <div class="col-12 col-lg-6">
                                            <fieldset class="fieldset col-12">
                                                <div class="col-12 col-lg12 mb-4">
                                                    <label class="form-label">تاريخ الفحص</label>
                                                    <input type="date" class="form-control"
                                                        :class="form_errors.report_date ? 'is-invalid' : ''"
                                                        v-model="form.report_date" />
                                                    <div class="invalid-feedback">{{ form_errors.report_date?.[0] }}
                                                    </div>
                                                </div>

                                            </fieldset>
                                            <label class="form-label">التاريخ المرضي لأي أمراض سابقة</label>
                                            <fieldset class="form-fieldset col-12">
                                                <div class="row">
                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label">الحساسية والربو</label>
                                                        <input type="checkbox" class="form-check-input form-control"
                                                            :class="form_errors.history_of_respiratory_diseases ? 'is-invalid' : ''"
                                                            v-model="form.history_of_respiratory_diseases" />
                                                        <div class="invalid-feedback">{{
                                                        form_errors.history_of_respiratory_diseases
                                                        }}
                                                        </div>
                                                    </div>
                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label">الأمراض النفسية والعصبية</label>
                                                        <input type="checkbox" class="form-check-input form-control"
                                                            :class="form_errors.mental_illnesses ? 'is-invalid' : ''"
                                                            v-model="form.mental_illnesses" />
                                                        <div class="invalid-feedback">{{
                                                        form_errors.mental_illnesses?.[0]
                                                        }}
                                                        </div>
                                                    </div>
                                                </div>
                                            </fieldset>

                                            <label class="form-label">الفحوصات المخبـريـة</label>
                                            <fieldset class="form-fieldset col-12">
                                                <div class="row">
                                                    <div class="col-12 col-lg-12 mb-4">
                                                        <label class="form-label">فحص البول العام </label>
                                                        <select class="form-control"
                                                            :class="form_errors.general_urine_examination ? 'is-invalid' : ''"
                                                            v-model="form.general_urine_examination">
                                                            <option value='0'>طبيعي</option>
                                                            <option value='1'>غير طبيغي</option>

                                                        </select>
                                                        <div class="invalid-feedback">{{
                                                        form_errors.general_urine_examination?.[0]
                                                        }}
                                                        </div>
                                                    </div>
                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label"> Sugar </label>
                                                        <input class="form-control"
                                                            :class="form_errors.sugar ? 'is-invalid' : ''"
                                                            v-model="form.sugar" />
                                                        <div class="invalid-feedback">{{ form_errors.sugar?.[0] }}</div>
                                                    </div>
                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label"> Albumin </label>
                                                        <input class="form-control"
                                                            :class="form_errors.albumin ? 'is-invalid' : ''"
                                                            v-model="form.albumin" />
                                                        <div class="invalid-feedback">{{ form_errors.albumin?.[0] }}
                                                        </div>
                                                    </div>

                                                    <div class="col-12 col-lg-12 mb-4">
                                                        <label class="form-label"> فحص البراز العام</label>
                                                        <select class="form-control"
                                                            :class="form_errors.general_stool_examination ? 'is-invalid' : ''"
                                                            v-model="form.general_stool_examination">
                                                            <option value='0'>طبيعي</option>
                                                            <option value='1'>غير طبيغي</option>

                                                        </select>
                                                        <div class="invalid-feedback">{{
                                                        form_errors.general_stool_examination?.[0]
                                                        }}
                                                        </div>
                                                    </div>
                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label"> Worms </label>
                                                        <input class="form-control"
                                                            :class="form_errors.worms ? 'is-invalid' : ''"
                                                            v-model="form.worms" />
                                                        <div class="invalid-feedback">{{ form_errors.worms?.[0] }}</div>
                                                    </div>
                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label"> Bacteria </label>
                                                        <input class="form-control"
                                                            :class="form_errors.bacteria ? 'is-invalid' : ''"
                                                            v-model="form.bacteria" />
                                                        <div class="invalid-feedback">{{ form_errors.bacteria?.[0] }}
                                                        </div>
                                                    </div>
                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label"> V.Cholera </label>
                                                        <input class="form-control"
                                                            :class="form_errors.v_cholera ? 'is-invalid' : ''"
                                                            v-model="form.v_cholera" />
                                                        <div class="invalid-feedback">{{ form_errors.v_cholera?.[0] }}
                                                        </div>
                                                    </div>
                                                    <hr />
                                                    <br />
                                                    <div class="col-12 col-lg-12 mb-4">
                                                        <label class="form-label"> فحص الإيدز</label>
                                                        <select class="form-control"
                                                            :class="form_errors.hiv ? 'is-invalid' : ''"
                                                            v-model="form.hiv">
                                                            <option value='0'>سلبي</option>
                                                            <option value='1'>ايجابي</option>

                                                        </select>
                                                        <div class="invalid-feedback">{{ form_errors.hiv?.[0] }}
                                                        </div>
                                                    </div>
                                                    <div class="col-12 col-lg-12 mb-4">
                                                        <label class="form-label"> التهاب الكبد الفيروسي ب </label>
                                                        <select class="form-control"
                                                            :class="form_errors.hbsag ? 'is-invalid' : ''"
                                                            v-model="form.hbsag">
                                                            <option value='0'>سلبي</option>
                                                            <option value='1'>ايجابي</option>

                                                        </select>
                                                        <div class="invalid-feedback">{{ form_errors.hbsag?.[0] }}
                                                        </div>
                                                    </div>
                                                    <div class="col-12 col-lg-12 mb-4">
                                                        <label class="form-label"> التهاب الكبد الفيروسي ج </label>
                                                        <select class="form-control"
                                                            :class="form_errors.hcv ? 'is-invalid' : ''"
                                                            v-model="form.hcv">
                                                            <option value='0'>سلبي</option>
                                                            <option value='1'>ايجابي</option>

                                                        </select>
                                                        <div class="invalid-feedback">{{ form_errors.hcv?.[0] }}
                                                        </div>
                                                    </div>
                                                    <div class="col-12 col-lg-12 mb-4">
                                                        <label class="form-label"> الالتهابات التناسلية/ السفلس</label>
                                                        <select class="form-control"
                                                            :class="form_errors.vdrl ? 'is-invalid' : ''"
                                                            v-model="form.vdrl">
                                                            <option value='0'>سلبي</option>
                                                            <option value='1'>ايجابي</option>

                                                        </select>
                                                        <div class="invalid-feedback">{{ form_errors.vdrl?.[0] }}
                                                        </div>
                                                    </div>
                                                    <div class="col-12 col-lg-12 mb-4">
                                                        <label class="form-label">فحص الملاريا</label>
                                                        <select class="form-control"
                                                            :class="form_errors.mps ? 'is-invalid' : ''"
                                                            v-model="form.mps">
                                                            <option value='0'>سلبي</option>
                                                            <option value='1'>ايجابي</option>

                                                        </select>
                                                        <div class="invalid-feedback">{{ form_errors.mps?.[0] }}
                                                        </div>
                                                    </div>

                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label">نسبة السكر في الدم (Bl. Sugar)</label>
                                                        <div class="input-group mb-2">
                                                            <input class="form-control"
                                                                :class="form_errors.b_sugar ? 'is-invalid' : ''"
                                                                v-model="form.b_sugar" />
                                                            <span class="input-group-text">
                                                                mg/dl
                                                            </span>
                                                            <div class="invalid-feedback">{{ form_errors.b_sugar?.[0] }}
                                                            </div>
                                                        </div>
                                                    </div>
                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label">نسبة اليوريا في الدم (B. Urea)</label>
                                                        <div class="input-group mb-2">
                                                            <input class="form-control"
                                                                :class="form_errors.b_urea ? 'is-invalid' : ''"
                                                                v-model="form.b_urea" />
                                                            <span class="input-group-text">
                                                                mg/dl
                                                            </span>
                                                            <div class="invalid-feedback">{{ form_errors.b_urea?.[0] }}
                                                            </div>
                                                        </div>
                                                    </div>
                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label">نسبة الصفراء في الدم (TBS)</label>
                                                        <div class="input-group mb-2">
                                                            <input class="form-control"
                                                                :class="form_errors.tbs ? 'is-invalid' : ''"
                                                                v-model="form.tbs" />
                                                            <span class="input-group-text">
                                                                mg/dl
                                                            </span>
                                                            <div class="invalid-feedback">{{ form_errors.tbs?.[0] }}
                                                            </div>
                                                        </div>
                                                    </div>

                                                    <div class="col-12 col-lg-6 mb-4">
                                                        <label class="form-label">ملاحظة</label>
                                                        <textarea class="form-control"
                                                            :class="form_errors.lab_tests_notes ? 'is-invalid' : ''"
                                                            v-model="form.lab_tests_notes" />

                                                        <div class="invalid-feedback">{{
                                                        form_errors.lab_tests_notes?.[0]
                                                        }}</div>
                                                    </div>
                                                    <div class="col-12 col-lg-12 mb-4">
                                                        <label class="form-label">النتيجة </label>
                                                        <select class="form-control"
                                                            :class="form_errors.result ? 'is-invalid' : ''"
                                                            v-model="form.result">
                                                            <option value='0'>لائق</option>
                                                            <option value='1'>فير لائق</option>

                                                        </select>
                                                        <div class="invalid-feedback">{{ form_errors.result?.[0] }}
                                                        </div>
                                                    </div>
                                                    <hr />
                                                    <br />
                                                    <div class="col-12 col-lg-12 mb-4">
                                                        <label class="form-label">الدكتور</label>
                                                        <div class="input-group mb-2">
                                                            <select class="form-control"
                                                                :class="form_errors.report_doctor ? 'is-invalid' : ''"
                                                                v-model="form.report_doctor" placeholder="الدكتور ..">
                                                                <option value="" disabled hidden>الدكتور ..</option>
                                                                <option v-for="choice in report_doctor_choices"
                                                                    :value="choice.id" :key="choice.id">{{ choice.name
                                                                    }}</option>
                                                            </select>
                                                            <div class="invalid-feedback">{{
                                                            form_errors.report_doctor?.[0]
                                                            }}</div>

                                                        </div>
                                                    </div>

                                                    <div class="col-12">
                                                        <div class="form-label">ارفاق ملف</div>
                                                        <input ref="attachmentFile" type="file" class="form-control"
                                                            :class="form_errors.attachment ? 'is-invalid' : ''"
                                                            @change="editAttachment">
                                                        <div class="invalid-feedback">{{ form_errors.attachment?.[0] }}
                                                        </div>
                                                        <a v-if="form.attachment && !form.attachment?.name"
                                                            :href="form.attachment" target="_blank">{{ form.attachment
                                                            }}</a>

                                                    </div>
                                                </div>
                                            </fieldset>


                                        </div>
                                    </div>


                                </div>

                                <div class="card-footer text-end">
                                    <div class="d-flex order-reversed">
                                        <!-- <a href="#" class="btn btn-link">إلغاء</a> -->
                                        <button type="submit" class="btn btn-primary ms-auto">حفظ </button>
                                    </div>
                                </div>
                            </form>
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

import * as utilis from '@/script.js';


export default {
    components: {
        FooterBar,
        SideBar,
    },
    data() {
        return {
            form: {
                report_client: '',
                name: '',
                mobile: '',
                age: '',
                passport_no: '',
                date_of_issue: null,
                place_of_issue: '',
                nationality: '',
                marital_status: '',
                occupation: '',
                photo: null,

                attachment: null,
                id: '',
                report_uid: '',
                report_doctor: '',
                report_date: null,
                blood_pressure: '',

                b_sugar: '',
                b_urea: "",
                tbs: "",
                height: "",

                history_of_respiratory_diseases: 0,
                mental_illnesses: 0,
                right_eye: 0,
                left_eye: 0,
                other_eyes_illnesses: '',
                hearing: 0,
                chest_xray: 0,
                ecg: 0,
                clinical_examination_of_lungs: 0,
                abdominal_clinical_examination: 0,
                clinical_examination_of_limbs: 0,
                clinical_examination_of_skin: 0,
                general_examination_notes: '',

                general_urine_examination: 0,
                sugar: '',
                albumin: '',
                general_stool_examination: 0,
                worms: '',
                bacteria: '',
                v_cholera: '',

                hiv: 0,
                hbsag: 0,
                hcv: 0,
                vdrl: 0,

                lab_tests_notes: '',
                result: 0,

                moderation_status: '',


            },
            nationality_choices: [],
            marital_status_choices: [],
            report_doctor_choices: [],
            place_of_issue_choices: [],

            report_client_name: '',
            msg: '',
            form_errors: {},

            post_method: this.axios.post,
            url: `/api/report/`,
        }
    },

    methods: {
        editImage() {
            this.form.photo = this.$refs.file.files[0];
            console.log(this.form.photo);

        },
        editAttachment() {
            this.form.attachment = this.$refs.attachmentFile.files[0];
            console.log(this.form.attachment);

        },
        async submitForm() {
            const headers = { 'Content-Type': 'multipart/form-data' };
            if (this.form?.date_of_issue) this.form.date_of_issue = utilis.removeTime(this.form.date_of_issue);
            if (this.form.report_date) this.form.report_date = utilis.removeTime(this.form.report_date);
            if (!this.form.photo?.name) delete this.form.photo;
            if (!this.form.attachment?.name) delete this.form.attachment;


            await this.post_method(this.url, this.form, { headers }).then(() => {
                //Perform Success Action
                if (this.$store.getters.getHttpError) {
                    let error_obj = this.$store.getters.getHttpError
                    this.msg = error_obj.message;
                    if (error_obj.response.data) this.form_errors = error_obj.response.data;

                }

                else this.$router.replace('/report/');
            });


        },
        async getData() {

            const response = await this.axios.options('/api/client/');
            const doctors_response = await this.axios.get('/api/doctor-list/');
            // set the data returned as tasks
            if (response) {
                this.nationality_choices = response.data.actions.POST.nationality.choices;
                this.marital_status_choices = response.data.actions.POST.marital_status.choices;
                this.report_doctor_choices = doctors_response.data;
                this.place_of_issue_choices = response.data.actions.POST.place_of_issue.choices;
            }
            if (this.form.id) {
                const response = await this.axios.get(`/api/report/${this.form.id}/`);
                // set the data returned as tasks
                if (response) {
                    this.form = response.data;
                    this.report_client_name = this.form.name;
                }
                delete this.form.report_client;

                this.post_method = this.axios.put;
                this.url = `/api/report/${this.form.report_uid}/`;
            }
            else if (this.form.report_client) {
                const response = await this.axios.get(`/api/client/${this.form.report_client}/`);
                // set the data returned as tasks
                if (response) {
                    this.report_client_name = response.data.name;

                    this.form.age = response.data.age;
                    this.form.mobile = response.data.mobile;
                    this.form.name = response.data.name;
                    this.form.passport_no = response.data.passport_no;
                    this.form.date_of_issue = response.data.date_of_issue;
                    this.form.place_of_issue = response.data.place_of_issue;
                    this.form.nationality = response.data.nationality;
                    this.form.marital_status = response.data.marital_status;
                    this.form.occupation = response.data.occupation;
                }
                this.form.report_client_id = this.form.report_client;
                this.post_method = this.axios.post;
                this.url = `/api/report/`;

            }
            if (this.$store.getters.getHttpError) this.msg = this.$store.getters.getHttpError.message;

        },
    },

    async created() {
        this.form.id = this.$route.params.id;
        this.form.report_client = this.$route.params.client_id
        this.getData();
        // Object.assign(this.form_errors, this.form);


    },
}
</script>
