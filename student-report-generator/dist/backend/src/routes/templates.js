import express from 'express';
import { db } from '../db/connection.js';
import { reportTemplates, dimStudents } from '../db/schema.js';
import { eq } from 'drizzle-orm';
const router = express.Router();
// Get template for a student by student_id
router.get('/:studentId', async (req, res) => {
    try {
        const { studentId } = req.params;
        // First get the student's internal ID
        const student = await db
            .select()
            .from(dimStudents)
            .where(eq(dimStudents.studentId, studentId))
            .limit(1);
        if (student.length === 0) {
            return res.status(404).json({ error: 'Student not found' });
        }
        const template = await db
            .select()
            .from(reportTemplates)
            .where(eq(reportTemplates.studentKey, student[0].id))
            .limit(1);
        if (template.length === 0) {
            return res.status(404).json({ error: 'Template not found' });
        }
        // Map to match frontend expectations
        res.json({
            id: template[0].id,
            student_id: studentId,
            include_grades: template[0].includeGrades,
            include_attendance: template[0].includeAttendance,
            include_behavior: template[0].includeBehavior,
            include_sports: template[0].includeSports,
            include_clubs: template[0].includeClubs,
            include_hobbies: template[0].includeHobbies,
            include_awards: template[0].includeAwards,
            include_comments: template[0].includeComments,
            created_at: template[0].createdAt,
            updated_at: template[0].updatedAt,
        });
    }
    catch (error) {
        console.error('Error fetching template:', error);
        res.status(500).json({ error: 'Failed to fetch template' });
    }
});
// Create or update template
router.post('/:studentId', async (req, res) => {
    try {
        const { studentId } = req.params;
        const { include_grades, include_attendance, include_behavior, include_sports, include_clubs, include_hobbies, include_awards, include_comments, } = req.body;
        // Get the student's internal ID
        const student = await db
            .select()
            .from(dimStudents)
            .where(eq(dimStudents.studentId, studentId))
            .limit(1);
        if (student.length === 0) {
            return res.status(404).json({ error: 'Student not found' });
        }
        // Check if template exists
        const existing = await db
            .select()
            .from(reportTemplates)
            .where(eq(reportTemplates.studentKey, student[0].id))
            .limit(1);
        let result;
        if (existing.length > 0) {
            // Update existing template
            result = await db
                .update(reportTemplates)
                .set({
                includeGrades: include_grades,
                includeAttendance: include_attendance,
                includeBehavior: include_behavior,
                includeSports: include_sports,
                includeClubs: include_clubs,
                includeHobbies: include_hobbies,
                includeAwards: include_awards,
                includeComments: include_comments,
                updatedAt: new Date(),
            })
                .where(eq(reportTemplates.studentKey, student[0].id))
                .returning();
        }
        else {
            // Create new template
            result = await db
                .insert(reportTemplates)
                .values({
                studentKey: student[0].id,
                includeGrades: include_grades,
                includeAttendance: include_attendance,
                includeBehavior: include_behavior,
                includeSports: include_sports,
                includeClubs: include_clubs,
                includeHobbies: include_hobbies,
                includeAwards: include_awards,
                includeComments: include_comments,
            })
                .returning();
        }
        // Map to match frontend expectations
        res.json({
            id: result[0].id,
            student_id: studentId,
            include_grades: result[0].includeGrades,
            include_attendance: result[0].includeAttendance,
            include_behavior: result[0].includeBehavior,
            include_sports: result[0].includeSports,
            include_clubs: result[0].includeClubs,
            include_hobbies: result[0].includeHobbies,
            include_awards: result[0].includeAwards,
            include_comments: result[0].includeComments,
            created_at: result[0].createdAt,
            updated_at: result[0].updatedAt,
        });
    }
    catch (error) {
        console.error('Error saving template:', error);
        res.status(500).json({ error: 'Failed to save template' });
    }
});
// Delete template
router.delete('/:studentId', async (req, res) => {
    try {
        const { studentId } = req.params;
        // Get the student's internal ID
        const student = await db
            .select()
            .from(dimStudents)
            .where(eq(dimStudents.studentId, studentId))
            .limit(1);
        if (student.length === 0) {
            return res.status(404).json({ error: 'Student not found' });
        }
        await db
            .delete(reportTemplates)
            .where(eq(reportTemplates.studentKey, student[0].id));
        res.json({ message: 'Template deleted successfully' });
    }
    catch (error) {
        console.error('Error deleting template:', error);
        res.status(500).json({ error: 'Failed to delete template' });
    }
});
export default router;
