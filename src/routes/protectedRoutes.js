const express = require('express');
const protectedController = require('../controllers/protectedController');
const { requireAuth, requireRole } = require('../middleware/authMiddleware');

const router = express.Router();

router.use(requireAuth);

router.get('/profile', protectedController.getProfile);
router.get('/events', requireRole('admin', 'moderator'), protectedController.getEventLogs);
router.get('/admin', requireRole('admin'), protectedController.getAdminDashboard);
router.patch('/admin/users/:id/role', requireRole('admin'), protectedController.updateUserRole);

module.exports = router;
