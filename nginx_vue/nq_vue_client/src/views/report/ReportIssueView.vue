<template>
<body class="A4">
        <div v-if="!issue.status" class="noprint" style="position: fixed; top:0; left: 0; background-color: yellow; width: 100%; height: 50px; z-index: 9999; text-align: center; font-size: xx-large">تنبيه: هذا التقرير ملغي</div>
		<!-- "padding-**mm" is optional: you can set 10, 15, 20 or 25 -->
		<section class="sheet padding-10mm">
			<article style="padding-top: 35mm;">
				<h2 style="font-size: 20pt; margin: 0; text-align: center">تقرير طبي</h2>
				<hr />
				<table style="width: 100%;">
					<tr>
						<td class="text-bold nowrap font-16">الاسم: {{ issue.client.name }}</td>
						<td class="text-bold font-16">تاريخ الميلاد: {{ issue.client.dob }}</td>
						<td rowspan="4">
							<!-- <img src="./static/avatars/010m.jpg" style="max-width: 3.8cm; max-height: 5.7cm; border: 2pt solid black; vertical-align: middle" /> -->
							<img :src="issue.client.photo"  style="max-width: 3.8cm; max-height: 5.7cm; border: 2pt solid black; vertical-align: middle"/>

						</td>
						
						<td rowspan="4" align="left">
												
							<table style="border:3pt solid #000; margin: 0; font-family: 'Arial'">
								<tr>
									<td style="padding: 0">
										<p style="font-size: 10pt; margin: 0" class="nowrap dir-ltr text-bold">
										SABERTESTS.COM
										<br />
										ID: {{ get_issue_uid(issue_uid) }}
										</p>
									</td>
								</tr>
								<tr>
									<td style="padding: 0">
										<p style="font-size: 10pt; margin: 0" class="nowrap dir-ltr text-bold">
										PIN: {{ pin }}
										</p>
									</td>
								</tr>
								<tr>
									<td style="padding: 0; text-align: center">
										<img :src="issue.qr_code" style="max-width: 2.5cm; max-height: 2.5cm;" />
										<!-- <img src="/static/qr-code.svg" style="max-width: 2.5cm; max-height: 2.5cm;" /> -->


									</td>
								</tr>
							</table>
						</td>
						
					</tr>
					<tr>
						<td class="text-bold font-14 nowrap">الجنسية: {{ choices.nationality[issue.client.nationality] }}</td>
						<td class="text-bold font-14 nowrap">رقم الجواز: {{ issue.client.passport_no }}</td>
						<td class="text-bold"></td>
					</tr>
					<tr>
						<td class="text-bold font-14 nowrap">الحالة الاجتماعية: {{ choices.marital_status[issue.client.marital_status] }}</td>
						<td class="text-bold font-14 nowrap">مكان إصدار الجواز: {{ choices.place_of_issue[issue.client.place_of_issue] }}</td>
						<td></td>
					</tr>
					<tr>
						<td class="text-bold font-14 nowrap">المهنة: {{ issue.client.occupation }}</td>

						<td class="text-bold font-14 nowrap">تاريخ إصدار الجواز: {{ issue.client.date_of_issue }}</td>
						<td></td>
						<td></td>
					</tr>
					<tr>
						<td class="text-bold font-14 nowrap">رقم الطلب: {{ issue.client.application_no }}</td>
					</tr>
					<tr>
						<td class="text-bold font-14 nowrap"> اسم المكتب: {{ issue.client.office_name }}</td>
						<td class="text-bold font-14 nowrap">رقم الخطاب: {{ issue.client.letter_no }}</td>
						<td class="text-bold font-14 nowrap">تاريخ الخطاب: {{ issue.client.letter_date }}</td>

					</tr>
				</table>
				<hr />
				<table style="width: 100%">
					<tr>
						<td style="width: 50%">التاريخ المرضي لأي أمراض سابقة مثل: 1.الحساسية والربو 
						<template v-if="issue.report_data.history_of_respiratory_diseases">&#9745;</template>
						<template v-else>&#9634;</template>
						</td>
						<td style="width: 50%">2. الأمراض النفسية والعصبية كالصرع والاكتئاب وغيرها 
						<template v-if="issue.report_data.mental_illnesses">&#9745;</template>
						<template v-else>&#9634;</template>						
						</td>
					</tr>
				</table>
				
				<table class="report-details-table" border="1" cellspacing="0" cellpadding="0" style="width: 100%;">
					<tbody>
						<tr>
							<td colspan="3" style="width: 45%;" class="subtitle center-text">الفحـص الطــبي الـعـام</td>
							<td colspan="4" style="" class="subtitle center-text">الفحوصات المخبـريـة</td>
						</tr>
						<tr>
							<td rowspan="2" class="center-text">
								قـوة الإبـــصـار
							</td>
							<td colspan="2" class="nowrap">
								العين اليمنى: {{ choices.normality[issue.report_data.right_eye] }}
							</td>
							<td colspan="2" rowspan="2" class="bl-0 align-top nowrap" style="">
								فحص البول العام: {{ choices.normality[issue.report_data.general_urine_examination] }}
							</td>
							<td colspan="2" rowspan="2" class="br-0 left-text nowrap align-top" style="">
								<span class="english-font">General urine examination: {{ get_normality_en(issue.report_data.general_urine_examination) }}</span>
								<br />
								<span class="english-font">Sugar: {{ issue.report_data.sugar || 'nil' }}</span>
								<br />
								<span class="english-font">Albumin: {{ issue.report_data.albumin || 'nil' }}</span>
							</td>
						</tr>
						<tr>
							<td colspan="2" class="nowrap">
								العين اليسرى: {{ choices.normality[issue.report_data.left_eye] }}
							</td>
						</tr>
						<tr>
							<td>
								أمراض العيون الأخرى: {{ issue.report_data.other_eyes_illnesses }}
							</td>
							<td colspan="2">
								
							</td>
							<td colspan="2" rowspan="3" class="bl-0 align-top nowrap">
								فحص البراز العام: {{ choices.normality[issue.report_data.general_stool_examination] }}
							</td>
							<td colspan="2" rowspan="3" class="br-0 align-top left-text nowrap">
								<span class="english-font">General stool examination: {{ get_normality_en(issue.report_data.general_stool_examination) }}</span>
								<br />
								<span class="english-font">Worms: {{ issue.report_data.worms || 'nil' }}</span>
								<br />
								<span class="english-font">Bacteria: {{ issue.report_data.bacteria || 'nil' }}</span>
								<br />
								<span class="english-font">V.Cholera: {{ issue.report_data.v_cholera || 'nil' }}</span>
							</td>
						</tr>
						<tr>
							<td style="" class="subtitle center-text">
								نـــوع الفحـص
							</td>
							<td style="width: 10%" class="subtitle center-text">
								طبيعي
							</td>
							<td style="width: 10%" class="subtitle center-text">
								غير طبيعي
							</td>
						</tr>
						<tr>
							<td>
								قوة السمع
							</td>
							<td>
								<template v-if="!issue.report_data.hearing">&#10004;</template>
							</td>
							<td>
								<template v-if="issue.report_data.hearing">&#10004;</template>
							</td>
						</tr>
						<tr>
							<td class="nowrap right-text">
								أشعة الصدر <span class="dir-ltr english-font">C.X.R</span>
							</td>
							<td>
								<template v-if="!issue.report_data.chest_xray">&#10004;</template>
							</td>
							<td>
								<template v-if="issue.report_data.chest_xray">&#10004;</template>
							</td>
							<td colspan="4" class="subtitle center-text">
								فحوصات الدم ومصل الدم <span class="english-font">Blood &amp; Plasma Tests</span>
							</td>
						</tr>
						<tr style="">
							<td>
								تخطيط القلب <span class="english-font">ECG</span>
							</td>
							<td>
								<template v-if="!issue.report_data.ecg">&#10004;</template>
							</td>
							<td>
								<template v-if="issue.report_data.ecg">&#10004;</template>
							</td>
							<td>
								فحص الإيدز
							</td>
							<td class="nowrap center-text dir-ltr english-font" style="width: 20pt">
								Positive 
								<template v-if="issue.report_data.hiv">&#9745;</template>
								<template v-else>&#9634;</template>
							</td>
							<td class="nowrap center-text dir-ltr english-font" style="width: 20pt">
								Negative
								<template v-if="!issue.report_data.hiv">&#9745;</template>
								<template v-else>&#9634;</template>
							</td>
							<td colspan="1" class="left-text br-0 dir-ltr english-font">
								H.I.V
							</td>
						</tr>
						<tr>
							<td class="nowrap right-text">
								الفحص السريري للرئتين
							</td>
							<td>
								<template v-if="!issue.report_data.clinical_examination_of_lungs">&#10004;</template>
							</td>
							<td>
								<template v-if="issue.report_data.clinical_examination_of_lungs">&#10004;</template>
							</td>
							<td class="nowrap right-text">
								التهاب الكبد الفيروسي ب
							</td>
							<td class="nowrap center-text dir-ltr english-font" style="width: 20pt">
								Positive 
								<template v-if="issue.report_data.hbsag">&#9745;</template>
								<template v-else>&#9634;</template>
							</td>
							<td class="nowrap center-text dir-ltr english-font" style="width: 20pt">
								Negative
								<template v-if="!issue.report_data.hbsag">&#9745;</template>
								<template v-else>&#9634;</template>
							</td>
							<td colspan="1" class="left-text br-0 dir-ltr english-font">
								H.B.S.Ag
							</td>
						</tr>
						<tr>
							<td>
								الفحص السريري للبطن
							</td>
							<td>
								<template v-if="!issue.report_data.abdominal_clinical_examination">&#10004;</template>
							</td>
							<td>
								<template v-if="issue.report_data.abdominal_clinical_examination">&#10004;</template>
							</td>
							<td class="nowrap right-text">
								التهاب الكبد الفيروسي ج
							</td>
							<td class="nowrap center-text dir-ltr english-font" style="width: 20pt">
								Positive 
								<template v-if="issue.report_data.hcv">&#9745;</template>
								<template v-else>&#9634;</template>
							</td>
							<td class="nowrap center-text dir-ltr english-font" style="width: 20pt">
								Negative
								<template v-if="!issue.report_data.hcv">&#9745;</template>
								<template v-else>&#9634;</template>
							</td>
							<td colspan="1" class="left-text br-0 dir-ltr english-font">
								H.C.V.
							</td>
						</tr>
						<tr>
							<td class="nowrap right-text">
								الفحص السريري للأطراف
							</td>
							<td>
								<template v-if="!issue.report_data.clinical_examination_of_limbs">&#10004;</template>
							</td>
							<td>
								<template v-if="issue.report_data.clinical_examination_of_limbs">&#10004;</template>
							</td>
							<td class="nowrap right-text">
								الالتهابات التناسلية/ السفلس
							</td>
							<td class="nowrap center-text dir-ltr english-font" style="width: 20pt">
								Positive 
								<template v-if="issue.report_data.vdrl">&#9745;</template>
								<template v-else>&#9634;</template>
							</td>
							<td class="nowrap center-text dir-ltr english-font" style="width: 20pt">
								Negative
								<template v-if="!issue.report_data.vdrl">&#9745;</template>
								<template v-else>&#9634;</template>
							</td>
							<td colspan="1" class="left-text br-0 dir-ltr english-font">
								V.D.R.L.
							</td>
						</tr>
						<tr>
							<td class="nowrap right-text">
								الفحص السريري للجلد
							</td>
							<td>
								<template v-if="!issue.report_data.clinical_examination_of_skin">&#10004;</template>
							</td>
							<td>
								<template v-if="issue.report_data.clinical_examination_of_skin">&#10004;</template>
							</td>
							<td>
								فحص الملاريا
							</td>
							<td class="nowrap center-text dir-ltr english-font" style="width: 20pt">
								Positive 
								<template v-if="issue.report_data.mps">&#9745;</template>
								<template v-else>&#9634;</template>
							</td>
							<td class="nowrap center-text dir-ltr english-font" style="width: 20pt">
								Negative
								<template v-if="!issue.report_data.mps">&#9745;</template>
								<template v-else>&#9634;</template>
							</td>
							<td colspan="1" class="left-text br-0 dir-ltr english-font">
								M.P.S
							</td>
						</tr>
						<tr>
							<td>
								الطول
							</td>
							<td colspan="2" class="center-text">
								{{ issue.report_data.height }} سنتيمتر
							</td>
							<td colspan="1" class="nowrap bl-0">
								نسبة السكر في الدم:
							</td>
							<td colspan="2" class="bl-0 br-0 dir-ltr english-font center-text">
								{{ issue.report_data.b_sugar }} mg/dl
							</td>
							<td colspan="1" class="left-text br-0 dir-ltr english-font">
								Bl. sugar:
							</td>
						</tr>
						<tr>
							<td colspan="3">
								
							</td>
							<td colspan="1" class="nowrap bl-0">
								نسبة اليوريا في الدم:
							</td>
							<td colspan="2" class="bl-0 br-0 dir-ltr english-font center-text">
								{{ issue.report_data.b_urea}} mg/dl
							</td>
							<td colspan="1" class="left-text br-0 dir-ltr english-font">
								B. Urea:
							</td>
						</tr>
						<tr>
							<td colspan="3">ضـغط الـدم: {{ issue.report_data.blood_pressure }} ملم زئبقي</td>
							<td colspan="1" class="bl-0">
								نسبة الصفراء في الدم
							</td>
							<td colspan="2" class="bl-0 br-0 dir-ltr english-font center-text">
								{{ issue.report_data.tbs }} mg/dl								
							</td>
							<td colspan="1" class="left-text br-0 dir-ltr english-font">
								TBS:
							</td>
						</tr>
						<tr>
							<td colspan="3" rowspan="2">
								ملاحظة: {{ issue.report_data.general_examination_notes }}
							</td>
							
						</tr>
						<tr>
							<td colspan="4">
								ملاحظة: {{ issue.report_data.lab_tests_notes }}
							</td>
						</tr>
					</tbody>
				</table>
				
				<table style="width: 100%">
					<tr>
						<td class="subtitle" style="width: 15%">النـتـيـجــــة:</td>
						<td class="subtitle right-text" style="width: 10%">لائـــــــق</td>
						<td style="width: 10%;">
								<template v-if="!issue.report_data.result">&#9745;</template>
								<template v-else>&#9634;</template>
						</td>
						<td style=""></td>
						<td style=""></td>
						<td style=""></td>
					</tr>
					<tr>
						<td style=""></td>
						<td class="subtitle right-text" style="">غير لائق</td>
						<td style="width: 10%;">
								<template v-if="issue.report_data.result">&#9745;</template>
								<template v-else>&#9634;</template>
						</td>
						<td style=""></td>
						<td style=""></td>
						<td style=""></td>
					</tr>
				</table>
				<table style="width: 100%">
					<tr>
						<td style="width: 50%" class="subtitle center-text">
							رئيس قسم المختبر
						</td>
						<td style="width: 50%" class="subtitle center-text">
							{{ issue.doctor.first_name }} {{ issue.doctor.last_name }}
							<br />
							<!-- {{ issue.doctor.title }} -->
							دكتور
						</td>
					</tr>
				</table>
				
			</article>
		</section>
	</body>
