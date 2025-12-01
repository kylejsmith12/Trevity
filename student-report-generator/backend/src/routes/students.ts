import express from 'express';
import { pool } from '../db/connection.js';

const router = express.Router();

// Get all students
router.get('/', async (req, res) => {
  try {
    const result = await pool.query('SELECT * FROM students ORDER BY last_name, first_name');
    res.json(result.rows);
  } catch (error) {
    console.error('Error fetching students:', error);
    res.status(500).json({ error: 'Failed to fetch students' });
  }
});

// Get student by student_id
router.get('/:studentId', async (req, res) => {
  try {
    const { studentId } = req.params;
    const result = await pool.query('SELECT * FROM students WHERE student_id = $1', [studentId]);
    
    if (result.rows.length === 0) {
      return res.status(404).json({ error: 'Student not found' });
    }
    
    res.json(result.rows[0]);
  } catch (error) {
    console.error('Error fetching student:', error);
    res.status(500).json({ error: 'Failed to fetch student' });
  }
});

// Get student data (grades, sports, etc.)
router.get('/:studentId/data', async (req, res) => {
  try {
    const { studentId } = req.params;
    const result = await pool.query(
      'SELECT * FROM student_data WHERE student_id = $1 ORDER BY semester DESC',
      [studentId]
    );
    res.json(result.rows);
  } catch (error) {
    console.error('Error fetching student data:', error);
    res.status(500).json({ error: 'Failed to fetch student data' });
  }
});

// Create student
router.post('/', async (req, res) => {
  try {
    const { student_id, first_name, last_name, grade_level } = req.body;
    const result = await pool.query(
      'INSERT INTO students (student_id, first_name, last_name, grade_level) VALUES ($1, $2, $3, $4) RETURNING *',
      [student_id, first_name, last_name, grade_level]
    );
    res.status(201).json(result.rows[0]);
  } catch (error: any) {
    console.error('Error creating student:', error);
    if (error.code === '23505') {
      return res.status(409).json({ error: 'Student ID already exists' });
    }
    res.status(500).json({ error: 'Failed to create student' });
  }
});

export default router;