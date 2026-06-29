#!/usr/bin/env node

/**
 * Direct test of backend login API
 * Tests if the response is valid JSON and properly formatted
 */

const http = require('http');

const testLogin = () => {
  return new Promise((resolve, reject) => {
    const postData = JSON.stringify({
      email: 'ihebi6110@gmail.com',
      password: 'iheb1234'
    });

    const options = {
      hostname: 'localhost',
      port: 4001,
      path: '/api/auth/login',
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Content-Length': postData.length
      }
    };

    const req = http.request(options, (res) => {
      console.log(`STATUS: ${res.statusCode}`);
      console.log(`HEADERS: ${JSON.stringify(res.headers, null, 2)}`);
      
      let data = '';
      res.on('data', (chunk) => {
        data += chunk;
      });

      res.on('end', () => {
        console.log(`\nRAW RESPONSE (${data.length} bytes):`);
        console.log(data);
        
        console.log('\nPARSED RESPONSE:');
        try {
          const parsed = JSON.parse(data);
          console.log(JSON.stringify(parsed, null, 2));
          resolve(parsed);
        } catch (e) {
          console.error(`\nERROR PARSING JSON: ${e.message}`);
          reject(e);
        }
      });
    });

    req.on('error', (e) => {
      console.error(`PROBLEM WITH REQUEST: ${e.message}`);
      reject(e);
    });

    console.log(`Sending POST request to ${options.hostname}:${options.port}${options.path}`);
    console.log(`POST DATA: ${postData}\n`);
    
    req.write(postData);
    req.end();
  });
};

testLogin()
  .then(response => {
    console.log('\n✅ Login successful!');
    console.log('User ID:', response.data?.user?.id);
    console.log('User Email:', response.data?.user?.email);
    console.log('User Role:', response.data?.user?.role);
    console.log('Has Access Token:', !!response.data?.accessToken);
    console.log('Has Refresh Token:', !!response.data?.refreshToken);
  })
  .catch(error => {
    console.error('\n❌ Login test failed:', error.message);
    process.exit(1);
  });
