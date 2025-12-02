import { pgTable, serial, varchar, integer, boolean, timestamp, text, decimal, unique } from 'drizzle-orm/pg-core';
import { relations } from 'drizzle-orm';
// ============================================================================
// DIMENSION TABLES
// ============================================================================
// Dimension: Students
export const dimStudents = pgTable('dim_students', {
    id: serial('id').primaryKey(),
    studentId: varchar('student_id', { length: 50 }).notNull().unique(),
    firstName: varchar('first_name', { length: 100 }).notNull(),
    lastName: varchar('last_name', { length: 100 }).notNull(),
    gradeLevel: integer('grade_level'),
    createdAt: timestamp('created_at').defaultNow().notNull(),
    updatedAt: timestamp('updated_at').defaultNow().notNull(),
});
// Dimension: Semesters
export const dimSemesters = pgTable('dim_semesters', {
    id: serial('id').primaryKey(),
    semesterCode: varchar('semester_code', { length: 20 }).notNull().unique(),
    semesterName: varchar('semester_name', { length: 100 }).notNull(),
    academicYear: varchar('academic_year', { length: 20 }).notNull(),
    startDate: timestamp('start_date'),
    endDate: timestamp('end_date'),
    createdAt: timestamp('created_at').defaultNow().notNull(),
});
// Dimension: Courses
export const dimCourses = pgTable('dim_courses', {
    id: serial('id').primaryKey(),
    courseCode: varchar('course_code', { length: 50 }).notNull().unique(),
    courseName: varchar('course_name', { length: 200 }).notNull(),
    department: varchar('department', { length: 100 }),
    credits: integer('credits'),
    createdAt: timestamp('created_at').defaultNow().notNull(),
});
// Dimension: Sports
export const dimSports = pgTable('dim_sports', {
    id: serial('id').primaryKey(),
    sportName: varchar('sport_name', { length: 100 }).notNull().unique(),
    sportCategory: varchar('sport_category', { length: 50 }),
    season: varchar('season', { length: 20 }),
    createdAt: timestamp('created_at').defaultNow().notNull(),
});
// Dimension: Clubs
export const dimClubs = pgTable('dim_clubs', {
    id: serial('id').primaryKey(),
    clubName: varchar('club_name', { length: 100 }).notNull().unique(),
    clubCategory: varchar('club_category', { length: 50 }),
    advisor: varchar('advisor', { length: 100 }),
    createdAt: timestamp('created_at').defaultNow().notNull(),
});
// Dimension: Hobbies
export const dimHobbies = pgTable('dim_hobbies', {
    id: serial('id').primaryKey(),
    hobbyName: varchar('hobby_name', { length: 100 }).notNull().unique(),
    hobbyCategory: varchar('hobby_category', { length: 50 }),
    createdAt: timestamp('created_at').defaultNow().notNull(),
});
// Dimension: Awards
export const dimAwards = pgTable('dim_awards', {
    id: serial('id').primaryKey(),
    awardName: varchar('award_name', { length: 200 }).notNull(),
    awardCategory: varchar('award_category', { length: 50 }),
    awardLevel: varchar('award_level', { length: 50 }),
    createdAt: timestamp('created_at').defaultNow().notNull(),
});
// ============================================================================
// FACT TABLES
// ============================================================================
// Fact: Grades
export const factGrades = pgTable('fact_grades', {
    id: serial('id').primaryKey(),
    studentKey: integer('student_key').notNull().references(() => dimStudents.id),
    semesterKey: integer('semester_key').notNull().references(() => dimSemesters.id),
    courseKey: integer('course_key').notNull().references(() => dimCourses.id),
    gradeValue: varchar('grade_value', { length: 5 }).notNull(),
    gradePoints: decimal('grade_points', { precision: 4, scale: 2 }),
    createdAt: timestamp('created_at').defaultNow().notNull(),
    updatedAt: timestamp('updated_at').defaultNow().notNull(),
}, (table) => ({
    unq: unique().on(table.studentKey, table.semesterKey, table.courseKey),
}));
// Fact: Attendance
export const factAttendance = pgTable('fact_attendance', {
    id: serial('id').primaryKey(),
    studentKey: integer('student_key').notNull().references(() => dimStudents.id),
    semesterKey: integer('semester_key').notNull().references(() => dimSemesters.id),
    daysPresent: integer('days_present').notNull().default(0),
    daysAbsent: integer('days_absent').notNull().default(0),
    daysExcused: integer('days_excused').notNull().default(0),
    daysUnexcused: integer('days_unexcused').notNull().default(0),
    tardies: integer('tardies').notNull().default(0),
    createdAt: timestamp('created_at').defaultNow().notNull(),
    updatedAt: timestamp('updated_at').defaultNow().notNull(),
}, (table) => ({
    unq: unique().on(table.studentKey, table.semesterKey),
}));
// Fact: Behavior
export const factBehavior = pgTable('fact_behavior', {
    id: serial('id').primaryKey(),
    studentKey: integer('student_key').notNull().references(() => dimStudents.id),
    semesterKey: integer('semester_key').notNull().references(() => dimSemesters.id),
    incidentDate: timestamp('incident_date').notNull(),
    incidentType: varchar('incident_type', { length: 100 }).notNull(),
    severity: varchar('severity', { length: 20 }),
    description: text('description'),
    action: text('action'),
    createdAt: timestamp('created_at').defaultNow().notNull(),
});
// Bridge: Student Sports (Many-to-Many)
export const bridgeStudentSports = pgTable('bridge_student_sports', {
    id: serial('id').primaryKey(),
    studentKey: integer('student_key').notNull().references(() => dimStudents.id),
    sportKey: integer('sport_key').notNull().references(() => dimSports.id),
    semesterKey: integer('semester_key').notNull().references(() => dimSemesters.id),
    position: varchar('position', { length: 100 }),
    teamLevel: varchar('team_level', { length: 50 }),
    startDate: timestamp('start_date'),
    endDate: timestamp('end_date'),
    createdAt: timestamp('created_at').defaultNow().notNull(),
}, (table) => ({
    unq: unique().on(table.studentKey, table.sportKey, table.semesterKey),
}));
// Bridge: Student Clubs (Many-to-Many)
export const bridgeStudentClubs = pgTable('bridge_student_clubs', {
    id: serial('id').primaryKey(),
    studentKey: integer('student_key').notNull().references(() => dimStudents.id),
    clubKey: integer('club_key').notNull().references(() => dimClubs.id),
    semesterKey: integer('semester_key').notNull().references(() => dimSemesters.id),
    role: varchar('role', { length: 100 }),
    joinDate: timestamp('join_date'),
    leaveDate: timestamp('leave_date'),
    createdAt: timestamp('created_at').defaultNow().notNull(),
}, (table) => ({
    unq: unique().on(table.studentKey, table.clubKey, table.semesterKey),
}));
// Bridge: Student Hobbies (Many-to-Many)
export const bridgeStudentHobbies = pgTable('bridge_student_hobbies', {
    id: serial('id').primaryKey(),
    studentKey: integer('student_key').notNull().references(() => dimStudents.id),
    hobbyKey: integer('hobby_key').notNull().references(() => dimHobbies.id),
    proficiencyLevel: varchar('proficiency_level', { length: 50 }),
    yearsExperience: integer('years_experience'),
    notes: text('notes'),
    createdAt: timestamp('created_at').defaultNow().notNull(),
    updatedAt: timestamp('updated_at').defaultNow().notNull(),
}, (table) => ({
    unq: unique().on(table.studentKey, table.hobbyKey),
}));
// Bridge: Student Awards (Many-to-Many)
export const bridgeStudentAwards = pgTable('bridge_student_awards', {
    id: serial('id').primaryKey(),
    studentKey: integer('student_key').notNull().references(() => dimStudents.id),
    awardKey: integer('award_key').notNull().references(() => dimAwards.id),
    semesterKey: integer('semester_key').references(() => dimSemesters.id),
    dateReceived: timestamp('date_received').notNull(),
    description: text('description'),
    createdAt: timestamp('created_at').defaultNow().notNull(),
});
// Fact: Comments
export const factComments = pgTable('fact_comments', {
    id: serial('id').primaryKey(),
    studentKey: integer('student_key').notNull().references(() => dimStudents.id),
    semesterKey: integer('semester_key').notNull().references(() => dimSemesters.id),
    commentType: varchar('comment_type', { length: 50 }).notNull(),
    commentText: text('comment_text').notNull(),
    author: varchar('author', { length: 100 }).notNull(),
    createdAt: timestamp('created_at').defaultNow().notNull(),
    updatedAt: timestamp('updated_at').defaultNow().notNull(),
});
// ============================================================================
// REPORT CONFIGURATION & GENERATED REPORTS
// ============================================================================
export const reportTemplates = pgTable('report_templates', {
    id: serial('id').primaryKey(),
    studentKey: integer('student_key').notNull().references(() => dimStudents.id).unique(),
    includeGrades: boolean('include_grades').notNull().default(true),
    includeAttendance: boolean('include_attendance').notNull().default(true),
    includeBehavior: boolean('include_behavior').notNull().default(true),
    includeSports: boolean('include_sports').notNull().default(false),
    includeClubs: boolean('include_clubs').notNull().default(false),
    includeHobbies: boolean('include_hobbies').notNull().default(false),
    includeAwards: boolean('include_awards').notNull().default(false),
    includeComments: boolean('include_comments').notNull().default(true),
    createdAt: timestamp('created_at').defaultNow().notNull(),
    updatedAt: timestamp('updated_at').defaultNow().notNull(),
});
export const generatedReports = pgTable('generated_reports', {
    id: serial('id').primaryKey(),
    studentKey: integer('student_key').notNull().references(() => dimStudents.id),
    reportContent: text('report_content').notNull(),
    generatedAt: timestamp('generated_at').defaultNow().notNull(),
    isModified: boolean('is_modified').notNull().default(false),
    modifiedAt: timestamp('modified_at'),
    modifiedBy: varchar('modified_by', { length: 100 }),
});
// ============================================================================
// RELATIONS
// ============================================================================
export const dimStudentsRelations = relations(dimStudents, ({ many }) => ({
    grades: many(factGrades),
    attendance: many(factAttendance),
    behavior: many(factBehavior),
    sports: many(bridgeStudentSports),
    clubs: many(bridgeStudentClubs),
    hobbies: many(bridgeStudentHobbies),
    awards: many(bridgeStudentAwards),
    comments: many(factComments),
    reportTemplate: many(reportTemplates),
    reports: many(generatedReports),
}));
export const factGradesRelations = relations(factGrades, ({ one }) => ({
    student: one(dimStudents, { fields: [factGrades.studentKey], references: [dimStudents.id] }),
    semester: one(dimSemesters, { fields: [factGrades.semesterKey], references: [dimSemesters.id] }),
    course: one(dimCourses, { fields: [factGrades.courseKey], references: [dimCourses.id] }),
}));
export const factAttendanceRelations = relations(factAttendance, ({ one }) => ({
    student: one(dimStudents, { fields: [factAttendance.studentKey], references: [dimStudents.id] }),
    semester: one(dimSemesters, { fields: [factAttendance.semesterKey], references: [dimSemesters.id] }),
}));
export const factBehaviorRelations = relations(factBehavior, ({ one }) => ({
    student: one(dimStudents, { fields: [factBehavior.studentKey], references: [dimStudents.id] }),
    semester: one(dimSemesters, { fields: [factBehavior.semesterKey], references: [dimSemesters.id] }),
}));
export const bridgeStudentSportsRelations = relations(bridgeStudentSports, ({ one }) => ({
    student: one(dimStudents, { fields: [bridgeStudentSports.studentKey], references: [dimStudents.id] }),
    sport: one(dimSports, { fields: [bridgeStudentSports.sportKey], references: [dimSports.id] }),
    semester: one(dimSemesters, { fields: [bridgeStudentSports.semesterKey], references: [dimSemesters.id] }),
}));
export const bridgeStudentClubsRelations = relations(bridgeStudentClubs, ({ one }) => ({
    student: one(dimStudents, { fields: [bridgeStudentClubs.studentKey], references: [dimStudents.id] }),
    club: one(dimClubs, { fields: [bridgeStudentClubs.clubKey], references: [dimClubs.id] }),
    semester: one(dimSemesters, { fields: [bridgeStudentClubs.semesterKey], references: [dimSemesters.id] }),
}));
export const bridgeStudentHobbiesRelations = relations(bridgeStudentHobbies, ({ one }) => ({
    student: one(dimStudents, { fields: [bridgeStudentHobbies.studentKey], references: [dimStudents.id] }),
    hobby: one(dimHobbies, { fields: [bridgeStudentHobbies.hobbyKey], references: [dimHobbies.id] }),
}));
export const bridgeStudentAwardsRelations = relations(bridgeStudentAwards, ({ one }) => ({
    student: one(dimStudents, { fields: [bridgeStudentAwards.studentKey], references: [dimStudents.id] }),
    award: one(dimAwards, { fields: [bridgeStudentAwards.awardKey], references: [dimAwards.id] }),
    semester: one(dimSemesters, { fields: [bridgeStudentAwards.semesterKey], references: [dimSemesters.id] }),
}));
export const factCommentsRelations = relations(factComments, ({ one }) => ({
    student: one(dimStudents, { fields: [factComments.studentKey], references: [dimStudents.id] }),
    semester: one(dimSemesters, { fields: [factComments.semesterKey], references: [dimSemesters.id] }),
}));
export const reportTemplatesRelations = relations(reportTemplates, ({ one }) => ({
    student: one(dimStudents, { fields: [reportTemplates.studentKey], references: [dimStudents.id] }),
}));
export const generatedReportsRelations = relations(generatedReports, ({ one }) => ({
    student: one(dimStudents, { fields: [generatedReports.studentKey], references: [dimStudents.id] }),
}));
