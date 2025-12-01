import express from 'express';
import cors from 'cors';
import dotenv from 'dotenv';
import cron from 'node-cron';
import { pool } from './db/connection.js';
import studentsRouter from './routes/students.js';
import templatesRouter from './routes/templates.js';
import reportsRouter from './routes/reports.js';
import { generateAllReports } from './services/reportGenerator.js';

dotenv.config();

const app = express();
const PORT = process.env.PORT || 3001;

app.use(cors());
app.use(express.json());

// Routes
app.use('/api/students', studentsRouter);
app.use('/api/templates', templatesRouter);
app.use('/api/reports', reportsRouter);

app.get('/api/health', (req, res) => {
  res.json({ status: 'ok', message: 'Student Report Generator API' });
});

// Schedule automated report generation
// Runs daily at 2 AM
cron.schedule('0 2 * * *', async () => {
  console.log('Running scheduled report generation...');
  try {
    await generateAllReports();
    console.log('Scheduled report generation completed');
  } catch (error) {
    console.error('Scheduled report generation failed:', error);
  }
});

// Initialize database tables
async function initializeDatabase() {
  const client = await pool.connect();
  try {
    await client.query(`
      CREATE TABLE IF NOT EXISTS students (
        id SERIAL PRIMARY KEY,
        student_id VARCHAR(50) UNIQUE NOT NULL,
        first_name VARCHAR(100) NOT NULL,
        last_name VARCHAR(100) NOT NULL,
        grade_level INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
      );

      CREATE TABLE IF NOT EXISTS report_templates (
        id SERIAL PRIMARY KEY,
        student_id VARCHAR(50) REFERENCES students(student_id) ON DELETE CASCADE,
        include_grades BOOLEAN DEFAULT true,
        include_attendance BOOLEAN DEFAULT true,
        include_behavior BOOLEAN DEFAULT true,
        include_sports BOOLEAN DEFAULT false,
        include_clubs BOOLEAN DEFAULT false,
        include_hobbies BOOLEAN DEFAULT false,
        include_awards BOOLEAN DEFAULT false,
        include_comments BOOLEAN DEFAULT true,
        custom_fields JSONB DEFAULT '{}',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(student_id)
      );

      CREATE TABLE IF NOT EXISTS student_data (
        id SERIAL PRIMARY KEY,
        student_id VARCHAR(50) REFERENCES students(student_id) ON DELETE CASCADE,
        semester VARCHAR(20) NOT NULL,
        grades JSONB DEFAULT '{}',
        attendance JSONB DEFAULT '{}',
        behavior JSONB DEFAULT '{}',
        sports JSONB DEFAULT '[]',
        clubs JSONB DEFAULT '[]',
        hobbies JSONB DEFAULT '[]',
        awards JSONB DEFAULT '[]',
        comments TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
      );

      CREATE TABLE IF NOT EXISTS generated_reports (
        id SERIAL PRIMARY KEY,
        student_id VARCHAR(50) REFERENCES students(student_id) ON DELETE CASCADE,
        report_data JSONB NOT NULL,
        generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        is_modified BOOLEAN DEFAULT false,
        modified_at TIMESTAMP,
        modified_by VARCHAR(100)
      );

      CREATE INDEX IF NOT EXISTS idx_student_id ON students(student_id);
      CREATE INDEX IF NOT EXISTS idx_report_student ON generated_reports(student_id);
      CREATE INDEX IF NOT EXISTS idx_generated_at ON generated_reports(generated_at);
    `);
    console.log('Database initialized successfully');
  } finally {
    client.release();
  }
}

app.listen(PORT, async () => {
  console.log(`Server running on http://localhost:${PORT}`);
  await initializeDatabase();
});