import { pool } from '../db/connection.js';
import fs from 'fs/promises';
import path from 'path';

export async function generateReportForStudent(studentId: string) {
  const client = await pool.connect();
  
  try {
    // Get student info
    const studentResult = await client.query(
      'SELECT * FROM students WHERE student_id = $1',
      [studentId]
    );
    
    if (studentResult.rows.length === 0) {
      throw new Error('Student not found');
    }
    
    const student = studentResult.rows[0];
    
    // Get template
    const templateResult = await client.query(
      'SELECT * FROM report_templates WHERE student_id = $1',
      [studentId]
    );
    
    if (templateResult.rows.length === 0) {
      throw new Error('No report template found for student');
    }
    
    const template = templateResult.rows[0];
    
    // Get student data
    const dataResult = await client.query(
      'SELECT * FROM student_data WHERE student_id = $1 ORDER BY semester DESC',
      [studentId]
    );
    
    // Build report based on template
    const reportData: any = {
      student_id: student.student_id,
      student_name: `${student.first_name} ${student.last_name}`,
      grade_level: student.grade_level,
      generated_at: new Date().toISOString(),
    };
    
    // Add data based on template preferences
    const latestData = dataResult.rows[0] || {};
    
    if (template.include_grades && latestData.grades) {
      reportData.grades = latestData.grades;
    }
    
    if (template.include_attendance && latestData.attendance) {
      reportData.attendance = latestData.attendance;
    }
    
    if (template.include_behavior && latestData.behavior) {
      reportData.behavior = latestData.behavior;
    }
    
    if (template.include_sports && latestData.sports) {
      reportData.sports = latestData.sports;
    }
    
    if (template.include_clubs && latestData.clubs) {
      reportData.clubs = latestData.clubs;
    }
    
    if (template.include_hobbies && latestData.hobbies) {
      reportData.hobbies = latestData.hobbies;
    }
    
    if (template.include_awards && latestData.awards) {
      reportData.awards = latestData.awards;
    }
    
    if (template.include_comments && latestData.comments) {
      reportData.comments = latestData.comments;
    }
    
    // Add custom fields
    if (template.custom_fields) {
      reportData.custom_fields = template.custom_fields;
    }
    
    // Save report to database
    const reportResult = await client.query(
      'INSERT INTO generated_reports (student_id, report_data) VALUES ($1, $2) RETURNING *',
      [studentId, reportData]
    );
    
    return reportResult.rows[0];
  } finally {
    client.release();
  }
}

export async function generateAllReports() {
  const client = await pool.connect();
  
  try {
    // Get all students with templates
    const result = await client.query(`
      SELECT DISTINCT s.student_id 
      FROM students s
      JOIN report_templates rt ON s.student_id = rt.student_id
    `);
    
    const reports = [];
    
    for (const row of result.rows) {
      try {
        const report = await generateReportForStudent(row.student_id);
        reports.push(report);
      } catch (error) {
        console.error(`Failed to generate report for ${row.student_id}:`, error);
      }
    }
    
    // Export to JSON file
    const outputDir = path.join(process.cwd(), 'generated_reports');
    await fs.mkdir(outputDir, { recursive: true });
    
    const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
    const filename = `reports_${timestamp}.json`;
    const filepath = path.join(outputDir, filename);
    
    await fs.writeFile(filepath, JSON.stringify(reports, null, 2));
    
    console.log(`Generated ${reports.length} reports, saved to ${filepath}`);
    
    return { count: reports.length, filepath, reports };
  } finally {
    client.release();
  }
}