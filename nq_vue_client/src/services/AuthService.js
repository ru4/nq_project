export default {
  login(credentials, axios) {
    return axios
      .post('/api-token-auth/', credentials)
      .then(response => response);
     
  },
  signUp(credentials, axios) {
    return axios
      .post('/sign-up/', credentials)
      .then(response => response.data);
  },

};