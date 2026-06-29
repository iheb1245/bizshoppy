const http = require('http');

const loginData = JSON.stringify({
  email: 'salemsmii272@gmail.com',
  password: 'iheb1234'
});

const options = {
  hostname: 'localhost',
  port: 4001,
  path: '/api/auth/login',
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Content-Length': loginData.length
  }
};

console.log('🔄 Envoi de la requête de login...');
console.log('Email: salemsmii272@gmail.com');
console.log('Password: iheb1234\n');

const req = http.request(options, (res) => {
  let data = '';

  res.on('data', (chunk) => {
    data += chunk;
  });

  res.on('end', () => {
    console.log('📨 Réponse du serveur:');
    console.log('Status:', res.statusCode);
    console.log('Headers:', res.headers);
    console.log('\n📦 Body:');
    try {
      const parsed = JSON.parse(data);
      console.log(JSON.stringify(parsed, null, 2));
      
      console.log('\n✅ Analyse:');
      if (parsed.success) {
        console.log('✓ Login réussi');
        if (parsed.twoFaEmailSent) {
          console.log('✓ Email 2FA envoyé avec succès');
        } else {
          console.log('✗ Email 2FA NOT sent');
          if (parsed.emailError) {
            console.log('  Erreur:', parsed.emailError);
          }
        }
        console.log('Role détecté:', parsed.user?.role);
      } else {
        console.log('✗ Login échoué:', parsed.message);
      }
    } catch (e) {
      console.log(data);
    }
  });
});

req.on('error', (e) => {
  console.error('❌ Erreur:', e.message);
});

req.write(loginData);
req.end();
