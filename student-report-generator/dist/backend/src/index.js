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
const cronSchedule = process.env.REPORT_CRON_SCHEDULE || '0 2 * * *';
cron.schedule(cronSchedule, async () => {
    console.log('Running scheduled report generation...');
    try {
        await generateAllReports();
        console.log('Scheduled report generation completed');
    }
    catch (error) {
        console.error('Scheduled report generation failed:', error);
    }
});
// Test database connection
async function testDatabaseConnection() {
    const client = await pool.connect();
    try {
        const result = await client.query('SELECT NOW()');
        console.log('Database connected successfully at:', result.rows[0].now);
        // Check if tables exist
        const tableCheck = await client.query(`
      SELECT table_name 
      FROM information_schema.tables 
      WHERE table_schema = 'public' 
      AND table_name IN ('dim_students', 'fact_grades', 'report_templates')
      ORDER BY table_name;
    `);
        if (tableCheck.rows.length === 0) {
            console.warn('\n⚠️  WARNING: Database tables not found!');
            console.warn('Please run the schema creation script:');
            console.warn('  psql -U postgres -d student_reports_db -f schema.sql\n');
        }
        else {
            console.log('✓ Found tables:', tableCheck.rows.map(r => r.table_name).join(', '));
            // Check for sample data
            const studentCount = await client.query('SELECT COUNT(*) FROM dim_students');
            console.log(`✓ Students in database: ${studentCount.rows[0].count}`);
            if (studentCount.rows[0].count === '0') {
                console.warn('\n💡 TIP: Load sample data to test the application:');
                console.warn('  psql -U postgres -d student_reports_db -f sample_data.sql\n');
            }
        }
    }
    catch (error) {
        console.error('Database connection error:', error);
        console.warn('\n⚠️  Database connection failed!');
        console.warn('Make sure PostgreSQL is running and the database exists.');
        console.warn('Create the database with: createdb student_reports_db');
        console.warn('Then run: psql -U postgres -d student_reports_db -f schema.sql\n');
    }
    finally {
        client.release();
    }
}
app.listen(PORT, async () => {
    console.log(`\n🚀 Server running on http://localhost:${PORT}`);
    console.log(`📊 API Health Check: http://localhost:${PORT}/api/health`);
    console.log(`⏰ Report Generation Schedule: ${cronSchedule}\n`);
    await testDatabaseConnection();
});
// Graceful shutdown
process.on('SIGTERM', () => {
    console.log('SIGTERM signal received: closing HTTP server');
    pool.end(() => {
        console.log('Database pool closed');
    });
});
process.on('SIGINT', () => {
    console.log('\nSIGINT signal received: closing HTTP server');
    pool.end(() => {
        console.log('Database pool closed');
        process.exit(0);
    });
});
