-- Student Report Generator Database Schema (Star Schema)
-- PostgreSQL 14+

-- ============================================================================
-- DIMENSION TABLES
-- ============================================================================

-- Dimension: Students
CREATE TABLE IF NOT EXISTS dim_students (
    id SERIAL PRIMARY KEY,
    student_id VARCHAR(50) NOT NULL UNIQUE,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    grade_level INTEGER,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_student_id ON dim_students(student_id);
CREATE INDEX idx_student_name ON dim_students(last_name, first_name);

-- Dimension: Semesters
CREATE TABLE IF NOT EXISTS dim_semesters (
    id SERIAL PRIMARY KEY,
    semester_code VARCHAR(20) NOT NULL UNIQUE,
    semester_name VARCHAR(100) NOT NULL,
    academic_year VARCHAR(20) NOT NULL,
    start_date TIMESTAMP,
    end_date TIMESTAMP,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_semester_code ON dim_semesters(semester_code);
CREATE INDEX idx_academic_year ON dim_semesters(academic_year);

-- Dimension: Courses
CREATE TABLE IF NOT EXISTS dim_courses (
    id SERIAL PRIMARY KEY,
    course_code VARCHAR(50) NOT NULL UNIQUE,
    course_name VARCHAR(200) NOT NULL,
    department VARCHAR(100),
    credits INTEGER,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_course_code ON dim_courses(course_code);

-- Dimension: Sports
CREATE TABLE IF NOT EXISTS dim_sports (
    id SERIAL PRIMARY KEY,
    sport_name VARCHAR(100) NOT NULL UNIQUE,
    sport_category VARCHAR(50),
    season VARCHAR(20),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Dimension: Clubs
CREATE TABLE IF NOT EXISTS dim_clubs (
    id SERIAL PRIMARY KEY,
    club_name VARCHAR(100) NOT NULL UNIQUE,
    club_category VARCHAR(50),
    advisor VARCHAR(100),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Dimension: Hobbies
CREATE TABLE IF NOT EXISTS dim_hobbies (
    id SERIAL PRIMARY KEY,
    hobby_name VARCHAR(100) NOT NULL UNIQUE,
    hobby_category VARCHAR(50),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Dimension: Awards
CREATE TABLE IF NOT EXISTS dim_awards (
    id SERIAL PRIMARY KEY,
    award_name VARCHAR(200) NOT NULL,
    award_category VARCHAR(50),
    award_level VARCHAR(50),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- FACT TABLES
-- ============================================================================

-- Fact: Grades
CREATE TABLE IF NOT EXISTS fact_grades (
    id SERIAL PRIMARY KEY,
    student_key INTEGER NOT NULL REFERENCES dim_students(id) ON DELETE CASCADE,
    semester_key INTEGER NOT NULL REFERENCES dim_semesters(id) ON DELETE CASCADE,
    course_key INTEGER NOT NULL REFERENCES dim_courses(id) ON DELETE CASCADE,
    grade_value VARCHAR(5) NOT NULL,
    grade_points DECIMAL(4, 2),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(student_key, semester_key, course_key)
);

CREATE INDEX idx_grades_student ON fact_grades(student_key);
CREATE INDEX idx_grades_semester ON fact_grades(semester_key);

-- Fact: Attendance
CREATE TABLE IF NOT EXISTS fact_attendance (
    id SERIAL PRIMARY KEY,
    student_key INTEGER NOT NULL REFERENCES dim_students(id) ON DELETE CASCADE,
    semester_key INTEGER NOT NULL REFERENCES dim_semesters(id) ON DELETE CASCADE,
    days_present INTEGER NOT NULL DEFAULT 0,
    days_absent INTEGER NOT NULL DEFAULT 0,
    days_excused INTEGER NOT NULL DEFAULT 0,
    days_unexcused INTEGER NOT NULL DEFAULT 0,
    tardies INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(student_key, semester_key)
);

CREATE INDEX idx_attendance_student ON fact_attendance(student_key);
CREATE INDEX idx_attendance_semester ON fact_attendance(semester_key);

-- Fact: Behavior
CREATE TABLE IF NOT EXISTS fact_behavior (
    id SERIAL PRIMARY KEY,
    student_key INTEGER NOT NULL REFERENCES dim_students(id) ON DELETE CASCADE,
    semester_key INTEGER NOT NULL REFERENCES dim_semesters(id) ON DELETE CASCADE,
    incident_date TIMESTAMP NOT NULL,
    incident_type VARCHAR(100) NOT NULL,
    severity VARCHAR(20),
    description TEXT,
    action TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_behavior_student ON fact_behavior(student_key);
CREATE INDEX idx_behavior_semester ON fact_behavior(semester_key);
CREATE INDEX idx_behavior_date ON fact_behavior(incident_date);

-- ============================================================================
-- BRIDGE TABLES (Many-to-Many Relationships)
-- ============================================================================

-- Bridge: Student Sports
CREATE TABLE IF NOT EXISTS bridge_student_sports (
    id SERIAL PRIMARY KEY,
    student_key INTEGER NOT NULL REFERENCES dim_students(id) ON DELETE CASCADE,
    sport_key INTEGER NOT NULL REFERENCES dim_sports(id) ON DELETE CASCADE,
    semester_key INTEGER NOT NULL REFERENCES dim_semesters(id) ON DELETE CASCADE,
    position VARCHAR(100),
    team_level VARCHAR(50),
    start_date TIMESTAMP,
    end_date TIMESTAMP,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(student_key, sport_key, semester_key)
);

CREATE INDEX idx_bridge_sports_student ON bridge_student_sports(student_key);
CREATE INDEX idx_bridge_sports_sport ON bridge_student_sports(sport_key);

-- Bridge: Student Clubs
CREATE TABLE IF NOT EXISTS bridge_student_clubs (
    id SERIAL PRIMARY KEY,
    student_key INTEGER NOT NULL REFERENCES dim_students(id) ON DELETE CASCADE,
    club_key INTEGER NOT NULL REFERENCES dim_clubs(id) ON DELETE CASCADE,
    semester_key INTEGER NOT NULL REFERENCES dim_semesters(id) ON DELETE CASCADE,
    role VARCHAR(100),
    join_date TIMESTAMP,
    leave_date TIMESTAMP,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(student_key, club_key, semester_key)
);

CREATE INDEX idx_bridge_clubs_student ON bridge_student_clubs(student_key);
CREATE INDEX idx_bridge_clubs_club ON bridge_student_clubs(club_key);

-- Bridge: Student Hobbies
CREATE TABLE IF NOT EXISTS bridge_student_hobbies (
    id SERIAL PRIMARY KEY,
    student_key INTEGER NOT NULL REFERENCES dim_students(id) ON DELETE CASCADE,
    hobby_key INTEGER NOT NULL REFERENCES dim_hobbies(id) ON DELETE CASCADE,
    proficiency_level VARCHAR(50),
    years_experience INTEGER,
    notes TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(student_key, hobby_key)
);

CREATE INDEX idx_bridge_hobbies_student ON bridge_student_hobbies(student_key);
CREATE INDEX idx_bridge_hobbies_hobby ON bridge_student_hobbies(hobby_key);

-- Bridge: Student Awards
CREATE TABLE IF NOT EXISTS bridge_student_awards (
    id SERIAL PRIMARY KEY,
    student_key INTEGER NOT NULL REFERENCES dim_students(id) ON DELETE CASCADE,
    award_key INTEGER NOT NULL REFERENCES dim_awards(id) ON DELETE CASCADE,
    semester_key INTEGER REFERENCES dim_semesters(id) ON DELETE SET NULL,
    date_received TIMESTAMP NOT NULL,
    description TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_bridge_awards_student ON bridge_student_awards(student_key);
CREATE INDEX idx_bridge_awards_award ON bridge_student_awards(award_key);

-- Fact: Comments
CREATE TABLE IF NOT EXISTS fact_comments (
    id SERIAL PRIMARY KEY,
    student_key INTEGER NOT NULL REFERENCES dim_students(id) ON DELETE CASCADE,
    semester_key INTEGER NOT NULL REFERENCES dim_semesters(id) ON DELETE CASCADE,
    comment_type VARCHAR(50) NOT NULL,
    comment_text TEXT NOT NULL,
    author VARCHAR(100) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_comments_student ON fact_comments(student_key);
CREATE INDEX idx_comments_semester ON fact_comments(semester_key);

-- ============================================================================
-- REPORT CONFIGURATION & GENERATED REPORTS
-- ============================================================================

CREATE TABLE IF NOT EXISTS report_templates (
    id SERIAL PRIMARY KEY,
    student_key INTEGER NOT NULL REFERENCES dim_students(id) ON DELETE CASCADE UNIQUE,
    include_grades BOOLEAN NOT NULL DEFAULT TRUE,
    include_attendance BOOLEAN NOT NULL DEFAULT TRUE,
    include_behavior BOOLEAN NOT NULL DEFAULT TRUE,
    include_sports BOOLEAN NOT NULL DEFAULT FALSE,
    include_clubs BOOLEAN NOT NULL DEFAULT FALSE,
    include_hobbies BOOLEAN NOT NULL DEFAULT FALSE,
    include_awards BOOLEAN NOT NULL DEFAULT FALSE,
    include_comments BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_template_student ON report_templates(student_key);

CREATE TABLE IF NOT EXISTS generated_reports (
    id SERIAL PRIMARY KEY,
    student_key INTEGER NOT NULL REFERENCES dim_students(id) ON DELETE CASCADE,
    report_content TEXT NOT NULL,
    generated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_modified BOOLEAN NOT NULL DEFAULT FALSE,
    modified_at TIMESTAMP,
    modified_by VARCHAR(100)
);

CREATE INDEX idx_reports_student ON generated_reports(student_key);
CREATE INDEX idx_reports_generated ON generated_reports(generated_at);

-- ============================================================================
-- SAMPLE DATA (Optional)
-- ============================================================================

-- Insert sample semesters
INSERT INTO dim_semesters (semester_code, semester_name, academic_year, start_date, end_date) VALUES
('FALL2024', 'Fall Semester 2024', '2024-2025', '2024-09-01', '2024-12-20'),
('SPRING2025', 'Spring Semester 2025', '2024-2025', '2025-01-10', '2025-05-30')
ON CONFLICT (semester_code) DO NOTHING;

-- Insert sample courses
INSERT INTO dim_courses (course_code, course_name, department, credits) VALUES
('MATH101', 'Algebra I', 'Mathematics', 4),
('ENG101', 'English Literature', 'English', 3),
('SCI101', 'Biology', 'Science', 4),
('HIST101', 'World History', 'Social Studies', 3),
('PE101', 'Physical Education', 'Physical Ed', 2)
ON CONFLICT (course_code) DO NOTHING;

-- Insert sample sports
INSERT INTO dim_sports (sport_name, sport_category, season) VALUES
('Basketball', 'Team Sport', 'Winter'),
('Soccer', 'Team Sport', 'Fall'),
('Track and Field', 'Individual/Team', 'Spring'),
('Swimming', 'Individual/Team', 'Winter')
ON CONFLICT (sport_name) DO NOTHING;

-- Insert sample clubs
INSERT INTO dim_clubs (club_name, club_category, advisor) VALUES
('Debate Club', 'Academic', 'Mr. Johnson'),
('Chess Club', 'Academic', 'Ms. Smith'),
('Drama Club', 'Arts', 'Mrs. Williams'),
('Robotics Club', 'STEM', 'Mr. Davis')
ON CONFLICT (club_name) DO NOTHING;