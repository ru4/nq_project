<template>
	<body class="A4 ThermalLabel" style="overflow: hidden; padding-top: 0;">
		<!-- "padding-**mm" is optional: you can set 10, 15, 20 or 25 -->
		<section style="padding-top: 0;" class="sheet">
			<article style="padding-top: 0;">
				<table style="border:3pt solid #000; margin: 0; font-family: 'Arial'">
					<tr>
						<td style="padding: 0">
							<p style="font-size: 10pt; margin: 0" class="nowrap dir-ltr text-bold">
							SABERTESTS.COM
							<br />
							ID: {{ get_issue_uid(blood_test_uid) }}
							</p>
						</td>
					</tr>
					
					<tr>
						<td style="padding: 0; text-align: center">
							<img :src="qr_code" style="max-width: 2.5cm; max-height: 2.5cm;" />
						</td>
					</tr>
				</table>
				<button class="printPageButton" onclick="window.print();return false;">طباعة</button><button class="printPageButton" onclick="history.back()">عودة</button>
			</article>
		</section>
	</body>
</template>


<style>
@media print {
  .printPageButton {
    display: none;
  }
}
	.A4 {
			display: flex;
			justify-content: center;
			font-family: 'Traditional Arabic';
			font-weight: bold;
		}
		hr {
			margin: 0;
		}
		.center-text {
			text-align: center;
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
			font-size: 14pt;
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
			font-size: 16pt;
		}
		.font-14 {
			font-size: 14pt;
		}
</style>

<script>

export default {

    data() {
        return {
            blood_test_uid: "",
            id: null,
			qr_code:"",
        }
    },
    methods:
    {
		get_issue_uid(val)
		{
			return  val.match(/.{1,3}/g).join('-');   
		},
        async getData() {

            const response = await this.axios.get(`/api/client-height/${this.id}/`);

           

            if (response) {
                this.blood_test_uid = response.data.blood_test_uid.toString();

				this.qr_code =  response.data.qr_code
				
            }

            // set the data returned as tasks

        },

		
    },
    async created() {
		this.id = this.$route.params.height_blood_sample_uid;

        this.getData();


    },
};
</script>