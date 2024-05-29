import Vuex from 'vuex';
import Axios from 'axios';
import createPersistedState from 'vuex-persistedstate';

const getDefaultState = () => {
  return {
    token: '',
    user: {},
    http_error:'',
    isLoading: false,
    reportPin: '',
  };
};
export default new Vuex.Store({
  strict: true,
  plugins: [
    createPersistedState({
      key: 'report-pin', // adjust this to your app's name
      paths: ['reportPin'], // only persist the reportPin
      storage: window.sessionStorage,
    }),
    createPersistedState({
      key: 'states', // adjust this to your app's name
      paths: ['token', 'user', 'http_error', 'isLoading'], // persist everything except reportPin
      storage: window.localStorage,
    }),
  ],  state: getDefaultState(),
  getters: {
    isLoggedIn: state => {
      if (state.token) return true
      return false;
    },
    isLoading: state => state.isLoading,

    getUser: state => {
      return state.user;
    },

    getReportPin: state =>{
      return state.reportPin;
    },
    
    getHttpError: state => {
      return state.http_error;
    }
  },
  mutations: {
    SET_TOKEN: (state, token) => {
      state.token = token;
    },
    SET_USER: (state, user) => {
      state.user = user;
    },

    SET_REPORT_PIN:(state, reportPin) => {
      state.reportPin = reportPin;
    },
   
    SET_HTTP_ERROR:(state, http_error)=>{
      state.http_error = http_error;
    },
    SET_LOADING: (state, isLoading) => {
      state.isLoading = isLoading; // Mutation to update loading state
    },
    RESET: state => {
      Object.assign(state, getDefaultState());
    }
  },
  actions: {
    http_error: ({ commit }, { error }) => {
      commit('SET_HTTP_ERROR', error);
    
    },
    login: ({ commit }, { token, user}) => {
      commit('SET_TOKEN', token);
      commit('SET_USER', user);

      // set auth header
      Axios.defaults.headers.common['Authorization'] = `token ${token}`;
    },
    logout: ({ commit }) => {
      commit('RESET', '');
      Axios.defaults.headers.common['Authorization'] = "";
    },
    setLoading: ({ commit }, isLoading) => {
      commit('SET_LOADING', isLoading);
    },
    authReportPin:({ commit }, reportPin) => {
      commit('SET_REPORT_PIN', reportPin);
    },
  }
});