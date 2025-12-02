import express from 'express';
import { db } from '../db/connection.js';
import { dimStudents } from '../db/schema.js';
import { eq, asc } from 'drizzle-orm';
const router = express.Router();
// Get all students
router.get('/', async (req, res) => {
    try {
        const students = await db
            .select()
            .from(dimStudents)
            .orderBy(asc(dimStudents.lastName), asc(dimStudents.firstName));
        // Map to match frontend expectations (snake_case)
        const mappedStudents = students.map(student => ({
            id: student.id,
            student_id: student.studentId,
            first_name: student.firstName,
            last_name: student.lastName,
            grade_level: student.gradeLevel,
            created_at: student.createdAt,
            updated_at: student.updatedAt,
        }));
        res.json(mappedStudents);
    }
    catch (error) {
        console.error('Error fetching students:', error);
        res.status(500).json({ error: 'Failed to fetch students' });
    }
});
// Get student by student_id
router.get('/:studentId', async (req, res) => {
    try {
        const { studentId } = req.params;
        const student = await db
            .select()
            .from(dimStudents)
            .where(eq(dimStudents.studentId, studentId))
            .limit(1);
        if (student.length === 0) {
            return res.status(404).json({ error: 'Student not found' });
        }
        // Map to match frontend expectations
        const mappedStudent = {
            id: student[0].id,
            student_id: student[0].studentId,
            first_name: student[0].firstName,
            last_name: student[0].lastName,
            grade_level: student[0].gradeLevel,
            created_at: student[0].createdAt,
            updated_at: student[0].updatedAt,
        };
        res.json(mappedStudent);
    }
    catch (error) {
        console.error('Error fetching student:', error);
        res.status(500).json({ error: 'Failed to fetch student' });
    }
});
// Create student
router.post('/', async (req, res) => {
    try {
        const { student_id, first_name, last_name, grade_level } = req.body;
        const newStudent = await db
            .insert(dimStudents)
            .values({
            studentId: student_id,
            firstName: first_name,
            lastName: last_name,
            gradeLevel: grade_level,
        })
            .returning();
        // Map to match frontend expectations
        const mappedStudent = {
            id: newStudent[0].id,
            student_id: newStudent[0].studentId,
            first_name: newStudent[0].firstName,
            last_name: newStudent[0].lastName,
            grade_level: newStudent[0].gradeLevel,
            created_at: newStudent[0].createdAt,
            updated_at: newStudent[0].updatedAt,
        };
        res.status(201).json(mappedStudent);
    }
    catch (error) {
        console.error('Error creating student:', error);
        if (error.code === '23505') {
            return res.status(409).json({ error: 'Student ID already exists' });
        }
        res.status(500).json({ error: 'Failed to create student' });
    }
});
// Update student
router.put('/:studentId', async (req, res) => {
    try {
        const { studentId } = req.params;
        const { first_name, last_name, grade_level } = req.body;
        const updatedStudent = await db
            .update(dimStudents)
            .set({
            firstName: first_name,
            lastName: last_name,
            gradeLevel: grade_level,
            updatedAt: new Date(),
        })
            .where(eq(dimStudents.studentId, studentId))
            .returning();
        if (updatedStudent.length === 0) {
            return res.status(404).json({ error: 'Student not found' });
        }
        // Map to match frontend expectations
        const mappedStudent = {
            id: updatedStudent[0].id,
            student_id: updatedStudent[0].studentId,
            first_name: updatedStudent[0].firstName,
            last_name: updatedStudent[0].lastName,
            grade_level: updatedStudent[0].gradeLevel,
            created_at: updatedStudent[0].createdAt,
            updated_at: updatedStudent[0].updatedAt,
        };
        res.json(mappedStudent);
    }
    catch (error) {
        console.error('Error updating student:', error);
        res.status(500).json({ error: 'Failed to update student' });
    }
});
// Delete student
router.delete('/:studentId', async (req, res) => {
    try {
        const { studentId } = req.params;
        const deleted = await db
            .delete(dimStudents)
            .where(eq(dimStudents.studentId, studentId))
            .returning();
        if (deleted.length === 0) {
            return res.status(404).json({ error: 'Student not found' });
        }
        res.json({ message: 'Student deleted successfully' });
    }
    catch (error) {
        console.error('Error deleting student:', error);
        res.status(500).json({ error: 'Failed to delete student' });
    }
});
export default router;