</template>

<style v-if="$route.name === 'report_issue'" >
@page {
    size: A4
}

@page { margin: 0 }
body { margin: 0 }
.sheet {
  margin: 0;
  overflow: hidden;
  position: relative;
  box-sizing: border-box;
  page-break-after: always;
}

/** Paper sizes **/
body.A3           .sheet { width: 297mm; height: 419mm }
body.A3.landscape .sheet { width: 420mm; height: 296mm }
body.A4           .sheet { width: 210mm; height: 296mm }
body.A4.landscape .sheet { width: 297mm; height: 209mm }
body.A5           .sheet { width: 148mm; height: 209mm }
body.A5.landscape .sheet { width: 210mm; height: 147mm }

/** Padding area **/
.sheet.padding-10mm { padding: 10mm }
.sheet.padding-15mm { padding: 15mm }
.sheet.padding-20mm { padding: 20mm }
.sheet.padding-25mm { padding: 25mm }

/** For screen preview **/
@media screen {
  body.A4{ background: #e0e0e0 }
  .sheet {
    background: white;
    box-shadow: 0 .5mm 2mm rgba(0,0,0,.3);
    margin: 5mm;
  }
}

/** Fix for Chrome issue #273306 **/
@media print {
           body.A3.landscape { width: 420mm }
  body.A3, body.A4.landscape { width: 297mm }
  body.A4, body.A5.landscape { width: 210mm }
  body.A5                    { width: 148mm }
}
.A4 {
    /* display: flex; */
    justify-content: center;
    font-family: 'Traditional Arabic';
    font-weight: bold;
    font-size: 10pt;

}

.sheet {
   
    margin: 0 auto;
}

.A4 hr {
    margin: 0;
}

.center-text {
    text-align: center;
}

.report-details-table td{
    border-width: thin;
}
.left-text {
    text-align: left;
}

.right-text {
    text-align: right;
}

.align-top {
    vertical-align: top;
}

.subtitle {
    font-size: 10pt;
    font-weight: bold;
}
td {
    padding: 0 5pt;
}

.bt-0 {
    border-left: 0;
}

.bb-0 {
    border-bottom: 0;
}

.br-0 {
    border-right: 0;
}

.bl-0 {
    border-left: 0;
}

.nowrap {
    white-space: nowrap;
}

.dir-ltr {
    direction: ltr;
}

.text-bold {
    font-weight: bold;
}

.english-font {
    font-family: 'Times New Roman';
    font-size: 10pt;
}

.font-16 {
    font-size: 12pt;
}

.font-14 {
    font-size: 10pt;
}
</style>
<script>

export default {

    data() {
        return {
            issue: {
				id:'',
				issue_uid:'',
				random_pin:'',
				qr_code:'',
				report_data:{},
				client:{},
				doctor:{},
				created:'',
				status:1,
			},
            choices: {
				nationality:'',
				place_of_issue:'',
				marital_status:'',
				fittness:'',
				positivity:'',
				normality:'',
				status:'',

			},
            
			issue_uid:0,
			pin:0,
        }
    },
    methods:
    {
		get_issue_uid(val)
		{
			return  val.match(/.{1,3}/g).join('-');   
		},
        async getData() {

            const response = await this.axios.get(`/api/report-issue/${this.issue_uid}/?pin=${this.pin}`);

            const options_response = await this.axios.get('/api/choices/');

            if (options_response) {
                this.choices = options_response.data;
               
            }

            if (response) this.issue = response.data;

            // set the data returned as tasks

        },

		get_normality_en(value)
		{
			if(value) return "Abnormal";
			return "Normal";
		},

        get_last_date_tests() {
            return this.reports[0]?.report_date || "لا يوجد";
        },
        get_nationality(key) {
            return this.nationality_choices.find(o => o.value === key)?.display_name;
        },
        get_marital_status(key) {
            return this.marital_status_choices.find(o => o.value === key)?.display_name;
        },
        // get_place_of_issue(key) {
        //     return this.place_of_issue_choices.find(o => o.value === key)?.display_name;
        // }

    },
    async created() {
		this.issue_uid = this.$route.params.issue_uid;
		this.pin = this.$route.params.pin;

        this.getData();


    },
};
</script>