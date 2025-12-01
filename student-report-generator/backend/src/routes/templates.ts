import express from 'express';
import { pool } from '../db/connection.js';

const router = express.Router();

// Get template for a student
router.get('/:studentId', async (req, res) => {
  try {
    const { studentId } = req.params;
    const result = await pool.query(
      'SELECT * FROM report_templates WHERE student_id = $1',
      [studentId]
    );
    
    if (result.rows.length === 0) {
      return res.status(404).json({ error: 'Template not found' });
    }
    
    res.json(result.rows[0]);
  } catch (error) {
    console.error('Error fetching template:', error);
    res.status(500).json({ error: 'Failed to fetch template' });
  }
});

// Create or update template
router.post('/:studentId', async (req, res) => {
  try {
    const { studentId } = req.params;
    const {
      include_grades,
      include_attendance,
      include_behavior,
      include_sports,
      include_clubs,
      include_hobbies,
      include_awards,
      include_comments,
      custom_fields
    } = req.body;

    // Check if template exists
    const existing = await pool.query(
      'SELECT id FROM report_templates WHERE student_id = $1',
      [studentId]
    );

    let result;
    if (existing.rows.length > 0) {
      // Update existing template
      result = await pool.query(
        `UPDATE report_templates 
         SET include_grades = $1, include_attendance = $2, include_behavior = $3,
             include_sports = $4, include_clubs = $5, include_hobbies = $6,
             include_awards = $7, include_comments = $8, custom_fields = $9,
             updated_at = CURRENT_TIMESTAMP
         WHERE student_id = $10
         RETURNING *`,
        [
          include_grades, include_attendance, include_behavior,
          include_sports, include_clubs, include_hobbies,
          include_awards, include_comments, custom_fields || {},
          studentId
        ]
      );
    } else {
      // Create new template
      result = await pool.query(
        `INSERT INTO report_templates 
         (student_id, include_grades, include_attendance, include_behavior,
          include_sports, include_clubs, include_hobbies, include_awards,
          include_comments, custom_fields)
         VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
         RETURNING *`,
        [
          studentId, include_grades, include_attendance, include_behavior,
          include_sports, include_clubs, include_hobbies, include_awards,
          include_comments, custom_fields || {}
        ]
      );
    }

    res.json(result.rows[0]);
  } catch (error) {
    console.error('Error saving template:', error);
    res.status(500).json({ error: 'Failed to save template' });
  }
});

// Delete template
router.delete('/:studentId', async (req, res) => {
  try {
    const { studentId } = req.params;
    await pool.query('DELETE FROM report_templates WHERE student_id = $1', [studentId]);
    res.json({ message: 'Template deleted successfully' });
  } catch (error) {
    console.error('Error deleting template:', error);
    res.status(500).json({ error: 'Failed to delete template' });
  }
});

export default router;