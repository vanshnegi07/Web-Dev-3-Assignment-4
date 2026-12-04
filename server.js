const http = require('node:http');
const env = require('./src/config/env');
const { initDb } = require('./src/config/db');
const appEvents = require('./src/events/appEvents');
const { createApp } = require('./src/app');
const { initChatSocket } = require('./src/sockets/chatSocket');
const { seedIfEmpty } = require('./src/utils/seed');

async function startServer() {
  initDb(env.dbPath);
  appEvents.initListeners();
  await seedIfEmpty();

  const app = createApp();
  const httpServer = http.createServer(app);
  initChatSocket(httpServer, { clientOrigin: env.clientOrigin });

  await new Promise((resolve, reject) => {
    httpServer.once('error', reject);
    httpServer.listen(env.port, () => {
      console.log(`[server] listening on http://localhost:${env.port}`);
      resolve();
    });
  });

  return httpServer;
}

if (require.main === module) {
  startServer().catch((err) => {
    console.error('Failed to start server:', err);
    process.exit(1);
  });
}

module.exports = { startServer };
