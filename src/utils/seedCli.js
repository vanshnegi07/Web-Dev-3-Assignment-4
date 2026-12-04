const { initDb, closeDb } = require('../config/db');
const { seedIfEmpty } = require('./seed');

async function run() {
  const reset = process.argv.includes('--reset');
  initDb();
  const result = await seedIfEmpty({ reset });
  console.log(result.seeded ? 'Database seeded successfully.' : 'Database already contains data (pass --reset to overwrite).');
  closeDb();
}

run().catch((err) => {
  console.error(err);
  process.exit(1);
});
