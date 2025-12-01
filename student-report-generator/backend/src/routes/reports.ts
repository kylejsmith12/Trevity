import express from 'express';
import { pool } from '../db/connection.js';
import { generateReportForStudent } from '../services/reportGenerator.js';

const router = express.Router();

router.get('/', async (req, res) => {
  try {
    const result = await pool.query(`
      SELECT gr.*, s.first_name, s.last_name, s.student_id
      FROM generated_reports gr
      JOIN students s ON gr.student_id = s.student_id
      ORDER BY gr.generated_at DESC
    `);
    res.json(result.rows);
  } catch (error) {
    console.error('Error fetching reports:', error);
    res.status(500).json({ error: 'Failed to fetch reports' });
  }
});

router.get('/student/:studentId', async (req, res) => {
  try {
    const { studentId } = req.params;
    const result = await pool.query(
      'SELECT * FROM generated_reports WHERE student_id = $1 ORDER BY generated_at DESC',
      [studentId]
    );
    res.json(result.rows);
  } catch (error) {
    console.error('Error fetching student reports:', error);
    res.status(500).json({ error: 'Failed to fetch reports' });
  }
});

router.get('/:reportId', async (req, res) => {
  try {
    const { reportId } = req.params;
    const result = await pool.query(
      'SELECT * FROM generated_reports WHERE id = $1',
      [reportId]
    );
    
    if (result.rows.length === 0) {
      return res.status(404).json({ error: 'Report not found' });
    }
    
    res.json(result.rows[0]);
  } catch (error) {
    console.error('Error fetching report:', error);
    res.status(500).json({ error: 'Failed to fetch report' });
  }
});

router.post('/generate/:studentId', async (req, res) => {
  try {
    const { studentId } = req.params;
    const report = await generateReportForStudent(studentId);
    res.json(report);
  } catch (error: any) {
    console.error('Error generating report:', error);
    res.status(500).json({ error: error.message || 'Failed to generate report' });
  }
});

router.put('/:reportId', async (req, res) => {
  try {
    const { reportId } = req.params;
    const { report_data, modified_by } = req.body;

    const result = await pool.query(
      `UPDATE generated_reports 
       SET report_data = $1, is_modified = true, modified_at = CURRENT_TIMESTAMP, modified_by = $2
       WHERE id = $3
       RETURNING *`,
      [report_data, modified_by, reportId]
    );

    if (result.rows.length === 0) {
      return res.status(404).json({ error: 'Report not found' });
    }

    res.json(result.rows[0]);
  } catch (error) {
    console.error('Error updating report:', error);
    res.status(500).json({ error: 'Failed to update report' });
  }
});

router.delete('/:reportId', async (req, res) => {
  try {
    const { reportId } = req.params;
    await pool.query('DELETE FROM generated_reports WHERE id = $1', [reportId]);
    res.json({ message: 'Report deleted successfully' });
  } catch (error) {
    console.error('Error deleting report:', error);
    res.status(500).json({ error: 'Failed to delete report' });
  }
});

export default router;