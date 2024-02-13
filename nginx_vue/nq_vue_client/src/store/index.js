import Vuex from 'vuex';
import Axios from 'axios';
import createPersistedState from 'vuex-persistedstate';

const getDefaultState = () => {
  return {
    token: '',
    user: '',
    role: '',
    http_error:'',
    isLoading: false 
  };
};
export default new Vuex.Store({
  strict: true,
  plugins: [createPersistedState()],
  state: getDefaultState(),
  getters: {
    isLoggedIn: state => {
      if (state.token) return true
      return false;
    },
    isLoading: state => state.isLoading,

    getUser: state => {
      return state.user;
    },
    getRole: state => {
      return state.role;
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
    SET_ROLE: (state, role) => {
      state.role = role;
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
    login: ({ commit }, { token, user, role}) => {
      commit('SET_TOKEN', token);
      commit('SET_USER', user);
      commit('SET_ROLE', role);

      // set auth header
      Axios.defaults.headers.common['Authorization'] = `token ${token}`;
    },
    logout: ({ commit }) => {
      commit('RESET', '');
      Axios.defaults.headers.common['Authorization'] = "";
    },
    setLoading: ({ commit }, isLoading) => {
      commit('SET_LOADING', isLoading);
    }
  }
});