/**
 * This script tests if the frontend axios can successfully parse the backend response
 * Save this as a file and run it in the browser console or test it with Node.js using axios
 */

// Test using Node.js axios
const axios = require('axios');

const testFrontendLogin = async () => {
  try {
    console.log('Testing axios POST to /auth/login...');
    console.log('Request headers:');
    console.log('  Content-Type: application/json');
    console.log('  BaseURL: http://localhost:4001/api');
    
    const api = axios.create({
      baseURL: 'http://localhost:4001/api',
      withCredentials: true,
    });

    // Add the same interceptors as the frontend
    api.interceptors.request.use((config) => {
      console.log('[Request Interceptor] Making request to:', config.url);
      console.log('[Request Interceptor] Method:', config.method);
      console.log('[Request Interceptor] Data:', config.data);
      return config;
    });

    api.interceptors.response.use(
      (response) => {
        console.log('[Response Interceptor - Success]');
        console.log('  Status:', response.status);
        console.log('  Status Text:', response.statusText);
        console.log('  Data type:', typeof response.data);
        console.log('  Data:', JSON.stringify(response.data).substring(0, 200) + '...');
        return response;
      },
      async (error) => {
        console.error('[Response Interceptor - Error]');
        console.error('  Error message:', error.message);
        console.error('  Response status:', error.response?.status);
        console.error('  Response data:', error.response?.data);
        throw error;
      }
    );

    const response = await api.post('/auth/login', {
      email: 'ihebi6110@gmail.com',
      password: 'iheb1234'
    });

    console.log('\n✅ Response received successfully');
    console.log('Full response.data:', JSON.stringify(response.data, null, 2));
    console.log('\nAccessing nested data:');
    console.log('  response.data.data:', response.data.data);
    console.log('  response.data.data.user:', response.data.data.user);
    console.log('  response.data.data.accessToken:', response.data.data.accessToken ? 'YES' : 'NO');
    
    return response.data.data;
  } catch (error) {
    console.error('\n❌ Error during login test:');
    console.error('  Message:', error.message);
    console.error('  Stack:', error.stack);
    throw error;
  }
};

testFrontendLogin()
  .then(payload => {
    console.log('\n✅ Test passed! Payload extracted successfully:', {
      userId: payload.user.id,
      email: payload.user.email,
      hasToken: !!payload.accessToken
    });
  })
  .catch(error => {
    console.error('\n❌ Test failed:', error.message);
    process.exit(1);
  });
