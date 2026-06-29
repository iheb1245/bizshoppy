// Utiliser le même db.js du backend
const db = require('./-Backend-BizShoppy/db');

console.log('🔍 Cherchant les comptes acheteurs...\n');

db.query(
  'SELECT id, name, email, role, two_fa_enabled, two_fa_verified FROM users WHERE role = ? LIMIT 5',
  ['buyer'],
  (err, buyers) => {
    if (err) {
      console.error('❌ Erreur DB:', err.message);
      process.exit(1);
    }
    
    if (buyers.length === 0) {
      console.log('❌ Aucun compte acheteur trouvé\n');
      console.log('📊 Comptes disponibles:');
      
      db.query(
        'SELECT id, name, email, role FROM users LIMIT 10',
        (err, users) => {
          if (err) {
            console.error('Erreur:', err.message);
            process.exit(1);
          }
          users.forEach(u => {
            console.log(`  - ${u.name} (${u.email}) - Role: ${u.role}`);
          });
          process.exit(0);
        }
      );
    } else {
      console.log(`✅ Trouvé ${buyers.length} compte(s) acheteur(s):\n`);
      buyers.forEach((buyer, idx) => {
        console.log(`${idx + 1}. ${buyer.name}`);
        console.log(`   Email: ${buyer.email}`);
        console.log(`   2FA activé: ${buyer.two_fa_enabled ? '✓ OUI' : '✗ NON'}`);
        console.log(`   2FA vérifié: ${buyer.two_fa_verified ? '✓ OUI' : '✗ NON'}`);
        console.log();
      });
      process.exit(0);
    }
  }
);
