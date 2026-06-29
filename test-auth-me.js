const http = require('http');

const token = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOjIxOSwiZW1haWwiOiJpaGViaTYxMTBAZ21haWwuY29tIiwicm9sZSI6ImJ1eWVyIiwidHlwZSI6ImFjY2VzcyIsImlhdCI6MTc3OTI2NDI4MSwiZXhwIjoxNzc5MjY1MTgxfQ.UdKKwRiiReZxa7YPxcrE6Jr143_zxp1_oKvg6W1aO2M';

const options = {
  hostname: 'localhost',
  port: 4001,
  path: '/api/auth/me',
  method: 'GET',
  headers: {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  }
};

const req = http.request(options, (res) => {
  console.log(`STATUS: ${res.statusCode}`);
  console.log(`HEADERS: ${JSON.stringify(res.headers)}`);
  
  let data = '';
  res.on('data', (chunk) => {
    data += chunk;
  });
  
  res.on('end', () => {
    console.log('BODY:', data);
    try {
      const json = JSON.parse(data);
      console.log('PARSED:', JSON.stringify(json, null, 2));
    } catch (e) {
      console.log('Could not parse JSON');
    }
  });
});

req.on('error', (error) => {
  console.error('ERROR:', error);
});

req.end();
