import express from 'express';
import { db } from '../db/connection.js';
import { generatedReports, dimStudents } from '../db/schema.js';
import { eq, desc } from 'drizzle-orm';
import { generateReportForStudent } from '../services/reportGenerator.js';
const router = express.Router();
// Get all reports
router.get('/', async (req, res) => {
    try {
        const reports = await db
            .select({
            id: generatedReports.id,
            student_id: dimStudents.studentId,
            first_name: dimStudents.firstName,
            last_name: dimStudents.lastName,
            report_data: generatedReports.reportContent,
            generated_at: generatedReports.generatedAt,
            is_modified: generatedReports.isModified,
            modified_at: generatedReports.modifiedAt,
            modified_by: generatedReports.modifiedBy,
        })
            .from(generatedReports)
            .innerJoin(dimStudents, eq(generatedReports.studentKey, dimStudents.id))
            .orderBy(desc(generatedReports.generatedAt));
        res.json(reports);
    }
    catch (error) {
        console.error('Error fetching reports:', error);
        res.status(500).json({ error: 'Failed to fetch reports' });
    }
});
// Get reports for a specific student
router.get('/student/:studentId', async (req, res) => {
    try {
        const { studentId } = req.params;
        // Get student's internal ID
        const student = await db
            .select()
            .from(dimStudents)
            .where(eq(dimStudents.studentId, studentId))
            .limit(1);
        if (student.length === 0) {
            return res.status(404).json({ error: 'Student not found' });
        }
        const reports = await db
            .select()
            .from(generatedReports)
            .where(eq(generatedReports.studentKey, student[0].id))
            .orderBy(desc(generatedReports.generatedAt));
        res.json(reports);
    }
    catch (error) {
        console.error('Error fetching student reports:', error);
        res.status(500).json({ error: 'Failed to fetch reports' });
    }
});
// Get specific report by ID
router.get('/:reportId', async (req, res) => {
    try {
        const { reportId } = req.params;
        const report = await db
            .select()
            .from(generatedReports)
            .where(eq(generatedReports.id, parseInt(reportId)))
            .limit(1);
        if (report.length === 0) {
            return res.status(404).json({ error: 'Report not found' });
        }
        res.json(report[0]);
    }
    catch (error) {
        console.error('Error fetching report:', error);
        res.status(500).json({ error: 'Failed to fetch report' });
    }
});
// Generate report for a student
router.post('/generate/:studentId', async (req, res) => {
    try {
        const { studentId } = req.params;
        const report = await generateReportForStudent(studentId);
        res.json(report);
    }
    catch (error) {
        console.error('Error generating report:', error);
        res.status(500).json({ error: error.message || 'Failed to generate report' });
    }
});
// Update report (QA/QC)
router.put('/:reportId', async (req, res) => {
    try {
        const { reportId } = req.params;
        const { report_data, modified_by } = req.body;
        const updated = await db
            .update(generatedReports)
            .set({
            reportContent: report_data,
            isModified: true,
            modifiedAt: new Date(),
            modifiedBy: modified_by,
        })
            .where(eq(generatedReports.id, parseInt(reportId)))
            .returning();
        if (updated.length === 0) {
            return res.status(404).json({ error: 'Report not found' });
        }
        res.json(updated[0]);
    }
    catch (error) {
        console.error('Error updating report:', error);
        res.status(500).json({ error: 'Failed to update report' });
    }
});
// Delete report
router.delete('/:reportId', async (req, res) => {
    try {
        const { reportId } = req.params;
        const deleted = await db
            .delete(generatedReports)
            .where(eq(generatedReports.id, parseInt(reportId)))
            .returning();
        if (deleted.length === 0) {
            return res.status(404).json({ error: 'Report not found' });
        }
        res.json({ message: 'Report deleted successfully' });
    }
    catch (error) {
        console.error('Error deleting report:', error);
        res.status(500).json({ error: 'Failed to delete report' });
    }
});
export default router;
