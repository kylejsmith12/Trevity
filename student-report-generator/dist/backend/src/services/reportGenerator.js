import { db } from '../db/connection.js';
import { dimStudents, reportTemplates, factGrades, factAttendance, factBehavior, bridgeStudentSports, bridgeStudentClubs, bridgeStudentHobbies, bridgeStudentAwards, factComments, generatedReports, dimSemesters, dimCourses, dimSports, dimClubs, dimHobbies, dimAwards, } from '../db/schema.js';
import { eq } from 'drizzle-orm';
import fs from 'fs/promises';
import path from 'path';
export async function generateReportForStudent(studentId) {
    // Get student info
    const student = await db
        .select()
        .from(dimStudents)
        .where(eq(dimStudents.studentId, studentId))
        .limit(1);
    if (student.length === 0) {
        throw new Error('Student not found');
    }
    const studentRecord = student[0];
    // Get template
    const template = await db
        .select()
        .from(reportTemplates)
        .where(eq(reportTemplates.studentKey, studentRecord.id))
        .limit(1);
    if (template.length === 0) {
        throw new Error('No report template found for student');
    }
    const templateRecord = template[0];
    // Build report based on template
    const reportData = {
        student_id: studentRecord.studentId,
        student_name: `${studentRecord.firstName} ${studentRecord.lastName}`,
        grade_level: studentRecord.gradeLevel,
        generated_at: new Date().toISOString(),
    };
    // Include grades if requested
    if (templateRecord.includeGrades) {
        const grades = await db
            .select({
            semester: dimSemesters.semesterName,
            course: dimCourses.courseName,
            gradeValue: factGrades.gradeValue,
            gradePoints: factGrades.gradePoints,
        })
            .from(factGrades)
            .innerJoin(dimSemesters, eq(factGrades.semesterKey, dimSemesters.id))
            .innerJoin(dimCourses, eq(factGrades.courseKey, dimCourses.id))
            .where(eq(factGrades.studentKey, studentRecord.id));
        reportData.grades = grades;
    }
    // Include attendance if requested
    if (templateRecord.includeAttendance) {
        const attendance = await db
            .select({
            semester: dimSemesters.semesterName,
            daysPresent: factAttendance.daysPresent,
            daysAbsent: factAttendance.daysAbsent,
            daysExcused: factAttendance.daysExcused,
            daysUnexcused: factAttendance.daysUnexcused,
            tardies: factAttendance.tardies,
        })
            .from(factAttendance)
            .innerJoin(dimSemesters, eq(factAttendance.semesterKey, dimSemesters.id))
            .where(eq(factAttendance.studentKey, studentRecord.id));
        reportData.attendance = attendance;
    }
    // Include behavior if requested
    if (templateRecord.includeBehavior) {
        const behavior = await db
            .select({
            semester: dimSemesters.semesterName,
            incidentDate: factBehavior.incidentDate,
            incidentType: factBehavior.incidentType,
            severity: factBehavior.severity,
            description: factBehavior.description,
            action: factBehavior.action,
        })
            .from(factBehavior)
            .innerJoin(dimSemesters, eq(factBehavior.semesterKey, dimSemesters.id))
            .where(eq(factBehavior.studentKey, studentRecord.id));
        reportData.behavior = behavior;
    }
    // Include sports if requested
    if (templateRecord.includeSports) {
        const sports = await db
            .select({
            sportName: dimSports.sportName,
            semester: dimSemesters.semesterName,
            position: bridgeStudentSports.position,
            teamLevel: bridgeStudentSports.teamLevel,
        })
            .from(bridgeStudentSports)
            .innerJoin(dimSports, eq(bridgeStudentSports.sportKey, dimSports.id))
            .innerJoin(dimSemesters, eq(bridgeStudentSports.semesterKey, dimSemesters.id))
            .where(eq(bridgeStudentSports.studentKey, studentRecord.id));
        reportData.sports = sports;
    }
    // Include clubs if requested
    if (templateRecord.includeClubs) {
        const clubs = await db
            .select({
            clubName: dimClubs.clubName,
            semester: dimSemesters.semesterName,
            role: bridgeStudentClubs.role,
        })
            .from(bridgeStudentClubs)
            .innerJoin(dimClubs, eq(bridgeStudentClubs.clubKey, dimClubs.id))
            .innerJoin(dimSemesters, eq(bridgeStudentClubs.semesterKey, dimSemesters.id))
            .where(eq(bridgeStudentClubs.studentKey, studentRecord.id));
        reportData.clubs = clubs;
    }
    // Include hobbies if requested
    if (templateRecord.includeHobbies) {
        const hobbies = await db
            .select({
            hobbyName: dimHobbies.hobbyName,
            proficiencyLevel: bridgeStudentHobbies.proficiencyLevel,
            yearsExperience: bridgeStudentHobbies.yearsExperience,
        })
            .from(bridgeStudentHobbies)
            .innerJoin(dimHobbies, eq(bridgeStudentHobbies.hobbyKey, dimHobbies.id))
            .where(eq(bridgeStudentHobbies.studentKey, studentRecord.id));
        reportData.hobbies = hobbies;
    }
    // Include awards if requested
    if (templateRecord.includeAwards) {
        const awards = await db
            .select({
            awardName: dimAwards.awardName,
            dateReceived: bridgeStudentAwards.dateReceived,
            description: bridgeStudentAwards.description,
        })
            .from(bridgeStudentAwards)
            .innerJoin(dimAwards, eq(bridgeStudentAwards.awardKey, dimAwards.id))
            .where(eq(bridgeStudentAwards.studentKey, studentRecord.id));
        reportData.awards = awards;
    }
    // Include comments if requested
    if (templateRecord.includeComments) {
        const comments = await db
            .select({
            semester: dimSemesters.semesterName,
            commentType: factComments.commentType,
            commentText: factComments.commentText,
            author: factComments.author,
        })
            .from(factComments)
            .innerJoin(dimSemesters, eq(factComments.semesterKey, dimSemesters.id))
            .where(eq(factComments.studentKey, studentRecord.id));
        reportData.comments = comments;
    }
    // Save report to database
    const savedReport = await db
        .insert(generatedReports)
        .values({
        studentKey: studentRecord.id,
        reportContent: JSON.stringify(reportData, null, 2),
    })
        .returning();
    return savedReport[0];
}
export async function generateAllReports() {
    // Get all students with templates
    const studentsWithTemplates = await db
        .select({
        studentId: dimStudents.studentId,
    })
        .from(dimStudents)
        .innerJoin(reportTemplates, eq(dimStudents.id, reportTemplates.studentKey));
    const reports = [];
    for (const student of studentsWithTemplates) {
        try {
            const report = await generateReportForStudent(student.studentId);
            reports.push(report);
        }
        catch (error) {
            console.error(`Failed to generate report for ${student.studentId}:`, error);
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
}
