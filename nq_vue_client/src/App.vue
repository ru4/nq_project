<template>

  <router-view :key="$route.fullPath"/>
<notifications position="bottom right" />

</template>
<style>
  @import '@/assets/tabler.rtl.css';
</style>

<script>
    export default {
        created() {
            this.$i18n.locale = 'ar' ;
        },
      };
    
</script>